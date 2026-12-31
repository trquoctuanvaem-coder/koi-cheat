import SwiftUI
import UIKit

// MARK: - Palette (Hỏa Hoa Crimson + Băng Lam Restore)

private enum KoiPalette {
    // Warm (Sẵn sàng / Đã kích hoạt)
    static let warmBg = Color(red: 0.047, green: 0.016, blue: 0.024)          // #0C0406
    static let warmCardTop = Color(red: 0.140, green: 0.060, blue: 0.065)
    static let warmCardBottom = Color(red: 0.070, green: 0.028, blue: 0.032)
    static let warmBorder = Color(red: 0.855, green: 0.431, blue: 0.196)      // #DA6E32
    static let warmPill = Color(red: 0.180, green: 0.075, blue: 0.063)        // #2E1310
    static let amber = Color(red: 0.941, green: 0.643, blue: 0.361)           // #F0A45C
    static let fire = Color(red: 1.000, green: 0.478, blue: 0.176)            // #FF7A2D
    static let crimson = Color(red: 0.886, green: 0.227, blue: 0.118)         // #E23A1E
    static let gold = Color(red: 1.000, green: 0.824, blue: 0.478)            // #FFD27A
    static let green = Color(red: 0.373, green: 0.890, blue: 0.604)           // #5FE39A
    static let danger = Color(red: 0.973, green: 0.443, blue: 0.443)          // #F87171
    static let textPrimary = Color(red: 1.000, green: 0.957, blue: 0.918)     // #FFF4EA
    static let textSecondary = Color(red: 0.812, green: 0.663, blue: 0.612)   // #CFA99C
    static let textMuted = Color(red: 0.604, green: 0.459, blue: 0.420)       // #9A756B

    // Cool (Đang khôi phục gốc)
    static let coolBg = Color(red: 0.016, green: 0.063, blue: 0.098)          // #041019
    static let coolCardTop = Color(red: 0.055, green: 0.176, blue: 0.243)
    static let coolCardBottom = Color(red: 0.027, green: 0.090, blue: 0.137)
    static let coolBorder = Color(red: 0.373, green: 0.882, blue: 1.000)      // #5FE1FF
    static let coolBlue = Color(red: 0.180, green: 0.545, blue: 1.000)        // #2E8BFF
    static let coolPill = Color(red: 0.051, green: 0.192, blue: 0.290)
    static let coolText = Color(red: 0.831, green: 0.957, blue: 1.000)

    static func bg(cool: Bool) -> Color { cool ? coolBg : warmBg }
    static func cardTop(cool: Bool) -> Color { cool ? coolCardTop : warmCardTop }
    static func cardBottom(cool: Bool) -> Color { cool ? coolCardBottom : warmCardBottom }
    static func accent(cool: Bool) -> Color { cool ? coolBorder : amber }
}

// MARK: - Glass Card Modifier

private struct GlassCard: ViewModifier {
    let cool: Bool
    let hot: Bool

    func body(content: Content) -> some View {
        content
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .fill(
                        LinearGradient(
                            colors: [
                                KoiPalette.cardTop(cool: cool).opacity(0.88),
                                KoiPalette.cardBottom(cool: cool).opacity(0.94)
                            ],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
            )
            .overlay(
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .stroke(
                        LinearGradient(
                            colors: cool
                                ? [KoiPalette.coolBorder.opacity(0.50), KoiPalette.coolBlue.opacity(0.20)]
                                : [Color(red: 1.0, green: 0.62, blue: 0.33).opacity(hot ? 0.78 : 0.44),
                                   Color(red: 0.85, green: 0.35, blue: 0.16).opacity(0.16)],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        ),
                        lineWidth: 1
                    )
            )
            .shadow(
                color: cool
                    ? Color(red: 0.20, green: 0.70, blue: 1.0).opacity(0.16)
                    : Color(red: 1.0, green: 0.42, blue: 0.16).opacity(hot ? 0.32 : 0.10),
                radius: hot ? 18 : 10,
                x: 0,
                y: 6
            )
    }
}

private extension View {
    func glassCard(cool: Bool, hot: Bool = false) -> some View {
        modifier(GlassCard(cool: cool, hot: hot))
    }
}

private struct StatusRowData: Identifiable {
    let id: Int
    let dot: Color
    let title: String
    let value: String
    let valueColor: Color
    let active: Bool
}

// MARK: - Main Screen

struct ContentView: View {
    @EnvironmentObject private var model: AppModel
    @Environment(\.scenePhase) private var scenePhase
    @State private var showLogs = false
    @State private var restoreStart = Date()
    @State private var spin = false
    @State private var didStartActivate = false
    @State private var didStartRestore = false

    private var isCool: Bool { model.restoring }
    private var isBurning: Bool { model.hasAppliedTx && !model.restoring }
    private var isSceneActive: Bool { scenePhase == .active }

    var body: some View {
        GeometryReader { rootGeo in
            ZStack {
                KoiPalette.bg(cool: isCool).ignoresSafeArea()

                if isCool {
                    RestoreOverlay(start: restoreStart, isPaused: !isSceneActive)
                        .ignoresSafeArea()
                } else {
                    FireEmberOverlay(
                        isBurning: isBurning,
                        isActivating: model.busy,
                        isPaused: !isSceneActive
                    )
                    .ignoresSafeArea()
                }

                ScrollView(showsIndicators: false) {
                    VStack(spacing: 0) {
                        hero(topInset: rootGeo.safeAreaInsets.top)

                        VStack(spacing: 14) {
                            targetCard
                            statusCard
                            miniRow
                            if let error = model.lastError, !model.restoring {
                                errorCard(error)
                            }
                        }
                        .padding(.horizontal, 16)
                        .padding(.top, 2)
                        .padding(.bottom, 136)
                    }
                }
                .ignoresSafeArea(edges: .top)
            }
            .overlay(alignment: .bottom) { bottomDock }
            .overlay(edgeGlow)
            .animation(.easeInOut(duration: 0.35), value: isCool)
            .animation(.easeInOut(duration: 0.35), value: isBurning)
        }
        .onChange(of: model.restoring) { value in
            if value {
                restoreStart = Date()
                spin = false
                withAnimation(.linear(duration: 1.0).repeatForever(autoreverses: false)) {
                    spin = true
                }
            } else {
                withAnimation(.easeOut(duration: 0.25)) {
                    spin = false
                }
                if didStartRestore {
                    didStartRestore = false
                    if model.lastError == nil {
                        UINotificationFeedbackGenerator().notificationOccurred(.success)
                    }
                }
            }
        }
        .onChange(of: model.busy) { busy in
            if !busy && didStartActivate {
                didStartActivate = false
                if model.hasAppliedTx && !model.restoring && model.lastError == nil {
                    UINotificationFeedbackGenerator().notificationOccurred(.success)
                }
            }
        }
        .onChange(of: model.lastError) { err in
            if err != nil {
                didStartActivate = false
                didStartRestore = false
                UINotificationFeedbackGenerator().notificationOccurred(.error)
            }
        }
        .sheet(isPresented: $showLogs) {
            LogSheetView()
                .environmentObject(model)
        }
        .preferredColorScheme(.dark)
    }

