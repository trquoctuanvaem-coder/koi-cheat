import Foundation

/// Trạng thái một giao dịch tiêm payload (spec: docs/ARCHITECTURE.md mục 4).
enum TxState: String, Codable {
    case applying
    case applied
    case restored
    case rolledBack
}

/// Bản ghi một file trong giao dịch.
struct TxFileRecord: Codable, Hashable {
    let relativePath: String
    let existed: Bool
    let backupFile: String?     // đường dẫn tương đối trong thư mục tx/ (backup/<path>)
    let newSha256: String
}

/// Journal tx.json của một giao dịch.
struct TxRecord: Codable, Identifiable {
    let id: String
    let packageID: String
    let packageName: String
    let containerPath: String
    let startedAt: String
    var state: TxState
    var files: [TxFileRecord]
    var finishedAt: String?

    var containerName: String {
        (containerPath as NSString).lastPathComponent
    }
}

enum InjectionError: LocalizedError {
    case txNotFound(String)
    case alreadyRestored
    case missingBackup(String)
    case targetMissing(String)
    case notRestorable(String)
    case revertFailed([String])

    var errorDescription: String? {
        switch self {
        case .txNotFound(let id): return "Không tìm thấy giao dịch \(id)"
        case .alreadyRestored: return "Giao dịch đã được khôi phục từ trước"
        case .missingBackup(let p): return "Thiếu bản backup: \(p)"
        case .targetMissing(let p): return "Container không tồn tại: \(p)"
        case .notRestorable(let id): return "Giao dịch \(id) không ở trạng thái có thể khôi phục"
        case .revertFailed(let paths):
            return "Không thể xoá/khôi phục: \(paths.joined(separator: ", "))"
        }
    }
}

/// Tầng giao dịch: backup → apply → journal → restore/rollback.
/// Mọi thao tác ghi đều đi qua đây; không ghi gì trước khi journal ở trạng thái `applying`.
final class InjectionEngine {
    private let fm = FileManager.default
    let root: URL
    let txRoot: URL
    private let iso = ISO8601DateFormatter()

    init(documents: URL) {
        root = documents.appendingPathComponent("koicheat", isDirectory: true)
        txRoot = root.appendingPathComponent("tx", isDirectory: true)
        iso.formatOptions = [.withInternetDateTime]
        try? fm.createDirectory(at: txRoot, withIntermediateDirectories: true)
    }

    // MARK: - Journal I/O

    private func txDir(_ id: String) -> URL {
        txRoot.appendingPathComponent(id, isDirectory: true)
    }

    private func journalURL(_ id: String) -> URL {
        txDir(id).appendingPathComponent("tx.json")
    }

    private func writeJournal(_ record: TxRecord) throws {
        let dir = txDir(record.id)
        try fm.createDirectory(at: dir, withIntermediateDirectories: true)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        let data = try encoder.encode(record)
        try data.write(to: journalURL(record.id), options: .atomic)
    }

    private func readJournal(_ id: String) throws -> TxRecord {
        let url = journalURL(id)
        guard fm.fileExists(atPath: url.path) else { throw InjectionError.txNotFound(id) }
        let data = try Data(contentsOf: url)
        return try JSONDecoder().decode(TxRecord.self, from: data)
    }

    /// Đọc toàn bộ giao dịch, mới nhất trước; bỏ qua journal hỏng.
    func loadTransactions() -> [TxRecord] {
        guard let names = try? fm.contentsOfDirectory(atPath: txRoot.path) else { return [] }
        var records: [TxRecord] = []
        for name in names {
            if let record = try? readJournal(name) {
                records.append(record)
            }
        }
        return records.sorted { $0.startedAt > $1.startedAt }
    }

    // MARK: - Apply

