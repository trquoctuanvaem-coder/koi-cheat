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

        do {
            for (index, entry) in package.manifest.files.enumerated() {
                let target = container.path + "/" + entry.path
                let targetURL = URL(fileURLWithPath: target)
                let parent = targetURL.deletingLastPathComponent()
                try fm.createDirectory(at: parent, withIntermediateDirectories: true)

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
            let rbOK = rollback(record, log: log)
            record.state = rbOK ? .rolledBack : .applying
            record.finishedAt = iso.string(from: Date())
            try? writeJournal(record)
            throw error
        }
    }

    // MARK: - Rollback / Restore

    /// Xoá/khôi phục một file trong giao dịch; trả về true nếu thành công.
    /// File payload `.bytes` LUÔN bị xoá thay vì tin backup: backup có thể là bản
    /// đã nhiễm payload từ lần trước, khôi phục nó sẽ trả lại file lỗi. Xoá đi để
    /// game tự tải/sinh lại bản gốc sạch từ kho của nó.
    /// File không phải payload: phục hồi từ backup nếu có, thiếu backup thì xoá.
    private func revertOne(_ file: TxFileRecord, containerPath: String, dir: URL,
                           tag: String, log: (String) -> Void) -> Bool {
        let targetURL = URL(fileURLWithPath: containerPath + "/" + file.relativePath)
        let isPayload = file.relativePath.lowercased().hasSuffix(".bytes")
        let backupRel = file.backupFile
        let backupURL = backupRel.map { dir.appendingPathComponent($0) }
        let hasBackup = backupURL.map { fm.fileExists(atPath: $0.path) } ?? false

        if isPayload || !file.existed || backupURL == nil || !hasBackup {
            if fm.fileExists(atPath: targetURL.path) {
                // File đã có từ trước, chưa có backup và nội dung không khớp payload
                // của gói này => vẫn là bản gốc chưa bị chạm: giữ nguyên, không xoá.
                if file.existed && !hasBackup,
                   let data = try? Data(contentsOf: targetURL),
                   KoiPackage.sha256Hex(data) != file.newSha256 {
                    log("  \(tag) giữ nguyên bản gốc \(file.relativePath)")
                    return true
                }
                do {
                    try fm.removeItem(at: targetURL)
                    log("  \(tag) xoá \(file.relativePath)")
                } catch {
                    log("  \(tag) LỖI xoá \(file.relativePath): \(error.localizedDescription)")
                    return false
                }
            }
            return true
        }

        do {
            if fm.fileExists(atPath: targetURL.path) { try fm.removeItem(at: targetURL) }
            try fm.createDirectory(at: targetURL.deletingLastPathComponent(),
                                   withIntermediateDirectories: true)
            try fm.copyItem(at: backupURL!, to: targetURL)
            log("  \(tag) khôi phục \(file.relativePath)")
            return true
        } catch {
            log("  \(tag) LỖI khôi phục \(file.relativePath): \(error.localizedDescription)")
            return false
        }
    }

    /// Rollback khi apply lỗi; dùng chung quy tắc với restore. Trả về false nếu còn file lỗi.
    private func rollback(_ record: TxRecord, log: (String) -> Void) -> Bool {
        let dir = txDir(record.id)
        var ok = true
        for file in record.files.reversed() {
            if !revertOne(file, containerPath: record.containerPath, dir: dir,
                          tag: "rollback", log: log) {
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
        var ok = true
        for file in rec.files.reversed() {
            if !revertOne(file, containerPath: rec.containerPath, dir: dir,
                          tag: tag, log: log) {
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
    /// Luôn xoá payload `.bytes` (để game tự tải/sinh lại bản gốc), không tin backup;
    /// đồng thời dọn mọi giao dịch cũ còn treo ở `.applied`/`.applying`.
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
        log("tx \(txID): bắt đầu restore (\(record.files.count) file)")
        var failed: [String] = []
        for file in record.files.reversed() {
            if !revertOne(file, containerPath: record.containerPath, dir: dir,
                          tag: "restore", log: log) {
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
    /// Trả về nil nếu không đọc được file (chưa có grant sandbox / file vắng) — không kết luận sai.
    func isApplied(_ record: TxRecord) -> Bool? {
        for file in record.files {
            let target = record.containerPath + "/" + file.relativePath
            guard let data = try? Data(contentsOf: URL(fileURLWithPath: target)) else { return nil }
            if KoiPackage.sha256Hex(data) != file.newSha256 { return false }
        }
        return true
    }
}