    // MARK: - Helpers

    private func restoreProgress(at date: Date) -> Double {
        let t = date.timeIntervalSince(restoreStart)
        return min(max(t / 1.8, 0.0), 1.0)
    }

    // MARK: - Hero Banner (Trăng Máu + Avatar Hỏa Linh)

    private func hero(topInset: CGFloat) -> some View {
        GeometryReader { geo in
            let w = geo.size.width
            let h: CGFloat = 326
            ZStack(alignment: .top) {
                Image("BloodMoon")
                    .resizable()
                    .aspectRatio(contentMode: .fill)
                    .frame(width: w, height: h)
                    .clipped()
                    .hueRotation(.degrees(isCool ? 168 : 0))
                    .saturation(isCool ? 0.72 : 1.0)
                    .overlay(
                        LinearGradient(
                            stops: [
                                .init(color: Color.black.opacity(0.30), location: 0.00),
                                .init(color: Color.clear, location: 0.26),
                                .init(color: KoiPalette.bg(cool: isCool).opacity(0.50), location: 0.64),
                                .init(color: KoiPalette.bg(cool: isCool).opacity(0.96), location: 0.88),
                                .init(color: KoiPalette.bg(cool: isCool), location: 1.00)
                            ],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                    )
                    .overlay(
                        Color(red: 0.05, green: 0.42, blue: 0.62)
                            .opacity(isCool ? 0.26 : 0.0)
                    )
                    .animation(.easeInOut(duration: 0.4), value: isCool)

                VStack(spacing: 0) {
                    HStack {
                        Spacer()
                        logButton
                    }
                    .padding(.horizontal, 18)
                    .padding(.top, max(topInset - 2, 44))

                    Spacer(minLength: 0)

                    HStack(alignment: .center, spacing: 12) {
                        avatar
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Koicheat")
                                .font(.system(size: 27, weight: .bold))
                                .foregroundColor(KoiPalette.textPrimary)
                                .shadow(color: .black.opacity(0.65), radius: 4, x: 0, y: 1)
                            Text("Liên Quân Mobile")
                                .font(.system(size: 13, weight: .medium))
                                .foregroundColor(KoiPalette.textPrimary.opacity(0.82))
                                .shadow(color: .black.opacity(0.55), radius: 3, x: 0, y: 1)
                        }
                        Spacer(minLength: 6)
                        stateBadge
                    }
                    .padding(.horizontal, 18)
                    .padding(.bottom, 22)
                }
                .frame(width: w, height: h)
            }
            .frame(width: w, height: h)
        }
        .frame(height: 326)
    }

    private var logButton: some View {
        Button {
            showLogs = true
        } label: {
            Image(systemName: "doc.text")
                .font(.system(size: 15, weight: .semibold))
                .foregroundColor(KoiPalette.textPrimary.opacity(0.92))
                .frame(width: 40, height: 40)
                .background(Color.black.opacity(0.42), in: Circle())
                .overlay(
                    Circle()
                        .stroke((isCool ? KoiPalette.coolBorder : KoiPalette.warmBorder).opacity(0.55), lineWidth: 1)
                )
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Nhật ký")
    }

    private var avatar: some View {
        Image("FlameAvatar")
            .resizable()
            .aspectRatio(contentMode: .fill)
            .frame(width: 58, height: 58)
            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
            .hueRotation(.degrees(isCool ? 170 : 0))
            .saturation(isCool ? 0.86 : 1.0)
            .overlay(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .stroke(
                        LinearGradient(
                            colors: isCool
                                ? [KoiPalette.coolText, KoiPalette.coolBorder, KoiPalette.coolBlue]
                                : [KoiPalette.gold, KoiPalette.fire, KoiPalette.crimson],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        ),
                        lineWidth: 2
                    )
            )
            .shadow(color: (isCool ? KoiPalette.coolBorder : KoiPalette.fire).opacity(0.55), radius: 12, x: 0, y: 4)
            .animation(.easeInOut(duration: 0.4), value: isCool)
    }

    private func badgeCapsule(label: String, dot: Color, textColor: Color, bg: Color, border: Color, glowingDot: Bool) -> some View {
        HStack(spacing: 6) {
            Circle()
                .fill(dot)
                .frame(width: 7, height: 7)
                .shadow(color: glowingDot ? dot.opacity(0.85) : Color.clear, radius: 4)
            Text(label)
                .font(.system(size: 11.5, weight: .semibold))
                .foregroundColor(textColor)
                .lineLimit(1)
        }
        .padding(.horizontal, 11)
        .padding(.vertical, 7)
        .background(bg.opacity(0.92), in: Capsule())
        .overlay(Capsule().stroke(border, lineWidth: 1))
    }

    @ViewBuilder
    private var stateBadge: some View {
        if isCool {
            TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: !isSceneActive)) { ctx in
                let pct = Int((restoreProgress(at: ctx.date) * 100).rounded())
                badgeCapsule(
                    label: "Đang gỡ · \(pct)%",
                    dot: KoiPalette.coolBorder,
                    textColor: KoiPalette.coolText,
                    bg: KoiPalette.coolPill,
                    border: KoiPalette.coolBorder.opacity(0.55),
                    glowingDot: true
                )
            }
        } else if isBurning {
            badgeCapsule(
                label: "Đang bùng cháy",
                dot: KoiPalette.fire,
                textColor: Color(red: 1.0, green: 0.89, blue: 0.76),
                bg: Color(red: 0.24, green: 0.11, blue: 0.06),
                border: KoiPalette.fire.opacity(0.55),
                glowingDot: true
            )
        } else if model.busy {
            badgeCapsule(
                label: "Đang xử lý",
                dot: KoiPalette.amber,
                textColor: KoiPalette.textPrimary,
                bg: Color(red: 0.25, green: 0.13, blue: 0.07),
                border: KoiPalette.amber.opacity(0.55),
                glowingDot: true
            )
        } else if model.hasPendingUpdate {
            badgeCapsule(
                label: "Có bản cập nhật",
                dot: KoiPalette.fire,
                textColor: Color(red: 1.0, green: 0.89, blue: 0.76),
                bg: KoiPalette.warmPill,
                border: KoiPalette.fire.opacity(0.50),
                glowingDot: true
            )
        } else if model.lastError != nil {
            badgeCapsule(
                label: "Chưa hoàn tất",
                dot: KoiPalette.danger,
                textColor: KoiPalette.textPrimary,
                bg: KoiPalette.warmPill,
                border: KoiPalette.danger.opacity(0.45),
                glowingDot: false
            )
        } else {
            badgeCapsule(
                label: "Chờ kích hoạt",
                dot: KoiPalette.textSecondary,
                textColor: KoiPalette.textPrimary.opacity(0.92),
                bg: KoiPalette.warmPill,
                border: KoiPalette.warmBorder.opacity(0.42),
                glowingDot: false
            )
        }
    }