    /// Áp gói .koi vào container. Ném lỗi nếu thất bại (đã rollback trước khi ném).
    func apply(package: KoiPackage, container: TargetContainer,
               log: @escaping (String) -> Void = { _ in }) throws -> TxRecord {
        guard fm.fileExists(atPath: container.path) else {
            throw InjectionError.targetMissing(container.path)
        }

        let txid = UUID().uuidString
        let dir = txDir(txid)
        let backupRoot = dir.appendingPathComponent("backup", isDirectory: true)
        try fm.createDirectory(at: backupRoot, withIntermediateDirectories: true)

        var records: [TxFileRecord] = []
        for entry in package.manifest.files {
            let target = container.path + "/" + entry.path
            let existed = fm.fileExists(atPath: target)
            records.append(TxFileRecord(
                relativePath: entry.path,
                existed: existed,
                backupFile: existed ? "backup/" + entry.path : nil,
                newSha256: entry.sha256
            ))
        }

        var record = TxRecord(
            id: txid,
            packageID: package.manifest.id,
            packageName: package.manifest.name,
            containerPath: container.path,
            startedAt: iso.string(from: Date()),
            state: .applying,
            files: records,
            finishedAt: nil
        )
        // 1) Journal phải nằm trên đĩa ở trạng thái applying TRƯỚC khi chạm file đích.
        try writeJournal(record)
        log("tx \(txid): bắt đầu áp \(package.manifest.id) (\(records.count) file)")

        var payloadHashes = knownPayloadHashes()
        for entry in package.manifest.files { payloadHashes.insert(entry.sha256.lowercased()) }

        do {
            for (index, entry) in package.manifest.files.enumerated() {
                let target = container.path + "/" + entry.path
                let targetURL = URL(fileURLWithPath: target)
                let parent = targetURL.deletingLastPathComponent()
                try fm.createDirectory(at: parent, withIntermediateDirectories: true)

                // Lưu bản gốc sạch vào kho riêng trước khi ghi đè. Nếu file đang là
                // payload cũ (đã biết hash) thì tuyệt đối không lấy làm bản gốc.
                if records[index].existed, let existing = try? Data(contentsOf: targetURL) {
                    let h = KoiPackage.sha256Hex(existing)
                    saveOriginalIfNeeded(relativePath: entry.path, data: existing, sha256: h,
                                         payloadHashes: payloadHashes, log: log)
                }

                if records[index].existed {
                    guard let backupRel = records[index].backupFile else {
                        throw InjectionError.missingBackup(entry.path)
                    }
                    let backupURL = dir.appendingPathComponent(backupRel)
                    try fm.createDirectory(at: backupURL.deletingLastPathComponent(),
                                           withIntermediateDirectories: true)
                    if fm.fileExists(atPath: backupURL.path) {
                        try fm.removeItem(at: backupURL)
                    }
                    try fm.copyItem(at: targetURL, to: backupURL)
                    log("  backup \(entry.path)")
                }

                // Ghi atomic để không bao giờ để lại file đích dở dang.
                try package.blobs[index].write(to: targetURL, options: .atomic)
                log("  ghi \(entry.path) (\(entry.size) B)")
            }

            record.state = .applied
            record.finishedAt = iso.string(from: Date())
            try writeJournal(record)
            log("tx \(txid): applied")
            return record
        } catch {
            log("tx \(txid): lỗi — \(error.localizedDescription); rollback…")
            let rbOK = rollback(record, payloadHashes: payloadHashes, log: log)
            record.state = rbOK ? .rolledBack : .applying
            record.finishedAt = iso.string(from: Date())
            try? writeJournal(record)
            throw error
        }
    }

    // MARK: - Original Store

    private struct OriginalEntry: Codable {
        let relativePath: String
        let file: String
        let sha256: String
        let size: UInt64
        let savedAt: String
    }

    private var originalsRoot: URL { root.appendingPathComponent("originals", isDirectory: true) }
    private var originalsBlobRoot: URL { originalsRoot.appendingPathComponent("store", isDirectory: true) }
    private var originalsIndexURL: URL { originalsRoot.appendingPathComponent("index.json") }

    private func loadOriginalsIndex() -> [String: OriginalEntry] {
        guard let data = try? Data(contentsOf: originalsIndexURL),
              let idx = try? JSONDecoder().decode([String: OriginalEntry].self, from: data) else {
            return [:]
        }
        return idx
    }

    private func persistOriginalsIndex(_ idx: [String: OriginalEntry], log: (String) -> Void) {
        do {
            try fm.createDirectory(at: originalsRoot, withIntermediateDirectories: true)
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
            try encoder.encode(idx).write(to: originalsIndexURL, options: .atomic)
        } catch {
            log("  LỖI lưu chỉ mục bản gốc: \(error.localizedDescription)")
        }
    }

