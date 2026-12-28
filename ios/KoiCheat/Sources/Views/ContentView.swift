import SwiftUI
import UIKit

// MARK: - Palette (Obsidian & Brushed Silver)

private enum KoiPalette {
    static let bg = Color(red: 0.027, green: 0.031, blue: 0.043)          // #07080B
    static let surface = Color(red: 0.067, green: 0.078, blue: 0.102)     // #11141A
    static let surfaceSoft = Color(red: 0.094, green: 0.110, blue: 0.141) // #181C24
    static let silverHi = Color(red: 0.910, green: 0.933, blue: 0.961)    // #E8EEF5
    static let silverMid = Color(red: 0.745, green: 0.788, blue: 0.843)   // #BEC9D7
    static let silverMuted = Color(red: 0.561, green: 0.608, blue: 0.678) // #8F9BAD
    static let border = Color.white.opacity(0.11)
    static let activeGreen = Color(red: 0.290, green: 0.871, blue: 0.502) // #4ADE80
    static let dangerRed = Color(red: 0.973, green: 0.443, blue: 0.443)   // #F87171
}

// MARK: - Main Single-Screen View (V2 Minimal One-Tap Style)

struct ContentView: View {
    @EnvironmentObject private var model: AppModel
    @State private var showLogs = false

    var body: some View {
        NavigationView {
            ZStack {
                // Deep obsidian backdrop with subtle brushed-silver radial sheen
                KoiPalette.bg.ignoresSafeArea()
                RadialGradient(
                    colors: [KoiPalette.silverMid.opacity(0.11), Color.clear],
                    center: .top,
                    startRadius: 10,
                    endRadius: 340
                )
                .ignoresSafeArea()

                ScrollView(showsIndicators: false) {
                    VStack(alignment: .leading, spacing: 22) {
                        headerSection
                        targetCard
                        statusCard
                        guideCard
                        if let error = model.lastError {
                            errorCard(error)
                        }
                        Text("Gói dữ liệu đã gắn sẵn trong ứng dụng. Không cần nhập tệp .koi bên ngoài.")
                            .font(.footnote)
                            .foregroundColor(KoiPalette.silverMuted)
                            .padding(.horizontal, 4)
                    }
                    .padding(.horizontal, 20)
                    .padding(.top, 14)
                    .padding(.bottom, 28)
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .principal) {
                    Text("KoiCheat")
                        .font(.subheadline.weight(.semibold))
                        .foregroundColor(KoiPalette.silverHi)
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button {
                        showLogs = true
                    } label: {
                        Image(systemName: "doc.text.magnifyingglass")
                            .font(.system(size: 16, weight: .medium))
                            .foregroundColor(KoiPalette.silverHi)
                            .frame(width: 36, height: 36)
                            .background(KoiPalette.surfaceSoft, in: Circle())
                            .overlay(Circle().stroke(KoiPalette.border, lineWidth: 1))
                    }
                    .accessibilityLabel("Nhật ký")
                }
            }
            .safeAreaInset(edge: .bottom) {
                bottomDock
            }
        }
        .navigationViewStyle(.stack)
        .sheet(isPresented: $showLogs) {
            LogSheetView()
                .environmentObject(model)
        }
        .preferredColorScheme(.dark)
    }

    // MARK: - Sections