    // MARK: - Target Card

    private var targetDescription: String {
        if isCool {
            return "Đang quét dọn file patch và trả lại bản gốc sạch sẽ cho trò chơi..."
        }
        if isBurning {
            return "Đã nạp gói giao diện & cấu hình thành công. Hiệu ứng lửa đang hoạt động."
        }
        if model.hasPendingUpdate {
            return model.detail
        }
        if model.busy {
            return "Đang nạp gói giao diện & cấu hình vào trò chơi..."
        }
        return "Trò chơi đang ở trạng thái gốc. Chạm kích hoạt để nạp giao diện & cấu hình."
    }

    private var targetCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .firstTextBaseline) {
                Text(isCool ? "TIẾN TRÌNH KHÔI PHỤC" : "MỤC TIÊU TRÒ CHƠI")
                    .font(.system(size: 11, weight: .bold))
                    .tracking(1.1)
                    .foregroundColor(KoiPalette.accent(cool: isCool))

                Spacer()

                if isCool {
                    TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: !isSceneActive)) { ctx in
                        Text("\(Int((restoreProgress(at: ctx.date) * 100).rounded()))%")
                            .font(.system(size: 11, weight: .bold))
                            .foregroundColor(KoiPalette.coolBorder)
                    }
                } else if isBurning {
                    Text("Đã kích hoạt")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundColor(KoiPalette.green)
                } else if model.hasPendingUpdate {
                    Text("Cần đồng bộ")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundColor(KoiPalette.amber)
                } else {
                    Text("iOS 1.64.1")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundColor(KoiPalette.amber.opacity(0.92))
                }
            }

            Text(SandboxService.targetBundleID)
                .font(.system(size: 17, weight: .bold))
                .foregroundColor(KoiPalette.textPrimary)
                .textSelection(.enabled)

            Text(targetDescription)
                .font(.system(size: 13, weight: .regular))
                .foregroundColor(KoiPalette.textSecondary)
                .lineSpacing(2)
                .fixedSize(horizontal: false, vertical: true)

            progressBar
                .padding(.top, 2)
        }
        .glassCard(cool: isCool, hot: isBurning)
    }

    @ViewBuilder
    private var progressBar: some View {
        if isCool {
            TimelineView(.animation(minimumInterval: 1.0 / 60.0, paused: !isSceneActive)) { ctx in
                progressBarShape(p: restoreProgress(at: ctx.date), cool: true)
            }
        } else {
            progressBarShape(
                p: isBurning ? 1.0 : (model.busy ? Double(model.activationProgress) : 0.22),
                cool: false
            )
        }
    }

    private func progressBarShape(p: Double, cool: Bool) -> some View {
        GeometryReader { geo in
            let fullW = max(1, geo.size.width)
            let clamped = min(max(p, 0.0), 1.0)
            ZStack(alignment: .leading) {
                Capsule()
                    .fill(Color.white.opacity(0.08))
                    .frame(height: 5)

                if clamped > 0.001 {
                    Capsule()
                        .fill(
                            LinearGradient(
                                colors: cool
                                    ? [KoiPalette.coolBlue, Color(red: 0.30, green: 0.78, blue: 1.0), Color(red: 0.55, green: 0.94, blue: 1.0)]
                                    : [Color(red: 0.95, green: 0.25, blue: 0.16),
                                       Color(red: 1.0, green: 0.55, blue: 0.22),
                                       Color(red: 1.0, green: 0.85, blue: 0.42)],
                                startPoint: .leading,
                                endPoint: .trailing
                            )
                        )
                        .frame(width: max(5, fullW * CGFloat(clamped)), height: 5)
                        .shadow(color: (cool ? KoiPalette.coolBorder : KoiPalette.fire).opacity(0.55), radius: 5, x: 0, y: 0)
                }
            }
            .frame(height: 6)
        }
        .frame(height: 6)
    }

    // MARK: - Activity Status Card

    private var statusTitle: String {
        isCool ? "CÁC BƯỚC LÀM SẠCH" : "TRẠNG THÁI HOẠT ĐỘNG"
    }

    private var statusRows: [StatusRowData] {
        if isCool {
            return [
                StatusRowData(id: 0, dot: KoiPalette.green, title: "Gỡ gói giao diện & cấu hình", value: "Hoàn tất", valueColor: KoiPalette.green, active: false),
                StatusRowData(id: 1, dot: KoiPalette.coolBorder, title: "Trả tệp trò chơi nguyên bản", value: "Đang chạy", valueColor: KoiPalette.coolBorder, active: true),
                StatusRowData(id: 2, dot: KoiPalette.textMuted, title: "Xác minh toàn vẹn gốc", value: "Tiếp theo", valueColor: KoiPalette.textMuted, active: false)
            ]
        }
        if isBurning {
            return [
                StatusRowData(id: 0, dot: KoiPalette.green, title: "Kết nối trò chơi", value: "Đã kết nối", valueColor: KoiPalette.green, active: false),
                StatusRowData(id: 1, dot: KoiPalette.green, title: "Đồng bộ giao diện & cấu hình", value: "Hoàn tất", valueColor: KoiPalette.green, active: false),
                StatusRowData(id: 2, dot: KoiPalette.fire, title: "Hiệu ứng lửa cháy", value: "Đang cháy", valueColor: KoiPalette.fire, active: true)
            ]
        }
        if model.busy {
            let s = model.activationStep
            return [
                StatusRowData(
                    id: 0,
                    dot: s > 1 ? KoiPalette.green : KoiPalette.amber,
                    title: "Kết nối trò chơi",
                    value: s > 1 ? "Hoàn tất" : "Đang chạy...",
                    valueColor: s > 1 ? KoiPalette.green : KoiPalette.amber,
                    active: s <= 1
                ),
                StatusRowData(
                    id: 1,
                    dot: s > 2 ? KoiPalette.green : (s == 2 ? KoiPalette.amber : KoiPalette.textMuted),
                    title: "Đồng bộ giao diện & cấu hình",
                    value: s > 2 ? "Hoàn tất" : (s == 2 ? "Đang chạy..." : "Chờ"),
                    valueColor: s > 2 ? KoiPalette.green : (s == 2 ? KoiPalette.amber : KoiPalette.textMuted),
                    active: s == 2
                ),
                StatusRowData(
                    id: 2,
                    dot: s >= 3 ? KoiPalette.fire : KoiPalette.textMuted,
                    title: "Hiệu ứng lửa cháy",
                    value: s >= 3 ? "Đang chạy..." : "Chờ",
                    valueColor: s >= 3 ? KoiPalette.fire : KoiPalette.textMuted,
                    active: s >= 3
                )
            ]
        }
        if model.hasPendingUpdate {
            return [
                StatusRowData(id: 0, dot: KoiPalette.green, title: "Kết nối trò chơi", value: "Hoàn tất", valueColor: KoiPalette.green, active: false),
                StatusRowData(id: 1, dot: KoiPalette.amber, title: "Đồng bộ giao diện & cấu hình", value: "Sẵn sàng", valueColor: KoiPalette.amber, active: true),
                StatusRowData(
                    id: 2,
                    dot: KoiPalette.textMuted,
                    title: "Hiệu ứng lửa cháy",
                    value: model.hasStalePackage ? "Chờ cập nhật" : "Chờ kích hoạt lại",
                    valueColor: KoiPalette.textMuted,
                    active: false
                )
            ]
        }
        return [
            StatusRowData(id: 0, dot: KoiPalette.textMuted, title: "Kết nối trò chơi", value: "Chờ", valueColor: KoiPalette.textMuted, active: false),
            StatusRowData(id: 1, dot: KoiPalette.textMuted, title: "Đồng bộ giao diện & cấu hình", value: "Chờ", valueColor: KoiPalette.textMuted, active: false),
            StatusRowData(id: 2, dot: KoiPalette.textMuted, title: "Hiệu ứng lửa cháy", value: "Chưa bật", valueColor: KoiPalette.textMuted, active: false)
        ]
    }

    private var statusCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(statusTitle)
                .font(.system(size: 11, weight: .bold))
                .tracking(1.1)
                .foregroundColor(KoiPalette.accent(cool: isCool))

            VStack(spacing: 0) {
                ForEach(statusRows) { row in
                    statusRow(row)
                    if row.id < statusRows.count - 1 {
                        Rectangle()
                            .fill(Color.white.opacity(0.07))
                            .frame(height: 1)
                            .padding(.vertical, 11)
                    }
                }
            }
        }
        .glassCard(cool: isCool, hot: isBurning)
    }

    private func statusRow(_ row: StatusRowData) -> some View {
        HStack(spacing: 10) {
            Circle()
                .fill(row.dot)
                .frame(width: 8, height: 8)
                .shadow(color: row.active ? row.dot.opacity(0.85) : row.dot.opacity(0.35), radius: row.active ? 4 : 2)
            Text(row.title)
                .font(.system(size: 13.5, weight: .semibold))
                .foregroundColor(KoiPalette.textPrimary)
                .lineLimit(1)
                .minimumScaleFactor(0.82)
            Spacer(minLength: 8)
            Text(row.value)
                .font(.system(size: 12, weight: .medium))
                .foregroundColor(row.valueColor)
                .lineLimit(1)
        }
    }

    // MARK: - Mini Cards

    private var miniRow: some View {
        HStack(spacing: 12) {
            miniCard(label: miniFirst.label, title: miniFirst.title, sub: miniFirst.sub, subColor: miniFirst.color)
            miniCard(label: miniSecond.label, title: miniSecond.title, sub: miniSecond.sub, subColor: miniSecond.color)
        }
    }

    private var miniFirst: (label: String, title: String, sub: String, color: Color) {
        if isCool {
            return ("QUÉT LÀM SẠCH", "Đang quét sạch", "Xoá cache patch", KoiPalette.coolBorder)
        }
        if isBurning {
            return ("GÓI TÀI NGUYÊN", "koicheat.koi", "Đang hoạt động", KoiPalette.amber)
        }
        if model.hasPendingUpdate {
            return ("GÓI TÀI NGUYÊN", "koicheat.koi", "Sẵn sàng đồng bộ", KoiPalette.amber)
        }
        return ("GÓI TÀI NGUYÊN", "koicheat.koi", "Hợp lệ SHA-256", KoiPalette.green)
    }

    private var miniSecond: (label: String, title: String, sub: String, color: Color) {
        if isCool {
            return ("TRẠNG THÁI GỐC", "100% nguyên bản", "An toàn tài khoản", Color(red: 0.60, green: 0.93, blue: 1.0))
        }
        if isBurning {
            return ("BẢN SAO LƯU GỐC", "Đã lưu an toàn", "Chạm để gỡ", KoiPalette.amber)
        }
        return ("KHÔI PHỤC GỐC", "An toàn 1 chạm", "Sẵn sàng sao lưu", KoiPalette.amber)
    }

    private func miniCard(label: String, title: String, sub: String, subColor: Color) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(label)
                .font(.system(size: 9.5, weight: .bold))
                .tracking(0.8)
                .foregroundColor(KoiPalette.accent(cool: isCool))
                .lineLimit(1)
                .minimumScaleFactor(0.8)
            Text(title)
                .font(.system(size: 15, weight: .bold))
                .foregroundColor(KoiPalette.textPrimary)
                .lineLimit(1)
                .minimumScaleFactor(0.75)
            Text(sub)
                .font(.system(size: 10.5, weight: .semibold))
                .foregroundColor(subColor)
                .lineLimit(1)
                .minimumScaleFactor(0.75)
        }
        .frame(maxWidth: .infinity, minHeight: 72, alignment: .topLeading)
        .glassCard(cool: isCool, hot: isBurning)
    }

    // MARK: - Error Card

    private func errorCard(_ message: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "exclamationmark.octagon.fill")
                .foregroundColor(KoiPalette.danger)
                .padding(.top, 2)
            Text(message)
                .font(.footnote)
                .foregroundColor(KoiPalette.danger)
                .textSelection(.enabled)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(KoiPalette.danger.opacity(0.11), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(KoiPalette.danger.opacity(0.40), lineWidth: 1)
        )
    }

    // MARK: - Bottom Dock

    private var primaryButtonGradient: LinearGradient {
        if isCool {
            return LinearGradient(
                colors: [
                    Color(red: 0.12, green: 0.48, blue: 0.86),
                    Color(red: 0.20, green: 0.70, blue: 0.95),
                    Color(red: 0.38, green: 0.88, blue: 1.0)
                ],
                startPoint: .leading,
                endPoint: .trailing
            )
        }
        return LinearGradient(
            colors: [
                Color(red: 1.0, green: 0.83, blue: 0.42),
                Color(red: 1.0, green: 0.52, blue: 0.22),
                Color(red: 0.90, green: 0.24, blue: 0.13)
            ],
            startPoint: .leading,
            endPoint: .trailing
        )
    }

    private var primaryDisabled: Bool {
        if isCool { return true }
        if isBurning { return false }
        return !model.canActivate
    }

    private var bottomDock: some View {
        HStack(spacing: 10) {
            Button(action: primaryAction) {
                primaryButtonLabel
            }
            .buttonStyle(.plain)
            .disabled(primaryDisabled)

            Button(action: resetAction) {
                ZStack {
                    if isCool {
                        RestoreRings(isPaused: !isSceneActive)
                    }
                    Image(systemName: "arrow.clockwise")
                        .font(.system(size: 19, weight: .semibold))
                        .foregroundColor(
                            isCool
                                ? KoiPalette.coolBorder
                                : (model.canRestore ? KoiPalette.amber : KoiPalette.amber.opacity(0.35))
                        )
                        .rotationEffect(.degrees(spin ? 360 : 0))
                        .frame(width: 56, height: 56)
                        .background(
                            RoundedRectangle(cornerRadius: 18, style: .continuous)
                                .fill(
                                    LinearGradient(
                                        colors: isCool
                                            ? [Color(red: 0.06, green: 0.20, blue: 0.28), Color(red: 0.03, green: 0.10, blue: 0.16)]
                                            : [Color(red: 0.14, green: 0.06, blue: 0.065).opacity(0.95),
                                               Color(red: 0.07, green: 0.03, blue: 0.03).opacity(0.95)],
                                        startPoint: .topLeading,
                                        endPoint: .bottomTrailing
                                    )
                                )
                        )
                        .overlay(
                            RoundedRectangle(cornerRadius: 18, style: .continuous)
                                .stroke(
                                    isCool
                                        ? KoiPalette.coolBorder.opacity(0.60)
                                        : KoiPalette.warmBorder.opacity(model.canRestore ? 0.62 : 0.26),
                                    lineWidth: 1
                                )
                        )
                        .shadow(color: isCool ? KoiPalette.coolBorder.opacity(0.32) : Color.clear, radius: 12)
                }
                .frame(width: 56, height: 56)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(!model.canRestore || model.restoring)
            .accessibilityLabel("Khôi phục bản gốc")
        }
        .padding(.horizontal, 16)
        .padding(.top, 14)
        .padding(.bottom, 12)
        .background(
            LinearGradient(
                colors: [
                    KoiPalette.bg(cool: isCool).opacity(0.0),
                    KoiPalette.bg(cool: isCool).opacity(0.86),
                    KoiPalette.bg(cool: isCool).opacity(0.99)
                ],
                startPoint: .top,
                endPoint: .bottom
            )
            .ignoresSafeArea(edges: .bottom)
        )
    }

    private var primaryButtonLabel: some View {
        HStack(spacing: 9) {
            if isCool {
                ProgressView()
                    .progressViewStyle(CircularProgressViewStyle())
                    .tint(.white)
                    .scaleEffect(0.85)
                Text("Đang khôi phục gốc...")
            } else if isBurning {
                Image(systemName: "play.fill")
                    .font(.system(size: 14, weight: .bold))
                Text("Mở Liên Quân Mobile")
            } else if model.busy {
                ProgressView()
                    .progressViewStyle(CircularProgressViewStyle())
                    .tint(Color(red: 0.24, green: 0.08, blue: 0.035))
                    .scaleEffect(0.85)
                Text("Đang kích hoạt...")
            } else {
                Text(model.hasPendingUpdate ? "Cập nhật ngay" : "Kích hoạt ngay")
            }
        }
        .font(.system(size: 17, weight: .bold))
        .foregroundColor(isCool ? Color.white : Color(red: 0.24, green: 0.08, blue: 0.035))
        .lineLimit(1)
        .minimumScaleFactor(0.85)
        .frame(maxWidth: .infinity)
        .frame(height: 56)
        .background(primaryButtonGradient, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(
                    isCool
                        ? Color(red: 0.65, green: 0.95, blue: 1.0).opacity(0.62)
                        : Color.white.opacity(0.28),
                    lineWidth: 1
                )
        )
        .shadow(
            color: (isCool ? KoiPalette.coolBorder : KoiPalette.fire).opacity(isCool ? 0.45 : 0.42),
            radius: 16,
            x: 0,
            y: 6
        )
    }

    @ViewBuilder
    private var edgeGlow: some View {
        if isBurning {
            RoundedRectangle(cornerRadius: 34, style: .continuous)
                .stroke(
                    LinearGradient(
                        colors: [
                            Color(red: 1.0, green: 0.72, blue: 0.30).opacity(0.75),
                            Color(red: 1.0, green: 0.35, blue: 0.12).opacity(0.45),
                            Color(red: 1.0, green: 0.60, blue: 0.20).opacity(0.70)
                        ],
                        startPoint: .top,
                        endPoint: .bottom
                    ),
                    lineWidth: 2
                )
                .blur(radius: 5)
                .padding(3)
                .ignoresSafeArea()
                .allowsHitTesting(false)
        } else if isCool {
            RoundedRectangle(cornerRadius: 34, style: .continuous)
                .stroke(
                    LinearGradient(
                        colors: [
                            Color(red: 0.35, green: 0.85, blue: 1.0).opacity(0.60),
                            Color(red: 0.15, green: 0.50, blue: 0.90).opacity(0.35)
                        ],
                        startPoint: .top,
                        endPoint: .bottom
                    ),
                    lineWidth: 2
                )
                .blur(radius: 5)
                .padding(3)
                .ignoresSafeArea()
                .allowsHitTesting(false)
        }
    }

    // MARK: - Actions

    private func primaryAction() {
        let impact = UIImpactFeedbackGenerator(style: .medium)
        impact.impactOccurred()
        if isCool { return }
        if isBurning {
            openGame()
            return
        }
        didStartActivate = true
        model.activateOneTap()
    }

    private func resetAction() {
        guard model.canRestore, !model.restoring else { return }
        let impact = UIImpactFeedbackGenerator(style: .light)
        impact.impactOccurred()
        didStartRestore = true
        model.restoreOneTap()
    }

    private func openGame() {
        let result = Hotd0gBridge.openApp(bundleID: SandboxService.targetBundleID)
        if result.koiBool("ok") { return }
        openFirstScheme(["ngame1137://", "line3rdp.com.garena.game.kgvn://", "fb628749490632038://"], index: 0)
    }

    private func openFirstScheme(_ list: [String], index: Int) {
        guard index < list.count, let url = URL(string: list[index]) else { return }
        UIApplication.shared.open(url, options: [:]) { ok in
            if !ok {
                DispatchQueue.main.async {
                    self.openFirstScheme(list, index: index + 1)
                }
            }
        }
    }
}

