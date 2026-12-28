import SwiftUI
import UniformTypeIdentifiers

// MARK: - Root

struct ContentView: View {
    @EnvironmentObject private var model: AppModel
    @State private var tab = 0

    var body: some View {
        TabView(selection: $tab) {
            NavigationView { DashboardView() }
                .navigationViewStyle(.stack)
                .tabItem { Label("Tổng quan", systemImage: "house.fill") }
                .tag(0)

            NavigationView { TargetView() }
                .navigationViewStyle(.stack)
                .tabItem { Label("Mục tiêu", systemImage: "scope") }
                .tag(1)

            NavigationView { PayloadView() }
                .navigationViewStyle(.stack)
                .tabItem { Label("Gói .koi", systemImage: "shippingbox.fill") }
                .tag(2)

            NavigationView { LogView() }
                .navigationViewStyle(.stack)
                .tabItem { Label("Nhật ký", systemImage: "terminal.fill") }
                .tag(3)
        }
        .accentColor(.orange)
    }
}

// MARK: - Shared bits

private struct StatusPill: View {
    let title: String
    let ok: Bool

    var body: some View {
        HStack(spacing: 6) {
            Circle()
                .fill(ok ? Color.green : Color.secondary.opacity(0.5))
                .frame(width: 9, height: 9)
            Text(title)
                .font(.caption.weight(.semibold))
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 5)
        .background(Color(.secondarySystemBackground))
        .clipShape(Capsule())
    }
}

private struct Card<Content: View>: View {
    let title: String
    let content: Content

    init(_ title: String, @ViewBuilder content: () -> Content) {
        self.title = title
        self.content = content()
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(title.uppercased())
                .font(.caption.weight(.bold))
                .foregroundColor(.secondary)
            content
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .background(Color(.secondarySystemBackground))
        .cornerRadius(14)
    }
}

// MARK: - Dashboard

struct DashboardView: View {
    @EnvironmentObject private var model: AppModel

    var body: some View {
        ScrollView {
            VStack(spacing: 14) {
                Card("Trạng thái") {
                    HStack {
                        Circle()
                            .fill(model.reached ? Color.green : (model.connected ? Color.orange : Color.red))
                            .frame(width: 12, height: 12)
                        Text(model.status)
                            .font(.headline)
                        Spacer()
                        if model.busy { ProgressView() }
                    }
                    HStack(spacing: 8) {
                        StatusPill(title: "hotd0g", ok: model.connected)
                        StatusPill(title: "Data/Application", ok: model.reached)
                        StatusPill(title: "Liên Quân", ok: model.selectedContainer?.isTarget ?? false)
                    }
                }

                Card("Thoát sandbox (hotd0g)") {
                    Text("Chuỗi: VoiceShortcuts XPC → PhotosFileProvider bookmark → sandbox_extension_consume cho toàn bộ Data/Application. Chỉ cần chạy một lần mỗi phiên.")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                    Button {
                        model.escapeSandbox()
                    } label: {
                        HStack {
                            Image(systemName: "lock.open.fill")
                            Text(model.connected ? "Chạy lại chuỗi hotd0g" : "Thoát sandbox (hotd0g)")
                            Spacer()
                            if model.busy { ProgressView().color(.white) }
                        }
                        .padding(.vertical, 4)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.orange)
                    .disabled(model.busy)

                    Button {
                        model.rescan()
                    } label: {
                        Label("Dò lại container", systemImage: "arrow.clockwise")
                    }
                    .buttonStyle(.bordered)
                    .disabled(model.busy || !model.reached)
                }

                Card("Tóm tắt") {
                    row("Container", "\(model.containers.count)")
                    row("Khớp Liên Quân", model.selectedContainer.map { "\($0.id.prefix(8))…" } ?? "—")
                    row("Gói .koi", "\(model.packages.count)")
                    row("Giao dịch", "\(model.transactions.count)")
                    if let tx = model.activeTransaction {
                        Divider()
                        Text("Giao dịch hiện tại: \(tx.packageName) — \(tx.state.rawValue)")
                            .font(.footnote)
                        Button(role: .destructive) {
                            model.restoreActive()
                        } label: {
                            Label("Khôi phục (Restore)", systemImage: "arrow.uturn.backward")
                        }
                        .buttonStyle(.bordered)
                        .disabled(model.busy)
                    }
                }

                if let error = model.lastError {
                    Card("Lỗi gần nhất") {
                        Text(error)
                            .font(.footnote)
                            .foregroundColor(.red)
                    }
                }
            }
            .padding()
        }
        .navigationTitle("KoiCheat")
    }