    private var headerSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 8) {
                Circle()
                    .fill(statusDotColor)
                    .frame(width: 8, height: 8)
                Text("SILVER EDITION · 1.64.1")
                    .font(.caption2.weight(.bold))
                    .tracking(1.1)
                    .foregroundColor(KoiPalette.silverMid)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 6)
            .background(KoiPalette.surface, in: Capsule())
            .overlay(Capsule().stroke(KoiPalette.border, lineWidth: 1))

            Text("KoiCheat")
                .font(.system(size: 34, weight: .bold, design: .default))
                .foregroundStyle(
                    LinearGradient(
                        colors: [.white, KoiPalette.silverMid],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                )

            Text("Menu ESP & All-Hero Skin tích hợp sẵn")
                .font(.subheadline)
                .foregroundColor(KoiPalette.silverMuted)
        }
    }

    private var targetCard: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text("MỤC TIÊU")
                        .font(.caption2.weight(.semibold))
                        .tracking(0.8)
                        .foregroundColor(KoiPalette.silverMuted)
                    Text(SandboxService.targetBundleID)
                        .font(.system(.callout, design: .monospaced).weight(.medium))
                        .foregroundColor(KoiPalette.silverHi)
                        .textSelection(.enabled)
                }
                Spacer()
                stateBadge
            }

            Rectangle()
                .fill(KoiPalette.border)
                .frame(height: 1)

            HStack(spacing: 10) {
                Image(systemName: "shippingbox.fill")
                    .font(.system(size: 15, weight: .medium))
                    .foregroundColor(KoiPalette.silverHi)
                    .frame(width: 32, height: 32)
                    .background(KoiPalette.surfaceSoft, in: RoundedRectangle(cornerRadius: 9, style: .continuous))
                VStack(alignment: .leading, spacing: 2) {
                    Text("Gói tích hợp")
                        .font(.caption.weight(.semibold))
                        .foregroundColor(KoiPalette.silverHi)
                    Text(model.packageSummary)
                        .font(.caption2)
                        .foregroundColor(KoiPalette.silverMuted)
                }
                Spacer()
                Image(systemName: model.bundledPackage != nil ? "checkmark.seal.fill" : "exclamationmark.triangle.fill")
                    .foregroundColor(model.bundledPackage != nil ? KoiPalette.silverHi : KoiPalette.dangerRed)
            }
        }
        .padding(16)
        .background(KoiPalette.surface, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(KoiPalette.border, lineWidth: 1)
        )
    }

    private var statusCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 10) {
                Image(systemName: statusIconName)
                    .font(.system(size: 18, weight: .semibold))
                    .foregroundColor(statusDotColor)
                Text(model.status)
                    .font(.headline)
                    .foregroundColor(KoiPalette.silverHi)
                Spacer()
                if model.busy {
                    ProgressView()
                        .tint(.white)
                        .accessibilityLabel("Đang xử lý")
                }
            }

            Text(model.detail)
                .font(.subheadline)
                .foregroundColor(KoiPalette.silverMuted)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(KoiPalette.surface, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(KoiPalette.border, lineWidth: 1)
        )
    }

    private var guideCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("HƯỚNG DẪN NHANH")
                .font(.caption2.weight(.semibold))
                .tracking(0.8)
                .foregroundColor(KoiPalette.silverMuted)

            guideRow("1.circle.fill", "Đóng hẳn Liên Quân Mobile trước khi Kích hoạt hoặc Khôi phục.")
            guideRow("2.circle.fill", "Nhấn Kích hoạt, chờ báo hoàn tất rồi mở lại game.")
            guideRow("3.circle.fill", "Bật/tắt ESP và chọn trang phục ngay trong menu nổi của game.")
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(KoiPalette.surface.opacity(0.72), in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(KoiPalette.border, lineWidth: 1)
        )
    }

    private func guideRow(_ icon: String, _ text: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: icon)
                .font(.system(size: 15, weight: .medium))
                .foregroundColor(KoiPalette.silverMid)
                .padding(.top, 1)
            Text(text)
                .font(.subheadline)
                .foregroundColor(KoiPalette.silverMid)
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private func errorCard(_ message: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "exclamationmark.octagon.fill")
                .foregroundColor(KoiPalette.dangerRed)
                .padding(.top, 2)
            Text(message)
                .font(.footnote)
                .foregroundColor(KoiPalette.dangerRed)
                .textSelection(.enabled)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(KoiPalette.dangerRed.opacity(0.10), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(KoiPalette.dangerRed.opacity(0.35), lineWidth: 1)
        )
    }

    private var stateBadge: some View {
        let label = model.busy ? "Đang chạy" : (model.hasAppliedTx ? "Đã kích hoạt" : "Chờ")
        return Text(label)
            .font(.caption2.weight(.semibold))
            .foregroundColor(model.hasAppliedTx ? KoiPalette.activeGreen : KoiPalette.silverHi)
            .padding(.horizontal, 10)
            .padding(.vertical, 5)
            .background(
                (model.hasAppliedTx ? KoiPalette.activeGreen.opacity(0.14) : KoiPalette.surfaceSoft),
                in: Capsule()
            )
            .overlay(
                Capsule().stroke(
                    model.hasAppliedTx ? KoiPalette.activeGreen.opacity(0.45) : KoiPalette.border,
                    lineWidth: 1
                )
            )
    }

    private var bottomDock: some View {
        HStack(spacing: 12) {
            Button {
                model.activateOneTap()
            } label: {
                HStack(spacing: 8) {
                    if model.busy {
                        ProgressView()
                            .tint(KoiPalette.bg)
                    } else {
                        Image(systemName: model.hasAppliedTx ? "checkmark.circle.fill" : "bolt.fill")
                            .font(.system(size: 16, weight: .bold))
                    }
                    Text(primaryButtonTitle)
                        .font(.headline.weight(.bold))
                }
                .foregroundColor(KoiPalette.bg)
                .frame(maxWidth: .infinity)
                .frame(height: 54)
                .background(
                    LinearGradient(
                        colors: model.canActivate
                            ? [KoiPalette.silverHi, KoiPalette.silverMid]
                            : [KoiPalette.silverMuted.opacity(0.45), KoiPalette.silverMuted.opacity(0.35)],
                        startPoint: .top,
                        endPoint: .bottom
                    ),
                    in: RoundedRectangle(cornerRadius: 16, style: .continuous)
                )
                .overlay(
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .stroke(Color.white.opacity(model.canActivate ? 0.45 : 0.10), lineWidth: 1)
                )
            }
            .buttonStyle(.plain)
            .disabled(!model.canActivate)

            Button {
                model.restoreOneTap()
            } label: {
                Image(systemName: "arrow.counterclockwise")
                    .font(.system(size: 18, weight: .semibold))
                    .foregroundColor(model.canRestore ? KoiPalette.silverHi : KoiPalette.silverMuted.opacity(0.4))
                    .frame(width: 54, height: 54)
                    .background(KoiPalette.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 16, style: .continuous)
                            .stroke(model.canRestore ? KoiPalette.silverMid.opacity(0.55) : KoiPalette.border, lineWidth: 1)
                    )
            }
            .buttonStyle(.plain)
            .disabled(!model.canRestore)
            .accessibilityLabel("Khôi phục bản gốc")
        }
        .padding(.horizontal, 20)
        .padding(.top, 12)
        .padding(.bottom, 18)
        .background(
            KoiPalette.bg.opacity(0.96)
                .overlay(
                    Rectangle()
                        .fill(KoiPalette.border)
                        .frame(height: 1),
                    alignment: .top
                )
        )
    }

    private var primaryButtonTitle: String {
        if model.busy { return "Đang xử lý…" }
        if model.hasAppliedTx { return "Đã kích hoạt" }
        return "Kích hoạt"
    }

    private var statusDotColor: Color {
        if model.lastError != nil { return KoiPalette.dangerRed }
        if model.hasAppliedTx { return KoiPalette.activeGreen }
        return KoiPalette.silverHi
    }

    private var statusIconName: String {
        if model.lastError != nil { return "exclamationmark.triangle.fill" }
        if model.hasAppliedTx { return "checkmark.shield.fill" }
        return "bolt.shield.fill"
    }
}

