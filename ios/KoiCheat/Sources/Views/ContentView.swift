import SwiftUI
import UIKit

// MARK: - Palette (Hỏa Hoa & Sharingan Crimson Glass)

private enum CrimsonPalette {
    static let bg = Color(red: 0.031, green: 0.012, blue: 0.016)            // #080304
    static let cardFill = Color(red: 0.082, green: 0.035, blue: 0.039)      // #15090A
    static let cardBorder = Color(red: 0.855, green: 0.431, blue: 0.196)    // #DA6E32
    static let pillBg = Color(red: 0.180, green: 0.075, blue: 0.063)        // #2E1310
    static let pillBusyBg = Color(red: 0.255, green: 0.133, blue: 0.071)    // #412212
    static let accentAmber = Color(red: 0.906, green: 0.616, blue: 0.349)   // #E79D59
    static let accentFire = Color(red: 0.937, green: 0.337, blue: 0.165)    // #EF562A
    static let accentCrimson = Color(red: 0.784, green: 0.133, blue: 0.133) // #C82222
    static let accentGold = Color(red: 0.988, green: 0.776, blue: 0.247)    // #FCC63F
    static let textPrimary = Color(red: 0.976, green: 0.949, blue: 0.937)   // #F9F2EF
    static let textSecondary = Color(red: 0.678, green: 0.592, blue: 0.584) // #AD9795
    static let textMuted = Color(red: 0.482, green: 0.420, blue: 0.420)     // #7B6B6B
    static let activeGreen = Color(red: 0.290, green: 0.871, blue: 0.502)   // #4ADE80
    static let runningOrange = Color(red: 0.961, green: 0.620, blue: 0.259) // #F59E42
    static let dangerRed = Color(red: 0.973, green: 0.443, blue: 0.443)     // #F87171
    static let divider = Color.white.opacity(0.08)
}

// MARK: - Main Single-Screen View (Hỏa Hoa & Sharingan Theme)

struct ContentView: View {
    @EnvironmentObject private var model: AppModel
    @State private var showLogs = false
    @State private var burstOriginTime: TimeInterval = 0

