import Foundation
import SwiftUI

/// Trạng thái & điều phối kích hoạt 1 chạm cho KoiCheat (dữ liệu tích hợp ẩn trong app bundle).
final class AppModel: ObservableObject {
    @Published var logLines: [String] = []
    @Published var busy = false
    @Published var restoring = false
    @Published var connected = false
    @Published var reached = false
    @Published var activationStep: Int = 0   // 0=idle, 1=find data, 2=apply ui/fx, 3=finalize, 4=done
    @Published var status = "Chờ kích hoạt"
    @Published var detail = "Sẵn sàng đồng bộ thiết lập vào trò chơi."
    @Published var targetContainer: TargetContainer?
    @Published var bundledPackage: KoiPackage?
    @Published var activeTransaction: TxRecord?
    @Published var activeTxMatchesPackage = false
    @Published var activeFilesIntact = false
    @Published var lastError: String?

    let engine: InjectionEngine
    let documents: URL

    init() {
        let docs = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        documents = docs
        engine = InjectionEngine(documents: docs)
    }

    // MARK: - Derived State

    /// Giao dịch đang treo (applied/applying) trong journal, bất kể còn khớp gói hiện tại hay không.
    private var activeTx: TxRecord? {
        guard let tx = activeTransaction else { return nil }
        return (tx.state == .applied || tx.state == .applying) ? tx : nil
    }

    /// Chỉ coi là "đã kích hoạt" khi tx khớp đúng gói tích hợp hiện tại VÀ file trên đĩa còn nguyên hash.
    var hasAppliedTx: Bool {
        activeTx != nil && activeTxMatchesPackage && activeFilesIntact
    }

    /// Tx cũ từ IPA trước (hoặc file đích đã bị đổi/xoá) → cần cập nhật/kích hoạt lại.
    var hasStalePackage: Bool {
        activeTx != nil && !activeTxMatchesPackage
    }

    var hasRepairNeeded: Bool {
        activeTx != nil && activeTxMatchesPackage && !activeFilesIntact
    }

    var hasPendingUpdate: Bool {
        hasStalePackage || hasRepairNeeded
    }

    var canActivate: Bool {
        !busy && bundledPackage != nil && !hasAppliedTx
    }

    var canRestore: Bool {
        !busy && (hasAppliedTx || hasPendingUpdate)
    }

    var activationProgress: CGFloat {
        if hasAppliedTx && !busy { return 1.0 }
        if !busy { return 0.0 }
        switch activationStep {
        case 1: return 0.36
        case 2: return 0.68
        case 3: return 0.90
        case 4: return 1.0
        default: return 0.18
        }
    }

    // MARK: - Logging

