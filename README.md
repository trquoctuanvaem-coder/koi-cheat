# KoiCheat

Dự án **mới hoàn toàn** (from scratch): loader iOS dạng IPA cho Liên Quân Mobile (`com.garena.game.kgvn`), chạy trên iPhone không jailbreak, dùng sandbox escape **hotd0g** để ghi payload vào data container của game.

## Mục tiêu

- KoiCheat.app (SwiftUI, IPA unsigned) → kết nối hotd0g → mở khoá `/private/var/mobile/Containers/Data/Application`.
- Tìm container Liên Quân qua `.com.apple.mobile_container_manager.metadata.plist`.
- Quản lý gói payload `.koi` (định dạng riêng: `KOIPKG1` + manifest JSON + blob).
- Inject payload vào container game kèm backup/journal, restore được nguyên trạng.
- Phase 2: payload Lua chạy trong game (menu chức năng + ESP) — dựa trên kết quả phân tích từ MuMu Android root.

## Trạng thái (Phase 1)

| Hạng mục | Trạng thái |
| --- | --- |
| Phân tích hotd0g (`Hotd0gShim.h/.m` GPL-3.0) | Xong |
| Phân tích target IPA Liên Quân 1.64.1 | Xong (xem `docs/TARGET_LIENQUAN.md`) |
| App loader SwiftUI (Dashboard / Mục tiêu / Gói / Nhật ký) | Xong source, chờ build macOS |
| Cầu nối hotd0g (Swift ↔ ObjC shim) | Xong |
| Định dạng gói `.koi` + tool Python + test | Xong, đã test local |
| Injection engine (backup → apply → journal → restore/rollback) | Xong source |
| Workflow GitHub Actions build IPA unsigned | Xong |
| Payload Lua trong game (menu/ESP) | Phase 2 |

## Kiến trúc 3 tầng

1. **KoiCheat.app** — loader IPA. Thoát sandbox bằng hotd0g, quét container, áp gói `.koi`, ghi nhật ký giao dịch, hoàn tác.
2. **Gói `.koi`** — đơn vị payload: manifest JSON (id, tên, danh sách file đích tương đối trong container + sha256) + các blob nội dung.
3. **Payload runtime** — dữ liệu Lua/script sẽ được game nạp từ `Documents/Resources/<version>/Thanos/...` (đang nghiên cứu; chưa có trong Phase 1).

## Cây thư mục

```text
koi cheat/
├── README.md
├── docs/
│   ├── ARCHITECTURE.md      # thiết kế chi tiết 3 tầng + giao thức giao dịch
│   ├── HOTD0G.md            # chuỗi escape + cách tích hợp shim
│   ├── TARGET_LIENQUAN.md   # kết quả phân tích IPA Liên Quân
│   ├── RESEARCH_MUMU.md     # quy trình nghiên cứu với MuMu Android root
│   └── BUILD.md             # build IPA (macOS / GitHub Actions) + ký cài
├── ios/
│   ├── project.yml          # XcodeGen project (không check-in .xcodeproj)
│   └── KoiCheat/
│       ├── Sources/         # SwiftUI + bridge + engine
│       ├── ThirdParty/hotd0g/  # Hotd0gShim.h/.m + LICENSE (GPL-3.0)
│       └── Resources/Info.plist
├── tools/
│   ├── koipkg.py            # đọc/ghi/kiểm tra gói .koi
│   ├── make_probe.py        # tạo payload thử nghiệm dist/probe.koi
│   ├── analyze_target.py    # soi IPA Liên Quân (fact, grep chuỗi)
│   └── build_ipa.py         # đóng gói .app -> .ipa unsigned + sha256
├── payload/                 # nơi phát triển payload runtime (Phase 2)
├── tests/test_koipkg.py     # unittest cho định dạng .koi
├── dist/                    # artifact sinh ra (bỏ qua git)
└── .github/workflows/build-ipa.yml
```

## Công cụ

- **VSCode**: mở thư mục `koi cheat`; tasks sẵn trong `.vscode/tasks.json` (tạo probe, test, soi IPA).
- **Python 3** (Windows/macOS): chạy `python tools/make_probe.py`, `python -m unittest discover -s tests -v`.
- **XcodeGen + xcodebuild** trên macOS runner (GitHub Actions): `docs/BUILD.md`.
- **MuMu Android root**: dùng để vọc bản Android của Liên Quân (dump file, Lua, offset) phục vụ payload Phase 2 — `docs/RESEARCH_MUMU.md`.

## Bắt đầu nhanh

```powershell
# 1. Tạo gói payload thử nghiệm
python tools/make_probe.py --out dist/probe.koi

# 2. Kiểm tra gói
python tools/koipkg.py info dist/probe.koi

# 3. Chạy test
python -m unittest discover -s tests -v
```

Build IPA: push lên GitHub hoặc `workflow_dispatch` workflow **build-ipa** → tải artifact `KoiCheat-unsigned.ipa`. Cài đặt cần ký lại (Esign/LCSign/Sideloadly...) — xem `docs/BUILD.md`.

## Nguyên tắc giao dịch (an toàn dữ liệu)

- Không ghi gì trước khi backup file đích (nếu đã tồn tại) vào `Documents/koicheat/tx/<txid>/backup/`.
- Journal `tx.json` ghi state `applying → applied → restored | rolledBack`.
- Lỗi giữa chừng → tự rollback.
- Luôn đóng hẳn Liên Quân trước khi Inject/Restore; mở lại game sau khi xong.
- Không đụng bundle cài đặt của game (chữ ký AMFI) — chỉ ghi data container.