    private func originalBlobURL(_ entry: OriginalEntry) -> URL {
        originalsBlobRoot.appendingPathComponent(entry.file)
    }

    /// Tập hash của mọi payload từng được áp (journal là nguồn sự thật).
    /// Dùng để không bao giờ nhầm payload cũ thành "bản gốc".
    private func knownPayloadHashes() -> Set<String> {
        var set = Set<String>()
        for rec in loadTransactions() {
            for f in rec.files { set.insert(f.newSha256.lowercased()) }
        }
        return set
    }

    private func validStoredOriginal(for relativePath: String,
                                     payloadHashes: Set<String>) -> (entry: OriginalEntry, data: Data)? {
        let idx = loadOriginalsIndex()
        guard let entry = idx[relativePath] else { return nil }
        guard let data = try? Data(contentsOf: originalBlobURL(entry)) else { return nil }
        let h = KoiPackage.sha256Hex(data)
        guard h == entry.sha256, !payloadHashes.contains(h) else { return nil }
        return (entry, data)
    }

    /// Lưu bản gốc sạch một lần duy nhất cho mỗi đường dẫn; không ghi đè bằng payload.
    private func saveOriginalIfNeeded(relativePath: String, data: Data, sha256: String,
                                      payloadHashes: Set<String>, log: (String) -> Void) {
        guard !payloadHashes.contains(sha256) else { return }
        if validStoredOriginal(for: relativePath, payloadHashes: payloadHashes) != nil { return }
        do {
            try fm.createDirectory(at: originalsBlobRoot, withIntermediateDirectories: true)
            let fileName = KoiPackage.sha256Hex(Data(relativePath.utf8)) + ".bin"
            let blobURL = originalsBlobRoot.appendingPathComponent(fileName)
            try data.write(to: blobURL, options: .atomic)
            let entry = OriginalEntry(
                relativePath: relativePath,
                file: fileName,
                sha256: sha256,
                size: UInt64(data.count),
                savedAt: iso.string(from: Date())
            )
            var idx = loadOriginalsIndex()
            idx[relativePath] = entry
            persistOriginalsIndex(idx, log: log)
            log("  lưu bản gốc \(relativePath) (\(data.count) B, sha256 \(sha256.prefix(12))…)")
        } catch {
            log("  LỖI lưu bản gốc \(relativePath): \(error.localizedDescription)")
        }
    }

    /// Tìm bản gốc sạch cho một file: kho bản gốc → backup tx hiện tại → backup tx cũ.
    /// Mọi ứng viên trùng hash payload đã biết đều bị loại.
    private func findCleanOriginal(for file: TxFileRecord, dir: URL,
                                   payloadHashes: Set<String>,
                                   log: (String) -> Void) -> Data? {
        if let stored = validStoredOriginal(for: file.relativePath, payloadHashes: payloadHashes) {
            return stored.data
        }
        if let rel = file.backupFile {
            let url = dir.appendingPathComponent(rel)
            if let data = try? Data(contentsOf: url) {
                let h = KoiPackage.sha256Hex(data)
                if !payloadHashes.contains(h) && h != file.newSha256 {
                    saveOriginalIfNeeded(relativePath: file.relativePath, data: data, sha256: h,
                                         payloadHashes: payloadHashes, log: log)
                    return data
                }
            }
        }
        for rec in loadTransactions() {
            for old in rec.files where old.relativePath == file.relativePath {
                guard let rel = old.backupFile else { continue }
                let url = txDir(rec.id).appendingPathComponent(rel)
                guard let data = try? Data(contentsOf: url) else { continue }
                let h = KoiPackage.sha256Hex(data)
                if !payloadHashes.contains(h) && h != old.newSha256 && h != file.newSha256 {
                    saveOriginalIfNeeded(relativePath: file.relativePath, data: data, sha256: h,
                                         payloadHashes: payloadHashes, log: log)
                    return data
                }
            }
        }
        return nil
    }

    // MARK: - Rollback / Restore

