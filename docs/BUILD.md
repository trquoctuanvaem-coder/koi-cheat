# Build IPA

## GitHub Actions (khuyến nghị khi làm trên Windows)

Workflow: `.github/workflows/build-ipa.yml` (chạy khi push hoặc `workflow_dispatch`).

Các bước workflow:
1. Checkout trên `macos-15` runner (có Xcode + iPhoneOS SDK).
2. `brew install xcodegen` → `xcodegen generate` trong `ios/`.
3. `xcodebuild -project KoiCheat.xcodeproj -scheme KoiCheat -configuration Release -sdk iphoneos CODE_SIGNING_ALLOWED=NO build`.
4. `python3 tools/build_ipa.py --app ios/build/Build/Products/Release-iphoneos/KoiCheat.app --out dist/KoiCheat-unsigned.ipa`.
5. `python3 tools/make_probe.py --out dist/probe.koi` + test Python.
6. Upload artifact `KoiCheat-ipa` (IPA + sha256 + probe.koi).

## Build local trên macOS

Yêu cầu: Xcode (iPhoneOS SDK), XcodeGen, Python 3.

```bash
brew install xcodegen
cd ios
xcodegen generate
xcodebuild -project KoiCheat.xcodeproj -scheme KoiCheat \
  -configuration Release -sdk iphoneos \
  -derivedDataPath build CODE_SIGNING_ALLOWED=NO build
cd ..
python3 tools/build_ipa.py \
  --app ios/build/Build/Products/Release-iphoneos/KoiCheat.app \
  --out dist/KoiCheat-unsigned.ipa
python3 tools/make_probe.py --out dist/probe.koi
```

## Ký và cài IPA

IPA sinh ra là **unsigned**. Ký bằng cert cá nhân/enterprise bằng công cụ quen dùng (Esign, LCSign, Sideloadly, Apple Configurator...):

- Yêu cầu thiết bị: iOS 15.0 → 27.3 RC (theo phạm vi hotd0g).
- Bundle ID: `com.koicheat.loader`.
- Không cần entitlement đặc biệt.
- Sau khi cài: mở KoiCheat → tab **Tổng quan** → bấm **Thoát sandbox (hotd0g)** → chờ log → bấm **Dò container** → chọn container Liên Quân.

## Kiểm tra IPA

```bash
python3 tools/build_ipa.py --check dist/KoiCheat-unsigned.ipa
```

Kiểm tra: có `Payload/*.app/` + file thực thi Mach-O arm64 (`cf fa ed fe`), Info.plist, quyền executable.

## Lưu ý

- Không sửa bundle cài đặt của Liên Quân; payload chỉ ghi trong data container.
- hotd0g là 0-day: hành vi có thể khác nhau giữa các bản iOS; log ở tab Nhật ký giúp chẩn đoán (control `getVoiceShortcuts` phải trả lời trước).
