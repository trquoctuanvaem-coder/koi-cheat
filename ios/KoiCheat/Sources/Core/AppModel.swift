import Foundation
import SwiftUI

/// Trạng thái + hành động của toàn app. Mọi thao tác blocking (hotd0g grant tới ~8s,
/// đọc/ghi container) chạy trên background queue rồi cập nhật UI trên main.
final class AppModel: ObservableObject {
    // Trạng thái UI
    @Published var logLines: [String] = []
    @Published var busy = false
    @Published var connected = false
    @Published var reached = false
    @Published var status = "Chưa khởi động"
    @Published var containers: [TargetContainer] = []
    @Published var selectedContainerID: String?
    @Published var showAllContainers = false
    @Published var packages: [KoiPackage] = []
    @Published var selectedPackageIndex: Int?
    @Published var activeTransaction: TxRecord?
    @Published var transactions: [TxRecord] = []
    @Published var lastError: String?

    let engine: InjectionEngine
    let documents: URL
    let packagesDir: URL

    private let iso = ISO8601DateFormatter()

    init() {
        let docs = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        documents = docs
        packagesDir = docs.appendingPathComponent("Packages", isDirectory: true)
        engine = InjectionEngine(documents: docs)
    }

    // MARK: - Helpers

    var documentsPath: String { documents.path }

    var selectedContainer: TargetContainer? {
        containers.first { $0.id == selectedContainerID }
    }

    var visibleContainers: [TargetContainer] {
        showAllContainers ? containers : containers.filter { $0.isTarget }
    }

    var selectedPackage: KoiPackage? {
        guard let index = selectedPackageIndex, packages.indices.contains(index) else { return nil }
        return packages[index]
    }

    var canInject: Bool {
        !busy && reached && selectedContainer != nil && selectedPackage != nil
    }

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