// MARK: - Restore Rings quanh nút ↺

private struct RestoreRings: View {
    let isPaused: Bool

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 60.0, paused: isPaused)) { ctx in
            let t = ctx.date.timeIntervalSinceReferenceDate
            Canvas { context, size in
                let center = CGPoint(x: size.width / 2, y: size.height / 2)
                for i in 0..<3 {
                    let phase = (t * 0.75 + Double(i) / 3.0).truncatingRemainder(dividingBy: 1.0)
                    let r = CGFloat(28.0 + phase * 24.0)
                    let alpha = (1.0 - phase) * 0.55
                    let rect = CGRect(x: center.x - r, y: center.y - r, width: r * 2, height: r * 2)
                    context.stroke(
                        Path(ellipseIn: rect),
                        with: .color(Color(red: 0.42, green: 0.90, blue: 1.0).opacity(alpha)),
                        lineWidth: CGFloat(1.8 - phase)
                    )
                }
            }
        }
        .frame(width: 100, height: 100)
        .allowsHitTesting(false)
    }
}

// MARK: - Fire & Ember Overlay (Hỏa Hoa)

private struct FireEmberOverlay: View {
    let isBurning: Bool
    let isActivating: Bool
    let isPaused: Bool

    private struct EmberSeed {
        let xNorm: Double
        let phase: Double
        let speed: Double
        let radius: Double
        let sway: Double
        let warmMix: Double
    }