    var body: some View {
        NavigationView {
            ZStack {
                CrimsonPalette.bg.ignoresSafeArea()

                // Ambient firelight glow + rising ember particles + shockwave rings
                FireEmberOverlay(
                    isBusy: model.busy,
                    isActivated: model.hasAppliedTx,
                    burstOriginTime: burstOriginTime
                )
                .ignoresSafeArea()

                ScrollView(showsIndicators: false) {
                    VStack(spacing: 18) {
                        heroBanner

                        VStack(spacing: 16) {
                            targetCard
                            activityStatusCard
                            if let error = model.lastError {
                                errorCard(error)
                            }
                        }
                        .padding(.horizontal, 18)
                        .padding(.top, -16)
                        .padding(.bottom, 24)
                    }
                }
                .ignoresSafeArea(edges: .top)
            }
            .navigationBarHidden(true)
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

    // MARK: - Hero Banner (Hỏa Hoa + Sharingan Avatar)

    private var heroBanner: some View {
        GeometryReader { geo in
            let w = geo.size.width
            ZStack(alignment: .bottomLeading) {
                Image("FlowerHero")
                    .resizable()
                    .aspectRatio(contentMode: .fill)
                    .frame(width: w, height: 296)
                    .clipped()
                    .overlay(
                        LinearGradient(
                            colors: [
                                Color.black.opacity(0.28),
                                Color.clear,
                                CrimsonPalette.bg.opacity(0.55),
                                CrimsonPalette.bg
                            ],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                    )
                    .overlay(
                        // Subtle extra fiery glow during activation
                        CrimsonPalette.accentFire
                            .opacity(model.busy ? 0.14 : (model.hasAppliedTx ? 0.06 : 0.0))
                            .animation(.easeInOut(duration: 0.45), value: model.busy)
                    )

                // Top-right search/log button (positioned safely below status bar)
                VStack {
                    HStack {
                        Spacer()
                        Button {
                            showLogs = true
                        } label: {
                            Image(systemName: "magnifyingglass")
                                .font(.system(size: 16, weight: .semibold))
                                .foregroundColor(CrimsonPalette.textPrimary)
                                .frame(width: 40, height: 40)
                                .background(Color.black.opacity(0.45), in: Circle())
                                .overlay(
                                    Circle()
                                        .stroke(CrimsonPalette.cardBorder.opacity(0.55), lineWidth: 1)
                                )
                        }
                        .accessibilityLabel("Nhật ký")
                    }
                    .padding(.horizontal, 18)
                    .padding(.top, max(geo.safeAreaInsets.top + 8, 52))
                    Spacer()
                }

                // Bottom-left app identity (Sharingan avatar + KoiCheat title)
                HStack(spacing: 12) {
                    Image("SharinganAvatar")
                        .resizable()
                        .aspectRatio(contentMode: .fill)
                        .frame(width: 48, height: 48)
                        .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                        .overlay(
                            RoundedRectangle(cornerRadius: 12, style: .continuous)
                                .stroke(CrimsonPalette.cardBorder.opacity(0.65), lineWidth: 1)
                        )
                        .shadow(color: CrimsonPalette.accentCrimson.opacity(0.55), radius: 10, x: 0, y: 2)

                    VStack(alignment: .leading, spacing: 2) {
                        Text("KoiCheat")
                            .font(.system(size: 24, weight: .bold))
                            .foregroundColor(.white)
                            .shadow(color: .black.opacity(0.65), radius: 4, x: 0, y: 1)

                        Text("Liên Quân Mobile")
                            .font(.system(size: 13, weight: .medium))
                            .foregroundColor(CrimsonPalette.textPrimary.opacity(0.85))
                            .shadow(color: .black.opacity(0.65), radius: 3, x: 0, y: 1)
                    }
                    Spacer()
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 28)
            }
        }
        .frame(height: 296)
    }

    // MARK: - Target Card (Ẩn toàn bộ thông tin gói .koi)

    private var targetCard: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack(alignment: .center) {
                Text("Mục tiêu")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundColor(CrimsonPalette.accentAmber)
                Spacer()
                stateBadge
            }

            VStack(alignment: .leading, spacing: 6) {
                Text(SandboxService.targetBundleID)
                    .font(.system(size: 16, weight: .bold))
                    .foregroundColor(CrimsonPalette.textPrimary)
                    .textSelection(.enabled)

                Text(model.detail)
                    .font(.system(size: 13, weight: .regular))
                    .foregroundColor(CrimsonPalette.textSecondary)
                    .fixedSize(horizontal: false, vertical: true)
            }

            // Sleek crimson-to-gold progress bar
            GeometryReader { geo in
                let fullW = max(1, geo.size.width)
                let fillW = fullW * min(max(model.activationProgress, 0), 1)
                ZStack(alignment: .leading) {
                    Capsule()
                        .fill(Color.white.opacity(0.10))
                        .frame(height: 4.5)

                    if fillW > 0 {
                        Capsule()
                            .fill(
                                LinearGradient(
                                    colors: [
                                        CrimsonPalette.accentCrimson,
                                        CrimsonPalette.accentFire,
                                        CrimsonPalette.accentGold
                                    ],
                                    startPoint: .leading,
                                    endPoint: .trailing
                                )
                            )
                            .frame(width: fillW, height: 4.5)
                            .shadow(color: CrimsonPalette.accentFire.opacity(0.6), radius: 5, x: 0, y: 0)
                            .animation(.easeInOut(duration: 0.45), value: model.activationProgress)
                    }
                }
            }
            .frame(height: 6)
            .padding(.top, 2)
        }
        .padding(18)
        .background(
            CrimsonPalette.cardFill.opacity(0.86),
            in: RoundedRectangle(cornerRadius: 18, style: .continuous)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(CrimsonPalette.cardBorder.opacity(0.45), lineWidth: 1)
        )
    }

    private var stateBadge: some View {
        let isDone = model.hasAppliedTx && !model.busy
        let isUpdate = model.hasStalePackage && !model.busy
        let isRepair = model.hasRepairNeeded && !model.busy
        let isErr = model.lastError != nil && !model.busy && !isUpdate && !isRepair
        let label: String = {
            if model.busy { return "Đang xử lý" }
            if isDone { return "Đã kích hoạt" }
            if isUpdate { return "Có bản cập nhật" }
            if isRepair { return "Cần kích hoạt lại" }
            if isErr { return "Chưa hoàn tất" }
            return "Chờ kích hoạt"
        }()
        let dotColor: Color = {
            if model.busy { return CrimsonPalette.accentAmber }
            if isDone { return CrimsonPalette.activeGreen }
            if isUpdate || isRepair { return CrimsonPalette.runningOrange }
            if isErr { return CrimsonPalette.dangerRed }
            return CrimsonPalette.textSecondary
        }()
        let bgColor: Color = model.busy ? CrimsonPalette.pillBusyBg : CrimsonPalette.pillBg

        return HStack(spacing: 6) {
            if model.busy {
                Image(systemName: "sun.max.fill")
                    .font(.system(size: 10, weight: .bold))
                    .foregroundColor(CrimsonPalette.textPrimary)
            } else {
                Circle()
                    .fill(dotColor)
                    .frame(width: 7, height: 7)
                    .shadow(color: dotColor.opacity(0.7), radius: 3)
            }
            Text(label)
                .font(.system(size: 12, weight: .semibold))
                .foregroundColor(CrimsonPalette.textPrimary)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(bgColor.opacity(0.92), in: Capsule())
        .overlay(
            Capsule()
                .stroke(
                    (model.busy ? CrimsonPalette.accentAmber : CrimsonPalette.cardBorder).opacity(0.50),
                    lineWidth: 1
                )
        )
    }

    // MARK: - Activity Status Card (Trạng thái hoạt động)

    private var activityStatusCard: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("Trạng thái hoạt động")
                .font(.system(size: 13, weight: .semibold))
                .foregroundColor(CrimsonPalette.accentAmber)

            VStack(spacing: 0) {
                if model.busy {
                    statusRow(
                        dotColor: model.activationStep > 1 ? CrimsonPalette.activeGreen : CrimsonPalette.runningOrange,
                        title: "Tìm vùng dữ liệu trò chơi",
                        value: model.activationStep > 1 ? "Hoàn tất" : "Đang chạy...",
                        valueColor: model.activationStep > 1 ? CrimsonPalette.activeGreen : CrimsonPalette.runningOrange
                    )
                    rowDivider
                    statusRow(
                        dotColor: model.activationStep > 2
                            ? CrimsonPalette.activeGreen
                            : (model.activationStep == 2 ? CrimsonPalette.runningOrange : CrimsonPalette.textMuted),
                        title: "Áp dụng hiệu ứng và giao diện",
                        value: model.activationStep > 2
                            ? "Hoàn tất"
                            : (model.activationStep == 2 ? "Đang chạy..." : "Chờ"),
                        valueColor: model.activationStep > 2
                            ? CrimsonPalette.activeGreen
                            : (model.activationStep == 2 ? CrimsonPalette.runningOrange : CrimsonPalette.textMuted)
                    )
                    rowDivider
                    statusRow(
                        dotColor: model.activationStep >= 3 ? CrimsonPalette.runningOrange : CrimsonPalette.textMuted,
                        title: "Hoàn tất kích hoạt",
                        value: model.activationStep >= 3 ? "Đang chạy..." : "Chờ",
                        valueColor: model.activationStep >= 3 ? CrimsonPalette.runningOrange : CrimsonPalette.textMuted
                    )
                } else if model.hasAppliedTx {
                    statusRow(
                        dotColor: CrimsonPalette.activeGreen,
                        title: "Kết nối trò chơi",
                        value: "Hoàn tất",
                        valueColor: CrimsonPalette.activeGreen
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.activeGreen,
                        title: "Đồng bộ giao diện & cấu hình",
                        value: "Hoàn tất",
                        valueColor: CrimsonPalette.activeGreen
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.runningOrange,
                        title: "Hiệu ứng hoạt động",
                        value: "Đang bật",
                        valueColor: CrimsonPalette.runningOrange
                    )
                } else if model.hasPendingUpdate {
                    statusRow(
                        dotColor: CrimsonPalette.activeGreen,
                        title: "Kết nối trò chơi",
                        value: "Hoàn tất",
                        valueColor: CrimsonPalette.activeGreen
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.runningOrange,
                        title: model.hasStalePackage ? "Đồng bộ phiên bản mới" : "Đồng bộ lại dữ liệu",
                        value: "Sẵn sàng",
                        valueColor: CrimsonPalette.runningOrange
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.textMuted,
                        title: "Hiệu ứng hoạt động",
                        value: model.hasStalePackage ? "Chờ cập nhật" : "Chờ kích hoạt lại",
                        valueColor: CrimsonPalette.textMuted
                    )
                } else {
                    statusRow(
                        dotColor: CrimsonPalette.textMuted,
                        title: "Kết nối trò chơi",
                        value: "Chờ",
                        valueColor: CrimsonPalette.textMuted
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.textMuted,
                        title: "Đồng bộ giao diện & cấu hình",
                        value: "Chờ",
                        valueColor: CrimsonPalette.textMuted
                    )
                    rowDivider
                    statusRow(
                        dotColor: CrimsonPalette.textMuted,
                        title: "Hiệu ứng hoạt động",
                        value: "Chưa bật",
                        valueColor: CrimsonPalette.textMuted
                    )
                }
            }
        }
        .padding(18)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(
            CrimsonPalette.cardFill.opacity(0.84),
            in: RoundedRectangle(cornerRadius: 18, style: .continuous)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(CrimsonPalette.cardBorder.opacity(0.42), lineWidth: 1)
        )
    }