    private static let timeFormatter: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "HH:mm:ss"
        return f
    }()

    private func setBusy(_ value: Bool, status text: String? = nil) {
        DispatchQueue.main.async {
            self.busy = value
            if let text = text { self.status = text }
        }
    }

    private func fail(_ message: String) {
        DispatchQueue.main.async {
            self.lastError = message
            self.status = "Lỗi: \(message)"
        }
        log("LỖI: \(message)")
    }

    // MARK: - Bootstrap

    func bootstrap() {
        Hotd0gBridge.installLogger { [weak self] line in
            self?.log("hotd0g: \(line)")
        }
        try? FileManager.default.createDirectory(at: packagesDir, withIntermediateDirectories: true)
        try? FileManager.default.createDirectory(at: engine.txRoot, withIntermediateDirectories: true)
        log("KoiCheat khởi động — documents: \(documentsPath)")
        loadPackages()
        reloadTransactions()
        DispatchQueue.main.async { self.status = "Sẵn sàng" }
    }

    // MARK: - Sandbox

    /// Kết nối hotd0g + xin grant toàn bộ Data/Application + quét container.
    func escapeSandbox() {
        guard !busy else { return }
        setBusy(true, status: "Đang thoát sandbox (hotd0g)…")
        lastError = nil
        log("Bắt đầu chuỗi hotd0g…")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            let conn = SandboxService.connect()
            self.log(conn.detail)
            DispatchQueue.main.async { self.connected = conn.ok }
            guard conn.ok else {
                self.fail(conn.detail)
                self.setBusy(false)
                return
            }

            let grant = SandboxService.reachApplications()
            self.log(grant.detail)
            DispatchQueue.main.async { self.reached = grant.ok }
            guard grant.ok else {
                self.fail(grant.detail)
                self.setBusy(false)
                return
            }

            self.rescanInternal()
            self.reloadTransactionsInternal()
            self.setBusy(false, status: "Đã mở khoá Data/Application")
        }
    }

    /// Quét lại container (dùng sau lần escape đầu tiên).
    func rescan() {
        guard !busy else { return }
        setBusy(true, status: "Đang quét container…")
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            if !self.reached {
                let grant = SandboxService.reachApplications()
                self.log(grant.detail)
                DispatchQueue.main.async { self.reached = grant.ok }
                if !grant.ok {
                    self.fail(grant.detail)
                    self.setBusy(false)
                    return
                }
            }
            self.rescanInternal()
            self.setBusy(false, status: "Quét xong")
        }
    }

    private func rescanInternal() {
        let found = SandboxService.scanContainers()
        log("Tìm thấy \(found.count) container (\(found.filter { $0.isTarget }.count) khớp \(SandboxService.targetBundleID))")
        DispatchQueue.main.async {
            self.containers = found
            if let current = self.selectedContainerID,
               found.contains(where: { $0.id == current }) {
                // giữ lựa chọn cũ nếu còn tồn tại
            } else if let target = found.first(where: { $0.isTarget }) {
                self.selectedContainerID = target.id
                self.log("Tự chọn container Liên Quân: \(target.id)")
            } else {
                self.selectedContainerID = nil
            }
        }
    }

    // MARK: - Packages

    func loadPackages() {
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            let fm = FileManager.default
            let urls = (try? fm.contentsOfDirectory(at: self.packagesDir,
                                                    includingPropertiesForKeys: nil,
                                                    options: [.skipsHiddenFiles])) ?? []
            let koiURLs = urls.filter { $0.pathExtension.lowercased() == "koi" }
                .sorted { $0.lastPathComponent < $1.lastPathComponent }
            var loaded: [KoiPackage] = []
            for url in koiURLs {
                do {
                    let pkg = try KoiPackage(url: url)
                    loaded.append(pkg)
                    self.log("Gói \(url.lastPathComponent): \(pkg.manifest.id) v\(pkg.manifest.version), \(pkg.manifest.files.count) file")
                } catch {
                    self.log("Bỏ qua \(url.lastPathComponent): \(error.localizedDescription)")
                }
            }
            DispatchQueue.main.async {
                self.packages = loaded
                if let idx = self.selectedPackageIndex, idx >= loaded.count {
                    self.selectedPackageIndex = loaded.isEmpty ? nil : loaded.count - 1
                } else if self.selectedPackageIndex == nil, !loaded.isEmpty {
                    self.selectedPackageIndex = 0
                }
            }
        }
    }

    /// Copy file .koi người dùng chọn vào Documents/Packages rồi nạp lại.
    func importPackage(from url: URL) {
        log("Nhập gói: \(url.lastPathComponent)")
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            let scoped = url.startAccessingSecurityScopedResource()
            defer { if scoped { url.stopAccessingSecurityScopedResource() } }
            do {
                try FileManager.default.createDirectory(at: self.packagesDir,
                                                        withIntermediateDirectories: true)
                let dest = self.packagesDir.appendingPathComponent(url.lastPathComponent)
                if FileManager.default.fileExists(atPath: dest.path) {
                    try FileManager.default.removeItem(at: dest)
                }
                try FileManager.default.copyItem(at: url, to: dest)
                // Xác thực ngay trước khi nhận.
                let pkg = try KoiPackage(url: dest)
                self.log("Đã nhập \(url.lastPathComponent): \(pkg.manifest.name) (\(pkg.totalBytes) B)")
                DispatchQueue.main.async {
                    self.lastError = nil
                    self.loadPackages()
                }
            } catch {
                self.fail("Nhập gói thất bại: \(error.localizedDescription)")
            }
        }
    }

    func selectPackage(_ index: Int) {
        DispatchQueue.main.async { self.selectedPackageIndex = index }
    }

    // MARK: - Inject / Restore

    func injectSelected() {
        guard !busy, let pkg = selectedPackage, let container = selectedContainer else { return }
        setBusy(true, status: "Đang tiêm \(pkg.manifest.id)…")
        lastError = nil
        log("Tiêm \(pkg.manifest.id) vào \(container.bundleID) [\(container.id)]")

        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            guard SandboxService.ensureGrant(for: container) else {
                self.fail("Không có quyền ghi container \(container.id)")
                self.setBusy(false)
                return
            }
            do {
                let record = try self.engine.apply(package: pkg, container: container) { line in
                    self.log(line)
                }
                self.log("Tiêm xong — tx \(record.id)")
                DispatchQueue.main.async {
                    self.activeTransaction = record
                    self.status = "Đã tiêm \(pkg.manifest.name)"
                }
                self.reloadTransactionsInternal()
            } catch {
                self.lastError = error.localizedDescription
                self.log("Tiêm thất bại: \(error.localizedDescription)")
                self.setBusy(false, status: "Tiêm thất bại")
                self.reloadTransactionsInternal()
                return
            }
            self.setBusy(false)
        }
    }

    func restoreActive() {
        guard !busy, let tx = activeTransaction else { return }
        restore(txID: tx.id)
    }

    func restore(txID: String) {
        guard !busy else { return }
        setBusy(true, status: "Đang khôi phục \(String(txID.prefix(8)))…")
        lastError = nil
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            do {
                let record = try self.engine.restore(txID: txID) { line in
                    self.log(line)
                }
                DispatchQueue.main.async {
                    self.activeTransaction = record
                    self.status = "Đã khôi phục"
                }
            } catch {
                self.lastError = error.localizedDescription
                self.log("Khôi phục thất bại: \(error.localizedDescription)")
                self.setBusy(false, status: "Khôi phục thất bại")
                self.reloadTransactionsInternal()
                return
            }
            self.reloadTransactionsInternal()
            self.setBusy(false)
        }
    }

    func reloadTransactions() {
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            self?.reloadTransactionsInternal()
        }
    }

    private func reloadTransactionsInternal() {
        let records = engine.loadTransactions()
        var applied: TxRecord?
        for record in records where record.state == .applied {
            if applied == nil { applied = record }
            break
        }
        DispatchQueue.main.async {
            self.transactions = records
            if let current = self.activeTransaction {
                self.activeTransaction = records.first { $0.id == current.id } ?? current
            } else {
                self.activeTransaction = applied
            }
        }
    }

    // MARK: - Log

    func clearLogs() {
        DispatchQueue.main.async { self.logLines.removeAll() }
    }
}