    private struct FlameSeed {
        let xNorm: Double
        let width: Double
        let phase: Double
        let speed: Double
        let height: Double
        let warmMix: Double
    }

    private static let embers: [EmberSeed] = (0..<46).map { i in
        let f = Double(i)
        let x = (sin(f * 12.9898 + 1.23) * 43758.5453).truncatingRemainder(dividingBy: 1.0)
        let p = (sin(f * 78.233 + 4.56) * 19341.1234).truncatingRemainder(dividingBy: 1.0)
        let s = (sin(f * 39.425 + 2.71) * 28419.6543).truncatingRemainder(dividingBy: 1.0)
        return EmberSeed(
            xNorm: abs(x),
            phase: abs(p),
            speed: 0.050 + abs(s) * 0.100,
            radius: 1.1 + Double(i % 4) * 0.65,
            sway: 10.0 + Double(i % 5) * 4.5,
            warmMix: Double(i % 3) / 2.0
        )
    }

    private static let flames: [FlameSeed] = (0..<11).map { i in
        let f = Double(i)
        let x = (sin(f * 23.117 + 0.83) * 17923.531).truncatingRemainder(dividingBy: 1.0)
        let p = (sin(f * 57.731 + 3.19) * 21931.713).truncatingRemainder(dividingBy: 1.0)
        return FlameSeed(
            xNorm: 0.04 + abs(x) * 0.92,
            width: 42.0 + Double((i * 7) % 4) * 14.0,
            phase: abs(p),
            speed: 0.55 + Double(i % 5) * 0.08,
            height: 70.0 + Double((i * 3) % 5) * 20.0,
            warmMix: Double(i % 3) / 2.0
        )
    }