    private var rowDivider: some View {
        Rectangle()
            .fill(CrimsonPalette.divider)
            .frame(height: 1)
            .padding(.vertical, 14)
    }

    private func statusRow(dotColor: Color, title: String, value: String, valueColor: Color) -> some View {
        HStack(spacing: 12) {
            Circle()
                .fill(dotColor)
                .frame(width: 8, height: 8)
                .shadow(color: dotColor.opacity(0.65), radius: 4)

            Text(title)
                .font(.system(size: 14, weight: .semibold))
                .foregroundColor(CrimsonPalette.textPrimary)
                .lineLimit(1)
                .minimumScaleFactor(0.85)

            Spacer(minLength: 8)

            Text(value)
                .font(.system(size: 13, weight: .medium))
                .foregroundColor(valueColor)
        }
    }

    // MARK: - Error Card

    private func errorCard(_ message: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "exclamationmark.octagon.fill")
                .foregroundColor(CrimsonPalette.dangerRed)
                .padding(.top, 2)
            Text(message)
                .font(.footnote)
                .foregroundColor(CrimsonPalette.dangerRed)
                .textSelection(.enabled)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(CrimsonPalette.dangerRed.opacity(0.11), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(CrimsonPalette.dangerRed.opacity(0.40), lineWidth: 1)
        )
    }

    // MARK: - Bottom Action Dock

    private var bottomDock: some View {
        HStack(spacing: 12) {
            Button {
                let impact = UIImpactFeedbackGenerator(style: .medium)
                impact.impactOccurred()
                burstOriginTime = Date().timeIntervalSinceReferenceDate
                model.activateOneTap()
            } label: {
                HStack(spacing: 9) {
                    if model.busy {
                        ProgressView()
                            .tint(.white)
                    } else if model.hasAppliedTx {
                        Image(systemName: "checkmark.circle.fill")
                            .font(.system(size: 18, weight: .bold))
                    } else if model.hasStalePackage {
                        Image(systemName: "arrow.down.circle.fill")
                            .font(.system(size: 18, weight: .bold))
                    } else if model.hasRepairNeeded {
                        Image(systemName: "arrow.clockwise.circle.fill")
                            .font(.system(size: 18, weight: .bold))
                    } else {
                        Image(systemName: "flame.fill")
                            .font(.system(size: 17, weight: .bold))
                    }

                    Text(primaryButtonTitle)
                        .font(.system(size: 16, weight: .bold))
                }
                .foregroundColor(.white)
                .frame(maxWidth: .infinity)
                .frame(height: 54)
                .background(
                    primaryButtonGradient,
                    in: RoundedRectangle(cornerRadius: 16, style: .continuous)
                )
                .overlay(
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .stroke(
                            Color.white.opacity(model.busy ? 0.42 : (model.canActivate || model.hasAppliedTx ? 0.25 : 0.08)),
                            lineWidth: 1
                        )
                )
                .shadow(
                    color: (model.busy ? CrimsonPalette.accentGold : CrimsonPalette.accentFire)
                        .opacity(model.busy ? 0.55 : (model.hasAppliedTx ? 0.30 : 0.40)),
                    radius: model.busy ? 18 : 12,
                    x: 0,
                    y: 4
                )
            }
            .buttonStyle(.plain)
            .disabled(!model.canActivate)

            Button {
                let impact = UIImpactFeedbackGenerator(style: .light)
                impact.impactOccurred()
                model.restoreOneTap()
            } label: {
                Image(systemName: "arrow.clockwise")
                    .font(.system(size: 20, weight: .semibold))
                    .foregroundColor(
                        model.canRestore
                            ? CrimsonPalette.accentAmber
                            : CrimsonPalette.accentAmber.opacity(0.35)
                    )
                    .frame(width: 54, height: 54)
                    .background(
                        CrimsonPalette.cardFill.opacity(0.92),
                        in: RoundedRectangle(cornerRadius: 16, style: .continuous)
                    )
                    .overlay(
                        RoundedRectangle(cornerRadius: 16, style: .continuous)
                            .stroke(
                                CrimsonPalette.cardBorder.opacity(model.canRestore ? 0.65 : 0.28),
                                lineWidth: 1
                            )
                    )
            }
            .buttonStyle(.plain)
            .disabled(!model.canRestore)
            .accessibilityLabel("Khôi phục bản gốc")
        }
        .padding(.horizontal, 18)
        .padding(.top, 12)
        .padding(.bottom, 16)
        .background(
            LinearGradient(
                colors: [
                    CrimsonPalette.bg.opacity(0.0),
                    CrimsonPalette.bg.opacity(0.88),
                    CrimsonPalette.bg.opacity(0.98)
                ],
                startPoint: .top,
                endPoint: .bottom
            )
            .ignoresSafeArea(edges: .bottom)
        )
    }

    private var primaryButtonGradient: LinearGradient {
        if model.busy {
            return LinearGradient(
                colors: [
                    Color(red: 0.949, green: 0.314, blue: 0.259), // blazing coral
                    Color(red: 0.976, green: 0.518, blue: 0.173), // bright fire orange
                    Color(red: 0.984, green: 0.753, blue: 0.176)  // golden flare
                ],
                startPoint: .leading,
                endPoint: .trailing
            )
        }
        if model.hasAppliedTx {
            return LinearGradient(
                colors: [
                    Color(red: 0.761, green: 0.145, blue: 0.125),
                    Color(red: 0.878, green: 0.318, blue: 0.086),
                    Color(red: 0.918, green: 0.388, blue: 0.078)
                ],
                startPoint: .leading,
                endPoint: .trailing
            )
        }
        if model.canActivate {
            return LinearGradient(
                colors: [
                    Color(red: 0.824, green: 0.165, blue: 0.145),
                    Color(red: 0.922, green: 0.369, blue: 0.118),
                    Color(red: 0.961, green: 0.588, blue: 0.165)
                ],
                startPoint: .leading,
                endPoint: .trailing
            )
        }
        return LinearGradient(
            colors: [
                Color(red: 0.25, green: 0.14, blue: 0.14),
                Color(red: 0.22, green: 0.12, blue: 0.12)
            ],
            startPoint: .leading,
            endPoint: .trailing
        )
    }

    private var primaryButtonTitle: String {
        if model.busy { return "Đang xử lý..." }
        if model.hasAppliedTx { return "Đã kích hoạt" }
        if model.hasStalePackage { return "Cập nhật" }
        if model.hasRepairNeeded { return "Kích hoạt lại" }
        return "Kích hoạt"
    }
}