    @ViewBuilder
    private func row(_ title: String, _ value: String) -> some View {
        HStack {
            Text(title).foregroundColor(.secondary)
            Spacer()
            Text(value).fontWeight(.medium)
        }
        .font(.subheadline)
    }
}

// MARK: - Target containers

struct TargetView: View {
    @EnvironmentObject private var model: AppModel

    var body: some View {
        List {
            Section {
                Toggle("Hiện tất cả container", isOn: $model.showAllContainers)
            } footer: {
                Text("Mặc định chỉ hiện container của \(SandboxService.targetBundleID).")
            }

            if !model.reached {
                Section {
                    Text("Chưa mở khoá Data/Application. Quay lại tab Tổng quan và chạy Thoát sandbox.")
                        .foregroundColor(.secondary)
                }
            } else if model.visibleContainers.isEmpty {
                Section {
                    Text(model.busy ? "Đang quét…" : "Không tìm thấy container nào.")
                        .foregroundColor(.secondary)
                }
            } else {
                Section("Container (\(model.visibleContainers.count))") {
                    ForEach(model.visibleContainers) { container in
                        Button {
                            model.selectedContainerID = container.id
                        } label: {
                            HStack(alignment: .top, spacing: 10) {
                                Image(systemName: model.selectedContainerID == container.id
                                      ? "largecircle.fill.circle" : "circle")
                                    .foregroundColor(container.isTarget ? .orange : .secondary)
                                VStack(alignment: .leading, spacing: 3) {
                                    Text(container.bundleID)
                                        .font(.subheadline.weight(container.isTarget ? .bold : .regular))
                                        .foregroundColor(.primary)
                                    Text(container.id)
                                        .font(.caption2.monospaced())
                                        .foregroundColor(.secondary)
                                    if container.isTarget {
                                        Text("Liên Quân Mobile — mục tiêu")
                                            .font(.caption2)
                                            .foregroundColor(.orange)
                                    }
                                }
                                Spacer()
                            }
                            .padding(.vertical, 2)
                        }
                    }
                }
            }
        }
        .listStyle(.insetGrouped)
        .navigationTitle("Mục tiêu")
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button {
                    model.rescan()
                } label: {
                    Image(systemName: "arrow.clockwise")
                }
                .disabled(model.busy || !model.reached)
            }
        }
    }
}

// MARK: - Packages + inject

struct PayloadView: View {
    @EnvironmentObject private var model: AppModel
    @State private var showImporter = false

