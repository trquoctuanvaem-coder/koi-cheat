import Foundation
import SwiftUI

/// Trạng thái & điều phối kích hoạt 1 chạm cho KoiCheat (dữ liệu tích hợp ẩn trong app bundle).
final class AppModel: ObservableObject {
    @Published var logLines: [String] = []
    @Published var busy = false
    @Published var connected = false
    @Published var reached = false
    @Published var activationStep: Int = 0   // 0=idle, 1=find data, 2=apply ui/fx, 3=finalize, 4=done
    @Published var status = "Chờ kích hoạt"
    @Published var detail = "Sẵn sàng đồng bộ thiết lập vào trò chơi."
    @Published var targetContainer: TargetContainer?
    @Published var bundledPackage: KoiPackage?
    @Published var activeTransaction: TxRecord?
    @Published var lastError: String?

    let engine: InjectionEngine
    let documents: URL

    init() {
        let docs = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        documents = docs
        engine = InjectionEngine(documents: docs)
    }

    // MARK: - Derived State

    var hasAppliedTx: Bool {
        guard let tx = activeTransaction else { return false }
        return tx.state == .applied || tx.state == .applying
    }

    var canActivate: Bool {
        !busy && bundledPackage != nil && !hasAppliedTx
    }

    var canRestore: Bool {
        !busy && hasAppliedTx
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
        }
        log("LỖI: \(message)")
    }

    // MARK: - Bootstrap

    func bootstrap() {
        Hotd0gBridge.installLogger { [weak self] line in
            self?.log("hotd0g: \(line)")
        }
        try? FileManager.default.createDirectory(at: engine.txRoot, withIntermediateDirectories: true)
        log("KoiCheat khởi động")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            self.loadBundledPackageInternal()
            self.reloadTransactionsInternal()
        }
    }

    private func loadBundledPackageInternal() {
        guard let url = Bundle.main.url(forResource: "koicheat", withExtension: "koi") else {
            fail("Thiếu dữ liệu cấu hình tích hợp trong ứng dụng.")
            return
        }
        do {
            let pkg = try KoiPackage(url: url)
            log("Đã nạp dữ liệu tích hợp: \(pkg.manifest.id) (\(pkg.manifest.files.count) tệp, \(pkg.totalBytes) B)")
            DispatchQueue.main.async {
                self.bundledPackage = pkg
            }
        } catch {
            fail("Dữ liệu tích hợp không hợp lệ: \(error.localizedDescription)")
        }
    }

    private func reloadTransactionsInternal(restored: Bool = false) {
        let records = engine.loadTransactions()
        let latestApplied = records.first { $0.state == .applied || $0.state == .applying }
        DispatchQueue.main.async {
            self.activeTransaction = latestApplied
            if restored {
                // Luôn mở khoá UI sau restore, kể cả khi còn tx khác chưa dọn được.
                self.lastError = nil
                self.busy = false
            }
            if latestApplied != nil {
                self.activationStep = 4
                self.status = "Đã kích hoạt"
                self.detail = "Đã áp dụng thành công. Sẵn sàng vào trận."
            } else if restored {
                self.activationStep = 0
                self.status = "Đã khôi phục"
                self.detail = "Đã đưa trò chơi về trạng thái gốc. Sẵn sàng kích hoạt lại."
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
                let record = try self.engine.apply(package: pkg, container: target) { line in
                    self.log(line)
                }
                self.updateState(step: 3, status: "Đang xử lý", detail: "Đang hoàn tất kích hoạt...")
                self.log("Kích hoạt xong — tx \(record.id)")
                DispatchQueue.main.async {
                    self.activeTransaction = record
                    self.activationStep = 4
                    self.status = "Đã kích hoạt"
                    self.detail = "Đã áp dụng thành công. Sẵn sàng vào trận."
                    self.busy = false
                }
            } catch {
                self.reloadTransactionsInternal()
                self.fail("Kích hoạt thất bại (đã tự hoàn tác): \(error.localizedDescription)")
            }
        }
    }

    // MARK: - One-Tap Restore

    func restoreOneTap() {
        guard canRestore, let tx = activeTransaction else { return }
        // Gọi từ main thread (Button action): chốt busy đồng bộ để chặn double-tap.
        busy = true
        lastError = nil
        activationStep = 2
        status = "Đang xử lý"
        detail = "Đang khôi phục thiết lập gốc của trò chơi..."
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
                self.reloadTransactionsInternal(restored: true)
            } catch {
                self.reloadTransactionsInternal()
                self.fail("Khôi phục thất bại: \(error.localizedDescription)")
            }
        }
    }
}