// MARK: - Fire Ember Particles & Shockwave Rings ("Sóng lửa & Tàn lửa")

private struct FireEmberOverlay: View {
    let isBusy: Bool
    let isActivated: Bool
    let burstOriginTime: TimeInterval

    private struct EmberSeed {
        let xNorm: Double
        let phase: Double
        let speed: Double
        let radius: Double
        let sway: Double
        let warmMix: Double
    }

    private static let seeds: [EmberSeed] = (0..<42).map { i in
        let f = Double(i)
        let x = (sin(f * 12.9898 + 1.23) * 43758.5453).truncatingRemainder(dividingBy: 1.0)
        let p = (sin(f * 78.233 + 4.56) * 19341.1234).truncatingRemainder(dividingBy: 1.0)
        let s = (sin(f * 39.425 + 2.71) * 28419.6543).truncatingRemainder(dividingBy: 1.0)
        return EmberSeed(
            xNorm: abs(x),
            phase: abs(p),
            speed: 0.055 + abs(s) * 0.105,
            radius: 1.2 + Double(i % 4) * 0.65,
            sway: 10.0 + Double(i % 5) * 4.5,
            warmMix: Double(i % 3) / 2.0
        )
    }

    var body: some View {
        TimelineView(.animation) { timeline in
            let now = timeline.date.timeIntervalSinceReferenceDate
            Canvas { ctx, size in
                let w = size.width
                let h = size.height

                // 1) Soft bottom ambient firelight glow
                let glowPulse = 0.85 + 0.15 * sin(now * (isBusy ? 4.2 : 1.5))
                let glowAlpha = (isBusy ? 0.38 : (isActivated ? 0.22 : 0.11)) * glowPulse
                let glowCenter = CGPoint(x: w * 0.44, y: h * 0.92)
                let glowRect = CGRect(x: -w * 0.2, y: h * 0.48, width: w * 1.4, height: h * 0.62)
                ctx.fill(
                    Path(ellipseIn: glowRect),
                    with: .radialGradient(
                        Gradient(colors: [
                            CrimsonPalette.accentFire.opacity(glowAlpha),
                            CrimsonPalette.accentCrimson.opacity(glowAlpha * 0.55),
                            Color.clear
                        ]),
                        center: glowCenter,
                        startRadius: 8,
                        endRadius: w * 0.72
                    )
                )

                // 2) Expanding fire shockwave rings when activating ("Sóng lửa")
                let sinceBurst = now - burstOriginTime
                if isBusy || (burstOriginTime > 0 && sinceBurst >= 0 && sinceBurst < 2.2) {
                    let ringOrigin = CGPoint(x: w * 0.43, y: h - 62)
                    for ringIdx in 0..<3 {
                        let cycle = isBusy
                            ? (now * 0.78 + Double(ringIdx) * 0.333).truncatingRemainder(dividingBy: 1.0)
                            : min(max((sinceBurst - Double(ringIdx) * 0.22) / 1.4, 0.0), 1.0)
                        if cycle > 0.01 && cycle < 0.99 {
                            let radius = CGFloat(28.0 + cycle * Double(min(w, h)) * 0.58)
                            let alpha = (1.0 - cycle) * (isBusy ? 0.52 : 0.38)
                            let ringRect = CGRect(
                                x: ringOrigin.x - radius,
                                y: ringOrigin.y - radius,
                                width: radius * 2,
                                height: radius * 2
                            )
                            let ringColor = ringIdx == 0
                                ? CrimsonPalette.accentGold.opacity(alpha)
                                : CrimsonPalette.accentFire.opacity(alpha * 0.85)
                            ctx.stroke(
                                Path(ellipseIn: ringRect),
                                with: .color(ringColor),
                                lineWidth: CGFloat(2.2 - cycle * 1.2)
                            )
                        }
                    }
                }

                // 3) Rising fiery embers with glowing tails ("Tàn lửa")
                let activeCount = isBusy ? Self.seeds.count : (isActivated ? 28 : 16)
                let speedMul = isBusy ? 2.35 : (isActivated ? 1.05 : 0.70)
                let brightMul = isBusy ? 1.0 : (isActivated ? 0.78 : 0.45)

                for i in 0..<activeCount {
                    let seed = Self.seeds[i]
                    let progress = (seed.phase + now * seed.speed * speedMul).truncatingRemainder(dividingBy: 1.0)
                    let y = h * CGFloat(1.04 - progress * 0.78)
                    let x = w * CGFloat(seed.xNorm) + CGFloat(sin(now * 1.8 + seed.phase * 12.0) * seed.sway)
                    let fadeIn = min(progress / 0.12, 1.0)
                    let fadeOut = min((1.0 - progress) / 0.28, 1.0)
                    let alpha = fadeIn * fadeOut * brightMul * (0.55 + 0.45 * sin(now * 6.0 + Double(i)))

                    let r = CGFloat(seed.radius * (isBusy ? 1.25 : 1.0))
                    let sparkColor: Color = seed.warmMix > 0.6
                        ? CrimsonPalette.accentGold
                        : (seed.warmMix > 0.25 ? CrimsonPalette.accentFire : CrimsonPalette.textPrimary)

                    // Tiny glowing streak tail
                    var tail = Path()
                    tail.move(to: CGPoint(x: x, y: y))
                    let tailDx = CGFloat(sin(seed.phase * 8.0) * 3.5)
                    let tailDy: CGFloat = isBusy ? 12.0 : 7.0
                    tail.addLine(to: CGPoint(x: x - tailDx, y: y + tailDy))
                    ctx.stroke(tail, with: .color(sparkColor.opacity(alpha * 0.48)), lineWidth: max(0.8, r * 0.55))

                    // Core glowing ember head
                    let dot = CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)
                    ctx.fill(Path(ellipseIn: dot), with: .color(sparkColor.opacity(alpha)))
                }
            }
        }
        .allowsHitTesting(false)
    }
}

// MARK: - Log Sheet (Crimson Theme)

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
                                .foregroundColor(line.contains("LỖI") ? CrimsonPalette.dangerRed : CrimsonPalette.textPrimary)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .id(index)
                        }
                    }
                    .padding(14)
                }
                .background(CrimsonPalette.bg)
                .onChange(of: model.logLines.count) { count in
                    if count > 0 { proxy.scrollTo(count - 1, anchor: .bottom) }
                }
            }
            .navigationTitle("Nhật ký")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Đóng") { dismiss() }
                        .foregroundColor(CrimsonPalette.accentAmber)
                }
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button {
                        UIPasteboard.general.string = model.logLines.joined(separator: "\n")
                    } label: {
                        Image(systemName: "doc.on.doc")
                    }
                    .foregroundColor(CrimsonPalette.accentAmber)
                    .disabled(model.logLines.isEmpty)

                    Button {
                        model.clearLogs()
                    } label: {
                        Image(systemName: "trash")
                    }
                    .foregroundColor(CrimsonPalette.textSecondary)
                    .disabled(model.logLines.isEmpty)
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}