    private var frameInterval: TimeInterval {
        (isBurning || isActivating) ? (1.0 / 60.0) : (1.0 / 24.0)
    }

    var body: some View {
        TimelineView(.animation(minimumInterval: frameInterval, paused: isPaused)) { timeline in
            let now = timeline.date.timeIntervalSinceReferenceDate
            Canvas { ctx, size in
                let w = size.width
                let h = size.height

                // 1) Bottom ambient fire glow
                let glowPulse = 0.85 + 0.15 * sin(now * (isActivating ? 4.2 : 1.5))
                let glowAlpha = (isActivating ? 0.36 : (isBurning ? 0.24 : 0.10)) * glowPulse
                let glowRect = CGRect(x: -w * 0.20, y: h * 0.48, width: w * 1.40, height: h * 0.62)
                ctx.fill(
                    Path(ellipseIn: glowRect),
                    with: .radialGradient(
                        Gradient(colors: [
                            KoiPalette.fire.opacity(glowAlpha),
                            KoiPalette.crimson.opacity(glowAlpha * 0.55),
                            Color.clear
                        ]),
                        center: CGPoint(x: w * 0.44, y: h * 0.92),
                        startRadius: 8,
                        endRadius: w * 0.72
                    )
                )

                // 2) Flames licking up from bottom edge when burning/activating
                if isBurning || isActivating {
                    ctx.blendMode = .plusLighter
                    let strength = isActivating ? 0.95 : 0.72
                    for seed in Self.flames {
                        let wobble = 0.60 + 0.40 * sin(now * (1.6 + seed.speed) + seed.phase * 9.0)
                        let height = CGFloat(seed.height * (isActivating ? 1.25 : 1.0) * self.stretch(now: now, seed: seed))
                        let width = CGFloat(seed.width * (0.85 + 0.30 * sin(now * 2.1 + seed.phase * 5.0)))
                        let baseX = CGFloat(seed.xNorm) * w + CGFloat(sin(now * 1.7 + seed.phase * 7.0) * 7.0)
                        let alpha = strength * wobble
                        let flameRect = CGRect(
                            x: baseX - width * 0.5,
                            y: h - height,
                            width: width,
                            height: height * 1.30
                        )
                        let outerColor = seed.warmMix > 0.6
                            ? KoiPalette.gold
                            : (seed.warmMix > 0.25 ? KoiPalette.fire : KoiPalette.crimson)
                        ctx.fill(
                            Path(ellipseIn: flameRect),
                            with: .radialGradient(
                                Gradient(colors: [
                                    outerColor.opacity(alpha * 0.85),
                                    KoiPalette.fire.opacity(alpha * 0.50),
                                    KoiPalette.crimson.opacity(alpha * 0.18),
                                    Color.clear
                                ]),
                                center: CGPoint(x: baseX, y: h),
                                startRadius: 2,
                                endRadius: height * 0.95
                            )
                        )
                        // Bright inner tongue
                        let innerW = width * 0.42
                        let innerH = height * 0.62
                        let innerRect = CGRect(
                            x: baseX - innerW * 0.5,
                            y: h - innerH,
                            width: innerW,
                            height: innerH * 1.20
                        )
                        ctx.fill(
                            Path(ellipseIn: innerRect),
                            with: .radialGradient(
                                Gradient(colors: [
                                    Color(red: 1.0, green: 0.95, blue: 0.72).opacity(alpha * 0.55),
                                    KoiPalette.gold.opacity(alpha * 0.35),
                                    Color.clear
                                ]),
                                center: CGPoint(x: baseX, y: h),
                                startRadius: 1,
                                endRadius: innerH * 0.8
                            )
                        )
                    }
                    ctx.blendMode = .normal
                }

                // 3) Shockwave rings while activating
                if isActivating {
                    let origin = CGPoint(x: w * 0.43, y: h - 62)
                    for idx in 0..<3 {
                        let cycle = (now * 0.78 + Double(idx) / 3.0).truncatingRemainder(dividingBy: 1.0)
                        if cycle > 0.01 && cycle < 0.99 {
                            let radius = CGFloat(28.0 + cycle * Double(min(w, h)) * 0.58)
                            let alpha = (1.0 - cycle) * 0.46
                            let rect = CGRect(x: origin.x - radius, y: origin.y - radius, width: radius * 2, height: radius * 2)
                            let ringColor = idx == 0
                                ? KoiPalette.gold.opacity(alpha)
                                : KoiPalette.fire.opacity(alpha * 0.85)
                            ctx.stroke(Path(ellipseIn: rect), with: .color(ringColor), lineWidth: CGFloat(2.2 - cycle * 1.2))
                        }
                    }
                }

                // 4) Rising embers
                let activeCount = isActivating ? Self.embers.count : (isBurning ? 34 : 14)
                let speedMul = isActivating ? 2.20 : (isBurning ? 1.05 : 0.62)
                let brightMul = isActivating ? 1.0 : (isBurning ? 0.82 : 0.40)

                for i in 0..<activeCount {
                    let seed = Self.embers[i]
                    let progress = (seed.phase + now * seed.speed * speedMul).truncatingRemainder(dividingBy: 1.0)
                    let y = h * CGFloat(1.04 - progress * 0.80)
                    let x = w * CGFloat(seed.xNorm) + CGFloat(sin(now * 1.8 + seed.phase * 12.0) * seed.sway)
                    let fadeIn = min(progress / 0.12, 1.0)
                    let fadeOut = min((1.0 - progress) / 0.28, 1.0)
                    let alpha = fadeIn * fadeOut * brightMul * (0.55 + 0.45 * sin(now * 6.0 + Double(i)))

                    let r = CGFloat(seed.radius * (isActivating ? 1.25 : 1.0))
                    let sparkColor: Color = seed.warmMix > 0.6
                        ? KoiPalette.gold
                        : (seed.warmMix > 0.25 ? KoiPalette.fire : KoiPalette.textPrimary)

                    var tail = Path()
                    tail.move(to: CGPoint(x: x, y: y))
                    let tailDx = CGFloat(sin(seed.phase * 8.0) * 3.5)
                    let tailDy: CGFloat = isActivating ? 12.0 : 7.0
                    tail.addLine(to: CGPoint(x: x - tailDx, y: y + tailDy))
                    ctx.stroke(tail, with: .color(sparkColor.opacity(alpha * 0.48)), lineWidth: max(0.8, r * 0.55))

                    let dot = CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)
                    ctx.fill(Path(ellipseIn: dot), with: .color(sparkColor.opacity(alpha)))
                }
            }
        }
        .allowsHitTesting(false)
    }

    private func stretch(now: TimeInterval, seed: FlameSeed) -> Double {
        let fast = sin(now * 2.3 + seed.phase * 11.0)
        let slow = sin(now * seed.speed * 1.4 + seed.phase * 4.0)
        return 0.72 + 0.20 * slow + 0.10 * fast
    }
}