// MARK: - Log Sheet

private struct LogSheetView: View {
    @EnvironmentObject private var model: AppModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationView {
            ScrollViewReader { proxy in
                ScrollView {
                    LazyVStack(alignment: .leading, spacing: 4) {
                        ForEach(Array(model.logLines.enumerated()), id: \.offset) { index, line in
                            Text(line)
                                .font(.system(size: 11, design: .monospaced))
                                .foregroundColor(line.contains("LỖI") ? KoiPalette.dangerRed : KoiPalette.silverHi)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .id(index)
                        }
                    }
                    .padding(14)
                }
                .background(KoiPalette.bg)
                .onChange(of: model.logLines.count) { count in
                    if count > 0 { proxy.scrollTo(count - 1, anchor: .bottom) }
                }
            }
            .navigationTitle("Nhật ký")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Đóng") { dismiss() }
                        .foregroundColor(KoiPalette.silverHi)
                }
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button {
                        UIPasteboard.general.string = model.logLines.joined(separator: "\n")
                    } label: {
                        Image(systemName: "doc.on.doc")
                    }
                    .foregroundColor(KoiPalette.silverHi)
                    .disabled(model.logLines.isEmpty)

                    Button {
                        model.clearLogs()
                    } label: {
                        Image(systemName: "trash")
                    }
                    .foregroundColor(KoiPalette.silverMuted)
                    .disabled(model.logLines.isEmpty)
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}