    /// Trả một file về trạng thái gốc; trả về true nếu thành công.
    /// - Đích không phải payload đã biết → đang là bản gốc (hoặc bản game tự cập nhật): giữ nguyên.
    /// - Đích là payload (hoặc đã vắng) → ghi lại bản gốc sạch từ kho/backup nếu có.
    /// - Không có bản gốc sạch → xoá payload để game tự tải lại, không để file kích hoạt nằm lại.
    private func revertOne(_ file: TxFileRecord, containerPath: String, dir: URL,
                           payloadHashes: Set<String>, tag: String,
                           log: (String) -> Void) -> Bool {
        let targetURL = URL(fileURLWithPath: containerPath + "/" + file.relativePath)
        let exists = fm.fileExists(atPath: targetURL.path)
        var targetData: Data?
        if exists {
            guard let data = try? Data(contentsOf: targetURL) else {
                log("  \(tag) LỖI đọc \(file.relativePath)")
                return false
            }
            targetData = data
            let th = KoiPackage.sha256Hex(data)
            if !payloadHashes.contains(th) {
                saveOriginalIfNeeded(relativePath: file.relativePath, data: data, sha256: th,
                                     payloadHashes: payloadHashes, log: log)
                log("  \(tag) giữ nguyên bản gốc \(file.relativePath)")
                return true
            }
        }

        if let original = findCleanOriginal(for: file, dir: dir, payloadHashes: payloadHashes, log: log) {
            let originalSHA = KoiPackage.sha256Hex(original)
            if let cur = targetData, KoiPackage.sha256Hex(cur) == originalSHA {
                log("  \(tag) bản gốc đã đúng \(file.relativePath)")
                return true
            }
            do {
                if fm.fileExists(atPath: targetURL.path) { try fm.removeItem(at: targetURL) }
                try fm.createDirectory(at: targetURL.deletingLastPathComponent(),
                                       withIntermediateDirectories: true)
                try original.write(to: targetURL, options: .atomic)
                let after = try Data(contentsOf: targetURL)
                guard KoiPackage.sha256Hex(after) == originalSHA else {
                    log("  \(tag) LỖI xác minh bản gốc \(file.relativePath)")
                    return false
                }
                log("  \(tag) khôi phục bản gốc \(file.relativePath)")
                return true
            } catch {
                log("  \(tag) LỖI khôi phục bản gốc \(file.relativePath): \(error.localizedDescription)")
                return false
            }
        }

        // Không có bản gốc sạch để trả lại: xoá payload, không giữ file kích hoạt.
        if fm.fileExists(atPath: targetURL.path) {
            do {
                try fm.removeItem(at: targetURL)
                log("  \(tag) xoá payload \(file.relativePath) (chưa có bản gốc lưu sẵn)")
                return true
            } catch {
                log("  \(tag) LỖI xoá \(file.relativePath): \(error.localizedDescription)")
                return false
            }
        }
        log("  \(tag) đích \(file.relativePath) vắng và chưa có bản gốc lưu sẵn; game sẽ tải lại")
        return true
    }

    /// Rollback khi apply lỗi; dùng chung quy tắc với restore. Trả về false nếu còn file lỗi.
    private func rollback(_ record: TxRecord, payloadHashes: Set<String>,
                          log: (String) -> Void) -> Bool {
        let dir = txDir(record.id)
        var ok = true
        for file in record.files.reversed() {
            if !revertOne(file, containerPath: record.containerPath, dir: dir,
                          payloadHashes: payloadHashes, tag: "rollback", log: log) {
                ok = false
            }
        }
        return ok
    }

    /// Dọn một giao dịch cũ còn treo: revert file của nó rồi mới đánh dấu `.restored`.
    /// Nếu revert lỗi thì giữ nguyên trạng thái để còn thử lại (không đánh dấu sạch giả).
    @discardableResult
    private func finalizeTransaction(_ rec: TxRecord, tag: String,
                                     log: (String) -> Void) -> Bool {
        guard fm.fileExists(atPath: rec.containerPath) else {
            // Container đã mất: không còn gì để revert, đóng journal để không kẹt UI.
            var fixed = rec
            fixed.state = .restored
            fixed.finishedAt = iso.string(from: Date())
            do {
                try writeJournal(fixed)
                log("tx \(rec.id): container mất, dọn trạng thái \(rec.state.rawValue) -> restored")
            } catch {
                log("tx \(rec.id): container mất, lỗi ghi journal: \(error.localizedDescription)")
            }
            return true
        }
        let dir = txDir(rec.id)
        let payloadHashes = knownPayloadHashes()
        var ok = true
        for file in rec.files.reversed() {
            if !revertOne(file, containerPath: rec.containerPath, dir: dir,
                          payloadHashes: payloadHashes, tag: tag, log: log) {
                ok = false
            }
        }
        guard ok else {
            log("tx \(rec.id): dọn thất bại, giữ trạng thái \(rec.state.rawValue)")
            return false
        }
        var fixed = rec
        fixed.state = .restored
        fixed.finishedAt = iso.string(from: Date())
        do {
            try writeJournal(fixed)
            log("tx \(rec.id): dọn trạng thái \(rec.state.rawValue) -> restored")
            return true
        } catch {
            log("tx \(rec.id): lỗi ghi journal dọn: \(error.localizedDescription)")
            return false
        }
    }