// MARK: - Restore Overlay (Băng Lam Quét Sóng)

private struct RestoreOverlay: View {
    let start: Date
    let isPaused: Bool

    private struct Mote {
        let xNorm: Double
        let phase: Double
        let speed: Double
        let radius: Double
        let sway: Double
    }

    private static let motes: [Mote] = (0..<28).map { i in
        let f = Double(i)
        let x = (sin(f * 17.321 + 2.73) * 25113.217).truncatingRemainder(dividingBy: 1.0)
        let p = (sin(f * 61.733 + 0.91) * 17331.917).truncatingRemainder(dividingBy: 1.0)
        let s = (sin(f * 31.419 + 5.37) * 31219.413).truncatingRemainder(dividingBy: 1.0)
        return Mote(
            xNorm: abs(x),
            phase: abs(p),
            speed: 0.055 + abs(s) * 0.085,
            radius: 1.0 + Double(i % 3) * 0.75,
            sway: 6.0 + Double(i % 4) * 3.0
        )
    }

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 60.0, paused: isPaused)) { timeline in
            let now = timeline.date.timeIntervalSinceReferenceDate
            let elapsed = timeline.date.timeIntervalSince(start)
            Canvas { ctx, size in
                let w = size.width
                let h = size.height
                let cyan = Color(red: 0.42, green: 0.90, blue: 1.0)
                let blue = Color(red: 0.20, green: 0.55, blue: 1.0)

                // 1) Cool ambient glow bottom-right
                ctx.fill(
                    Path(CGRect(x: 0, y: h * 0.42, width: w, height: h * 0.58)),
                    with: .radialGradient(
                        Gradient(colors: [cyan.opacity(0.20), blue.opacity(0.10), Color.clear]),
                        center: CGPoint(x: w * 0.78, y: h * 0.88),
                        startRadius: 10,
                        endRadius: w * 0.90
                    )
                )

                // 2) Horizontal scanline sweeping downward
                let scanY = CGFloat((elapsed * 0.34).truncatingRemainder(dividingBy: 1.0)) * h
                ctx.fill(
                    Path(CGRect(x: 0, y: scanY - 28, width: w, height: 56)),
                    with: .linearGradient(
                        Gradient(colors: [Color.clear, cyan.opacity(0.06), cyan.opacity(0.15), cyan.opacity(0.06), Color.clear]),
                        startPoint: CGPoint(x: 0, y: scanY - 28),
                        endPoint: CGPoint(x: 0, y: scanY + 28)
                    )
                )
                ctx.fill(
                    Path(CGRect(x: 0, y: scanY - 0.75, width: w, height: 1.5)),
                    with: .color(cyan.opacity(0.34))
                )

                // 3) Vertical light beam sweeping horizontally
                let beamX = CGFloat((elapsed * 0.44 + 0.12).truncatingRemainder(dividingBy: 1.0)) * (w + 160.0) - 80.0
                ctx.fill(
                    Path(CGRect(x: beamX - 72, y: 0, width: 144, height: h)),
                    with: .linearGradient(
                        Gradient(colors: [Color.clear, cyan.opacity(0.05), cyan.opacity(0.15), cyan.opacity(0.05), Color.clear]),
                        startPoint: CGPoint(x: beamX - 72, y: 0),
                        endPoint: CGPoint(x: beamX + 72, y: 0)
                    )
                )

                // 4) Expanding arcs bottom-right
                for i in 0..<3 {
                    let phase = (elapsed * 0.52 + Double(i) / 3.0).truncatingRemainder(dividingBy: 1.0)
                    let r = CGFloat(40.0 + phase * Double(w) * 0.55)
                    let rect = CGRect(x: w * 0.94 - r, y: h * 0.90 - r, width: r * 2, height: r * 2)
                    ctx.stroke(
                        Path(ellipseIn: rect),
                        with: .color(cyan.opacity((1.0 - phase) * 0.22)),
                        lineWidth: CGFloat(1.6 - phase)
                    )
                }

                // 5) Rising cyan motes
                for i in 0..<Self.motes.count {
                    let seed = Self.motes[i]
                    let progress = (seed.phase + now * seed.speed).truncatingRemainder(dividingBy: 1.0)
                    let y = h * CGFloat(1.02 - progress * 0.74)
                    let x = w * CGFloat(seed.xNorm) + CGFloat(sin(now * 1.4 + seed.phase * 10.0) * seed.sway)
                    let fadeIn = min(progress / 0.14, 1.0)
                    let fadeOut = min((1.0 - progress) / 0.30, 1.0)
                    let alpha = fadeIn * fadeOut * (0.40 + 0.35 * sin(now * 3.6 + Double(i)))
                    let r = CGFloat(seed.radius)
                    let dot = CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)
                    ctx.fill(Path(ellipseIn: dot), with: .color((i % 4 == 0 ? Color.white : cyan).opacity(max(alpha, 0))))
                }
            }
        }
        .allowsHitTesting(false)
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
                                .foregroundColor(line.contains("LỖI") ? KoiPalette.danger : KoiPalette.textPrimary)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .id(index)
                        }
                    }
                    .padding(14)
                }
                .background(KoiPalette.warmBg)
                .onChange(of: model.logLines.count) { count in
                    if count > 0 { proxy.scrollTo(count - 1, anchor: .bottom) }
                }
            }
            .navigationTitle("Nhật ký")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Đóng") { dismiss() }
                        .foregroundColor(KoiPalette.amber)
                }
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button {
                        UIPasteboard.general.string = model.logLines.joined(separator: "\n")
                    } label: {
                        Image(systemName: "doc.on.doc")
                    }
                    .foregroundColor(KoiPalette.amber)
                    .disabled(model.logLines.isEmpty)

                    Button {
                        model.clearLogs()
                    } label: {
                        Image(systemName: "trash")
                    }
                    .foregroundColor(KoiPalette.textSecondary)
                    .disabled(model.logLines.isEmpty)
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}