    private static let timeFormatter: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "HH:mm:ss"
        return f
    }()

    func log(_ message: String) {
        let stamp = Self.timeFormatter.string(from: Date())
        let line = "[\(stamp)] \(message)"
        DispatchQueue.main.async {
            self.logLines.append(line)
            if self.logLines.count > 600 {
                self.logLines.removeFirst(self.logLines.count - 600)
            }
        }
    }

    func clearLogs() {
        DispatchQueue.main.async { self.logLines.removeAll() }
    }

    private func updateState(
        busy: Bool? = nil,
        step: Int? = nil,
        status: String? = nil,
        detail: String? = nil
    ) {
        DispatchQueue.main.async {
            if let busy = busy { self.busy = busy }
            if let step = step { self.activationStep = step }
            if let status = status { self.status = status }
            if let detail = detail { self.detail = detail }
        }
    }

    private func fail(_ message: String) {
        DispatchQueue.main.async {
            self.lastError = message
            self.status = "Chưa hoàn tất"
            self.detail = "Thao tác bị gián đoạn. Kiểm tra chi tiết hoặc nhật ký."
            self.activationStep = self.hasAppliedTx ? 4 : 0
            self.busy = false
            self.restoring = false
        }
        log("LỖI: \(message)")
    }

    // MARK: - Bootstrap

    func bootstrap() {
        Hotd0gBridge.installLogger { [weak self] line in
            self?.log("hotd0g: \(line)")
        }
        try? FileManager.default.createDirectory(at: engine.txRoot, withIntermediateDirectories: true)
        log("Koicheat khởi động")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            let pkg = self.loadBundledPackageInternal()
            self.reloadTransactionsInternal(package: pkg)
        }
    }

    @discardableResult
    private func loadBundledPackageInternal() -> KoiPackage? {
        guard let url = Bundle.main.url(forResource: "koicheat", withExtension: "koi") else {
            fail("Thiếu dữ liệu cấu hình tích hợp trong ứng dụng.")
            return nil
        }
        do {
            let pkg = try KoiPackage(url: url)
            log("Đã nạp dữ liệu tích hợp: \(pkg.manifest.id) (\(pkg.manifest.files.count) tệp, \(pkg.totalBytes) B)")
            DispatchQueue.main.async {
                self.bundledPackage = pkg
            }
            return pkg
        } catch {
            fail("Dữ liệu tích hợp không hợp lệ: \(error.localizedDescription)")
            return nil
        }
    }

    /// Tx có đúng danh sách file + sha256 như gói tích hợp hiện tại không.
    private static func txMatchesPackage(_ tx: TxRecord, _ pkg: KoiPackage) -> Bool {
        guard tx.files.count == pkg.manifest.files.count else { return false }
        var hashByPath: [String: String] = [:]
        for f in tx.files { hashByPath[f.relativePath] = f.newSha256 }
        for entry in pkg.manifest.files {
            guard hashByPath[entry.path] == entry.sha256 else { return false }
        }
        return true
    }

    private func reloadTransactionsInternal(restored: Bool = false, package pkg: KoiPackage? = nil) {
        let records = engine.loadTransactions()
        let active = records.filter { $0.state == .applied || $0.state == .applying }
        let resolvedPkg = pkg ?? bundledPackage
        let latestApplied = active.first { tx in
            guard let p = resolvedPkg else { return false }
            return Self.txMatchesPackage(tx, p)
        } ?? active.first
        var matchesPkg = false
        var filesIntact = false
        if let tx = latestApplied {
            if let p = resolvedPkg {
                matchesPkg = Self.txMatchesPackage(tx, p)
            } else {
                // Không có gói để đối chiếu: giữ trạng thái cũ để còn nút khôi phục.
                matchesPkg = true
            }
            // nil = chưa đọc được (chưa có grant) → coi như còn nguyên, không báo động giả.
            filesIntact = engine.isApplied(tx) ?? true
        }
        DispatchQueue.main.async {
            self.activeTransaction = latestApplied
            self.activeTxMatchesPackage = matchesPkg
            self.activeFilesIntact = filesIntact
            if restored {
                // Luôn mở khoá UI và làm mới sạch trạng thái hash/container sau khi khôi phục.
                self.lastError = nil
                self.busy = false
                self.restoring = false
            }
            if let tx = latestApplied {
                if matchesPkg && filesIntact {
                    self.activationStep = 4
                    self.status = "Đã kích hoạt"
                    self.detail = "Đã áp dụng thành công. Sẵn sàng vào trận."
                } else if !matchesPkg {
                    self.activationStep = 0
                    self.status = "Có bản cập nhật"
                    self.detail = "Phiên bản mới đã sẵn sàng. Chạm để cập nhật vào trò chơi (tx \(tx.id.prefix(8)))."
                } else {
                    self.activationStep = 0
                    self.status = "Cần kích hoạt lại"
                    self.detail = "Dữ liệu trò chơi đã thay đổi. Chạm để đồng bộ lại."
                }
            } else if restored {
                self.activeTransaction = nil
                self.activeTxMatchesPackage = false
                self.activeFilesIntact = false
                self.activationStep = 0
                self.status = "Đã khôi phục"
                self.detail = "Đã trả lại bản gốc cho trò chơi. Sẵn sàng kích hoạt lại."
                self.log("Xác minh sau khôi phục: sạch nguyên bản")
            } else if self.lastError == nil && !self.busy {
                self.activationStep = 0
                self.status = "Chờ kích hoạt"
                self.detail = "Sẵn sàng đồng bộ thiết lập vào trò chơi."
            }
        }
    }

    // MARK: - One-Tap Activate

    func activateOneTap() {
        guard canActivate, let pkg = bundledPackage else { return }
        // Gọi từ main thread (Button action): chốt busy đồng bộ để chặn double-tap.
        busy = true
        lastError = nil
        activationStep = 1
        status = "Đang xử lý"
        detail = "Đang đồng bộ thiết lập vào trò chơi..."
        log("Bắt đầu kích hoạt 1 chạm: \(pkg.manifest.id)")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }

            if !self.connected {
                let conn = SandboxService.connect()
                self.log(conn.detail)
                DispatchQueue.main.async { self.connected = conn.ok }
                guard conn.ok else {
                    self.fail(conn.detail)
                    return
                }
            }

            if !self.reached {
                self.updateState(step: 1, status: "Đang xử lý", detail: "Đang tìm vùng dữ liệu trò chơi...")
                let grant = SandboxService.reachApplications()
                self.log(grant.detail)
                DispatchQueue.main.async { self.reached = grant.ok }
                guard grant.ok else {
                    self.fail(grant.detail)
                    return
                }
            }

            self.updateState(step: 1, status: "Đang xử lý", detail: "Đang kết nối dữ liệu Liên Quân Mobile...")
            let containers = SandboxService.scanContainers { line in
                self.log(line)
            }
            self.log("Quét thấy \(containers.count) container")
            guard let target = containers.first(where: { $0.isTarget }) else {
                self.fail("Không tìm thấy trò chơi Liên Quân (\(SandboxService.targetBundleID)). Hãy chắc chắn game đã cài trên máy.")
                return
            }
            DispatchQueue.main.async { self.targetContainer = target }
            self.log("Khớp mục tiêu: \(target.id)")

            guard SandboxService.ensureGrant(for: target, log: { line in self.log(line) }) else {
                self.fail("Không có quyền truy cập vùng dữ liệu trò chơi.")
                return
            }

            self.updateState(step: 2, status: "Đang xử lý", detail: "Đang đồng bộ thiết lập vào trò chơi...")
            do {
                // Dọn mọi giao dịch cũ còn treo (kể cả payload cũ trong container) TRƯỚC khi áp gói mới.
                // Nếu không dọn, tx cũ còn .applied sẽ khiến lần restore sau xoá nhầm payload mới.
                let oldTxs = self.engine.loadTransactions().filter {
                    $0.state == .applied || $0.state == .applying
                }
                for old in oldTxs {
                    do {
                        _ = try self.engine.restore(txID: old.id) { line in self.log(line) }
                        self.log("Đã dọn giao dịch cũ \(old.id)")
                    } catch InjectionError.notRestorable(let id) {
                        self.log("Giao dịch cũ \(id) đã được dọn trước đó")
                    } catch {
                        self.log("Dọn giao dịch cũ \(old.id) lỗi: \(error.localizedDescription)")
                        if old.containerPath == target.path {
                            throw error
                        }
                    }
                }
                let record = try self.engine.apply(package: pkg, container: target) { line in
                    self.log(line)
                }
                self.updateState(step: 3, status: "Đang xử lý", detail: "Đang hoàn tất kích hoạt...")
                self.log("Kích hoạt xong — tx \(record.id)")
                DispatchQueue.main.async {
                    self.activeTransaction = record
                    self.activeTxMatchesPackage = true
                    self.activeFilesIntact = true
                    self.activationStep = 4
                    self.status = "Đã kích hoạt"
                    self.detail = "Đã áp dụng thành công. Hãy tắt hẳn game rồi mở lại nếu game đang chạy."
                    self.busy = false
                }
            } catch {
                self.reloadTransactionsInternal(package: pkg)
                self.fail("Kích hoạt thất bại (đã tự hoàn tác): \(error.localizedDescription)")
            }
        }
    }

    // MARK: - One-Tap Restore

    func restoreOneTap() {
        guard canRestore, let tx = activeTransaction else { return }
        let pkg = bundledPackage
        // Gọi từ main thread (Button action): chốt busy đồng bộ để chặn double-tap.
        busy = true
        restoring = true
        lastError = nil
        activationStep = 2
        status = "Đang khôi phục"
        detail = "Đang khôi phục thiết lập gốc của trò chơi..."
        let restoreStarted = Date()
        log("Bắt đầu khôi phục tx \(tx.id)")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }

            if !self.connected {
                let conn = SandboxService.connect()
                self.log(conn.detail)
                DispatchQueue.main.async { self.connected = conn.ok }
                guard conn.ok else {
                    self.fail(conn.detail)
                    return
                }
            }
            if !self.reached {
                let grant = SandboxService.reachApplications()
                self.log(grant.detail)
                DispatchQueue.main.async { self.reached = grant.ok }
                guard grant.ok else {
                    self.fail(grant.detail)
                    return
                }
            }

            let restoreTarget = TargetContainer(
                id: URL(fileURLWithPath: tx.containerPath).lastPathComponent,
                path: tx.containerPath,
                bundleID: SandboxService.targetBundleID
            )
            let grantOK = SandboxService.ensureGrant(for: restoreTarget, log: { line in self.log(line) })
            if !grantOK && FileManager.default.fileExists(atPath: tx.containerPath) {
                self.fail("Không có quyền truy cập vùng dữ liệu trò chơi.")
                return
            }

            do {
                _ = try self.engine.restore(txID: tx.id) { line in
                    self.log(line)
                }
                self.log("Khôi phục xong — tx \(tx.id)")
                // Giữ màn hình khôi phục xanh tối thiểu 1.8s để animation 0→100% chạy trọn vẹn,
                // sau đó quét xác minh lại journal & hash container ở background queue.
                let elapsed = Date().timeIntervalSince(restoreStarted)
                let remaining = max(0.0, 1.8 - elapsed)
                DispatchQueue.global(qos: .userInitiated).asyncAfter(deadline: .now() + remaining) {
                    self.reloadTransactionsInternal(restored: true, package: pkg)
                }
            } catch {
                self.reloadTransactionsInternal(package: pkg)
                self.fail("Khôi phục thất bại: \(error.localizedDescription)")
            }
        }
    }
}
