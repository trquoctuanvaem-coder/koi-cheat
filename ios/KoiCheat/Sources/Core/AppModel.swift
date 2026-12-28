import Foundation
import SwiftUI

/// Trạng thái & điều phối kích hoạt 1 chạm cho KoiCheat (gói .koi gắn sẵn trong app bundle).
final class AppModel: ObservableObject {
    @Published var logLines: [String] = []
    @Published var busy = false
    @Published var connected = false
    @Published var reached = false
    @Published var status = "Sẵn sàng kích hoạt"
    @Published var detail = "Gói menu đã tích hợp sẵn trong ứng dụng. Nhấn Kích hoạt để áp dụng."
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
        activeTransaction?.state == .applied
    }

    var canActivate: Bool {
        !busy && bundledPackage != nil && !hasAppliedTx
    }

    var canRestore: Bool {
        !busy && hasAppliedTx
    }

    var packageSummary: String {
        guard let pkg = bundledPackage else { return "Chưa nạp được gói tích hợp" }
        let kb = max(1, pkg.totalBytes / 1024)
        return "\(pkg.manifest.files.count) tệp · \(kb) KB · SHA-256 OK"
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

    private func updateState(busy: Bool? = nil, status: String? = nil, detail: String? = nil) {
        DispatchQueue.main.async {
            if let busy = busy { self.busy = busy }
            if let status = status { self.status = status }
            if let detail = detail { self.detail = detail }
        }
    }

    private func fail(_ message: String) {
        DispatchQueue.main.async {
            self.lastError = message
            self.status = "Thao tác chưa hoàn tất"
            self.detail = "Xem lỗi bên dưới hoặc mở nhật ký để kiểm tra."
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
            fail("Không tìm thấy gói koicheat.koi trong bundle ứng dụng.")
            return
        }
        do {
            let pkg = try KoiPackage(url: url)
            log("Đã nạp gói tích hợp: \(pkg.manifest.id) (\(pkg.manifest.files.count) tệp, \(pkg.totalBytes) B)")
            DispatchQueue.main.async {
                self.bundledPackage = pkg
            }
        } catch {
            fail("Gói tích hợp không hợp lệ: \(error.localizedDescription)")
        }
    }

    private func reloadTransactionsInternal() {
        let records = engine.loadTransactions()
        let latestApplied = records.first { $0.state == .applied }
        DispatchQueue.main.async {
            self.activeTransaction = latestApplied
            if latestApplied != nil {
                self.status = "Đã kích hoạt"
                self.detail = "Gói menu đang được áp dụng. Mở Liên Quân Mobile để sử dụng hoặc nhấn Khôi phục để gỡ."
            } else if self.lastError == nil && !self.busy {
                self.status = "Chờ kích hoạt"
                self.detail = "Menu chỉ được áp dụng sau khi bạn nhấn Kích hoạt."
            }
        }
    }

    // MARK: - One-Tap Activate

    func activateOneTap() {
        guard canActivate, let pkg = bundledPackage else { return }
        DispatchQueue.main.async {
            self.busy = true
            self.lastError = nil
            self.status = "Đang kết nối hotd0g…"
            self.detail = "Đang xin quyền truy cập Data/Application."
        }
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
                self.updateState(status: "Đang mở khoá sandbox…", detail: "Xin quyền truy cập thư mục Data/Application.")
                let grant = SandboxService.reachApplications()
                self.log(grant.detail)
                DispatchQueue.main.async { self.reached = grant.ok }
                guard grant.ok else {
                    self.fail(grant.detail)
                    return
                }
            }

            self.updateState(status: "Đang dò Liên Quân Mobile…", detail: "Tìm container \(SandboxService.targetBundleID).")
            let containers = SandboxService.scanContainers { line in
                self.log(line)
            }
            self.log("Quét thấy \(containers.count) container")
            guard let target = containers.first(where: { $0.isTarget }) else {
                self.fail("Không tìm thấy container Liên Quân (\(SandboxService.targetBundleID)). Hãy chắc chắn game đã cài trên máy.")
                return
            }
            DispatchQueue.main.async { self.targetContainer = target }
            self.log("Khớp mục tiêu: \(target.id)")

            guard SandboxService.ensureGrant(for: target, log: { line in self.log(line) }) else {
                self.fail("Không có quyền ghi vào container \(target.id).")
                return
            }

            self.updateState(status: "Đang sao lưu & nạp gói…", detail: "Ghi HeroSkin_1.bytes và HeroSkin_2.bytes an toàn.")
            do {
                let record = try self.engine.apply(package: pkg, container: target) { line in
                    self.log(line)
                }
                self.log("Kích hoạt xong — tx \(record.id)")
                DispatchQueue.main.async {
                    self.activeTransaction = record
                    self.status = "Đã kích hoạt"
                    self.detail = "Nạp thành công. Mở Liên Quân Mobile để sử dụng menu Silver."
                    self.busy = false
                }
            } catch {
                self.reloadTransactionsInternal()
                self.fail("Nạp thất bại (đã tự hoàn tác): \(error.localizedDescription)")
            }
        }
    }

    // MARK: - One-Tap Restore

    func restoreOneTap() {
        guard canRestore, let tx = activeTransaction else { return }
        DispatchQueue.main.async {
            self.busy = true
            self.lastError = nil
            self.status = "Đang khôi phục tệp gốc…"
            self.detail = "Đưa container Liên Quân về trạng thái ban đầu."
        }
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

            do {
                _ = try self.engine.restore(txID: tx.id) { line in
                    self.log(line)
                }
                self.log("Khôi phục xong — tx \(tx.id)")
                DispatchQueue.main.async {
                    self.activeTransaction = nil
                    self.status = "Đã khôi phục tệp gốc"
                    self.detail = "Mở lại Liên Quân để hoàn tất gỡ menu. Bạn có thể Kích hoạt lại bất cứ lúc nào."
                    self.busy = false
                }
            } catch {
                self.reloadTransactionsInternal()
                self.fail("Khôi phục thất bại: \(error.localizedDescription)")
            }
        }
    }
}