    var body: some View {
        List {
            Section {
                Button {
                    showImporter = true
                } label: {
                    Label("Nhập gói .koi…", systemImage: "square.and.arrow.down")
                }
                .disabled(model.busy)
                Text("Gói được sao vào Documents/Packages và kiểm tra magic/sha256 trước khi nhận.")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }

            Section("Gói đã nạp (\(model.packages.count))") {
                if model.packages.isEmpty {
                    Text("Chưa có gói nào. Dùng tool tools/make_probe.py để tạo dist/probe.koi rồi nhập vào đây.")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                } else {
                    ForEach(Array(model.packages.enumerated()), id: \.offset) { index, pkg in
                        Button {
                            model.selectPackage(index)
                        } label: {
                            HStack(alignment: .top, spacing: 10) {
                                Image(systemName: model.selectedPackageIndex == index
                                      ? "largecircle.fill.circle" : "circle")
                                    .foregroundColor(.orange)
                                VStack(alignment: .leading, spacing: 3) {
                                    Text(pkg.manifest.name)
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundColor(.primary)
                                    Text("\(pkg.manifest.id) · v\(pkg.manifest.version) · \(pkg.manifest.author)")
                                        .font(.caption2)
                                        .foregroundColor(.secondary)
                                    Text("\(pkg.manifest.files.count) file · \(pkg.totalBytes) B")
                                        .font(.caption2)
                                        .foregroundColor(.secondary)
                                    if !pkg.manifest.note.isEmpty {
                                        Text(pkg.manifest.note)
                                            .font(.caption)
                                            .foregroundColor(.secondary)
                                    }
                                }
                                Spacer()
                            }
                            .padding(.vertical, 2)
                        }
                    }
                }
            }

            if let pkg = model.selectedPackage {
                Section("File trong gói \(pkg.manifest.id)") {
                    ForEach(Array(pkg.manifest.files.enumerated()), id: \.offset) { _, file in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(file.path)
                                .font(.caption.monospaced())
                            Text("\(file.mode) · \(file.size) B · \(file.sha256.prefix(12))…")
                                .font(.caption2)
                                .foregroundColor(.secondary)
                        }
                    }
                }
            }

            Section("Tiêm vào container") {
                if let container = model.selectedContainer {
                    Label("\(container.bundleID) — \(container.id.prefix(8))…", systemImage: "scope")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                } else {
                    Text("Chưa chọn container Liên Quân (tab Mục tiêu).")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Button {
                    model.injectSelected()
                } label: {
                    HStack {
                        Image(systemName: "bolt.fill")
                        Text("Tiêm gói đã chọn (Inject)")
                        Spacer()
                        if model.busy { ProgressView() }
                    }
                    .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .tint(.orange)
                .disabled(!model.canInject)

                if let tx = model.activeTransaction {
                    Divider()
                    VStack(alignment: .leading, spacing: 4) {
                        Text("Giao dịch: \(tx.packageName)")
                            .font(.subheadline.weight(.semibold))
                        Text("id \(tx.id) · \(tx.state.rawValue)")
                            .font(.caption2.monospaced())
                            .foregroundColor(.secondary)
                        Text("bắt đầu \(tx.startedAt)")
                            .font(.caption2)
                            .foregroundColor(.secondary)
                    }
                    Button(role: .destructive) {
                        model.restoreActive()
                    } label: {
                        Label("Khôi phục bản gốc", systemImage: "arrow.uturn.backward")
                    }
                    .buttonStyle(.bordered)
                    .disabled(model.busy || tx.state == .restored || tx.state == .rolledBack)
                }
            }
        }
        .listStyle(.insetGrouped)
        .navigationTitle("Gói .koi")
        .fileImporter(isPresented: $showImporter,
                      allowedContentTypes: [UTType.data],
                      allowsMultipleSelection: false) { result in
            switch result {
            case .success(let urls):
                if let url = urls.first { model.importPackage(from: url) }
            case .failure(let error):
                model.log("Chọn file lỗi: \(error.localizedDescription)")
            }
        }
    }
}

// MARK: - Log

struct LogView: View {
    @EnvironmentObject private var model: AppModel

    var body: some View {
        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 2) {
                    ForEach(Array(model.logLines.enumerated()), id: \.offset) { index, line in
                        Text(line)
                            .font(.system(size: 11, design: .monospaced))
                            .foregroundColor(line.contains("LỖI") ? .red : .primary)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .id(index)
                    }
                }
                .padding(10)
            }
            .background(Color(.systemGroupedBackground))
            .onChange(of: model.logLines.count) { count in
                if count > 0 { proxy.scrollTo(count - 1, anchor: .bottom) }
            }
        }
        .navigationTitle("Nhật ký")
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button("Xoá") { model.clearLogs() }
            }
        }
    }
}
