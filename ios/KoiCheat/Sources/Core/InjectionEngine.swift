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

    var errorDescription: String? {
        switch self {
        case .txNotFound(let id): return "Không tìm thấy giao dịch \(id)"
        case .alreadyRestored: return "Giao dịch đã được khôi phục từ trước"
        case .missingBackup(let p): return "Thiếu bản backup: \(p)"
        case .targetMissing(let p): return "Container không tồn tại: \(p)"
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
            rollback(record, log: log)
            record.state = .rolledBack
            record.finishedAt = iso.string(from: Date())
            try? writeJournal(record)
            throw error
        }
    }

    // MARK: - Rollback / Restore

    /// Khôi phục theo chiều ngược lại; dùng chung cho rollback khi apply lỗi.
    private func rollback(_ record: TxRecord, log: (String) -> Void) {
        let dir = txDir(record.id)
        for file in record.files.reversed() {
            let target = record.containerPath + "/" + file.relativePath
            let targetURL = URL(fileURLWithPath: target)
            if file.existed, let backupRel = file.backupFile {
                let backupURL = dir.appendingPathComponent(backupRel)
                if fm.fileExists(atPath: backupURL.path) {
                    do {
                        if fm.fileExists(atPath: target) { try fm.removeItem(at: targetURL) }
                        try fm.createDirectory(at: targetURL.deletingLastPathComponent(),
                                               withIntermediateDirectories: true)
                        try fm.copyItem(at: backupURL, to: targetURL)
                        log("  rollback khôi phục \(file.relativePath)")
                    } catch {
                        log("  rollback LỖI khôi phục \(file.relativePath): \(error.localizedDescription)")
                    }
                } else {
                    log("  rollback thiếu backup \(file.relativePath)")
                }
            } else {
                if fm.fileExists(atPath: target) {
                    do {
                        try fm.removeItem(at: targetURL)
                        log("  rollback xoá \(file.relativePath)")
                    } catch {
                        log("  rollback LỖI xoá \(file.relativePath): \(error.localizedDescription)")
                    }
                }
            }
        }
    }

    /// Restore một giao dịch đã apply (hoặc đang dở dang).
    func restore(txID: String, log: @escaping (String) -> Void = { _ in }) throws -> TxRecord {
        var record = try readJournal(txID)
        guard record.state != .restored else { throw InjectionError.alreadyRestored }
        guard record.state != .rolledBack else {
            record.state = .rolledBack
            return record
        }
        guard fm.fileExists(atPath: record.containerPath) else {
            throw InjectionError.targetMissing(record.containerPath)
        }

        let dir = txDir(txID)
        log("tx \(txID): bắt đầu restore (\(record.files.count) file)")
        for file in record.files.reversed() {
            let target = record.containerPath + "/" + file.relativePath
            let targetURL = URL(fileURLWithPath: target)
            if file.existed {
                guard let backupRel = file.backupFile else {
                    throw InjectionError.missingBackup(file.relativePath)
                }
                let backupURL = dir.appendingPathComponent(backupRel)
                guard fm.fileExists(atPath: backupURL.path) else {
                    throw InjectionError.missingBackup(file.relativePath)
                }
                if fm.fileExists(atPath: target) { try fm.removeItem(at: targetURL) }
                try fm.createDirectory(at: targetURL.deletingLastPathComponent(),
                                       withIntermediateDirectories: true)
                try fm.copyItem(at: backupURL, to: targetURL)
                log("  khôi phục \(file.relativePath)")
            } else if fm.fileExists(atPath: target) {
                try fm.removeItem(at: targetURL)
                log("  xoá \(file.relativePath)")
            }
        }
        record.state = .restored
        record.finishedAt = iso.string(from: Date())
        try writeJournal(record)
        log("tx \(txID): restored")
        return record
    }

    /// Kiểm tra nhanh xem file đích có còn khớp sha256 của gói đã áp không.
    func isApplied(_ record: TxRecord) -> Bool {
        for file in record.files {
            let target = record.containerPath + "/" + file.relativePath
            guard let data = try? Data(contentsOf: URL(fileURLWithPath: target)) else { return false }
            if KoiPackage.sha256Hex(data) != file.newSha256 { return false }
        }
        return true
    }
}