    /// Restore một giao dịch đang ở `.applied` hoặc `.applying`.
    /// Trả lại bản gốc sạch cho từng file (từ kho bản gốc/backup sạch), không để
    /// payload kích hoạt nằm lại; sau đó dọn mọi giao dịch cũ còn treo.
    func restore(txID: String, log: @escaping (String) -> Void = { _ in }) throws -> TxRecord {
        var record = try readJournal(txID)
        guard record.state == .applied || record.state == .applying else {
            throw InjectionError.notRestorable(txID)
        }
        guard fm.fileExists(atPath: record.containerPath) else {
            // Container đã mất: vẫn đánh dấu tx hiện tại + các tx treo cùng đích để
            // không kẹt UI ở "Đã kích hoạt" mà restore thì luôn thất bại.
            var fixed = record
            fixed.state = .restored
            fixed.finishedAt = iso.string(from: Date())
            do {
                try writeJournal(fixed)
            } catch {
                log("tx \(txID): lỗi ghi journal dọn: \(error.localizedDescription)")
            }
            for other in loadTransactions() where other.id != txID {
                guard other.state == .applied || other.state == .applying else { continue }
                if other.containerPath == record.containerPath {
                    // Cùng container đã mất: không còn gì để revert, chỉ đóng journal.
                    var f2 = other
                    f2.state = .restored
                    f2.finishedAt = iso.string(from: Date())
                    try? writeJournal(f2)
                    log("tx \(other.id): dọn trạng thái \(other.state.rawValue) -> restored (container mất)")
                } else {
                    _ = finalizeTransaction(other, tag: "restore", log: log)
                }
            }
            throw InjectionError.targetMissing(record.containerPath)
        }

        let dir = txDir(txID)
        let payloadHashes = knownPayloadHashes()
        log("tx \(txID): bắt đầu restore (\(record.files.count) file)")
        var failed: [String] = []
        for file in record.files.reversed() {
            if !revertOne(file, containerPath: record.containerPath, dir: dir,
                          payloadHashes: payloadHashes, tag: "restore", log: log) {
                failed.append(file.relativePath)
            }
        }
        guard failed.isEmpty else {
            throw InjectionError.revertFailed(failed)
        }
        record.state = .restored
        record.finishedAt = iso.string(from: Date())
        try writeJournal(record)
        log("tx \(txID): restored")

        // Dọn mọi tx khác còn treo để không kẹt trạng thái "đã kích hoạt".
        for other in loadTransactions() where other.id != txID {
            guard other.state == .applied || other.state == .applying else { continue }
            _ = finalizeTransaction(other, tag: "restore", log: log)
        }
        return record
    }

    /// Kiểm tra nhanh xem file đích có còn khớp sha256 của gói đã áp không.
    /// Trả về nil nếu chưa đọc được container (chưa có grant sandbox) — không kết luận sai.
    /// Trả về false nếu container đọc được nhưng file đích đã mất hoặc khác hash.
    func isApplied(_ record: TxRecord) -> Bool? {
        guard fm.fileExists(atPath: record.containerPath) else { return nil }
        for file in record.files {
            let target = record.containerPath + "/" + file.relativePath
            guard fm.fileExists(atPath: target) else { return false }
            guard let data = try? Data(contentsOf: URL(fileURLWithPath: target)) else { return nil }
            if KoiPackage.sha256Hex(data) != file.newSha256 { return false }
        }
        return true
    }
}
