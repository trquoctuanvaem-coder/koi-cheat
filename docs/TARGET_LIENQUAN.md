# Phân tích target — Liên Quân Mobile (iOS)

## File IPA đã phân tích

- Đường dẫn: `C:\Users\TUF FX607\Downloads\com.garena.game.kgvn_v1.64.1.14_und3fined.ipa`
- Kích thước: 220.252.635 byte
- SHA-256: `4b38e56fcbb16cce30b5c6cf5bb6d09a69a5e8ba82692f53e8967b6f425ecb97`
- 606 entry trong zip.

## Info.plist

| Key | Giá trị |
| --- | --- |
| CFBundleIdentifier | `com.garena.game.kgvn` |
| CFBundleShortVersionString | `1.64.11810130` |
| CFBundleVersion | `1.64.1.1810130` |
| MinimumOSVersion | `13.0` |
| CFBundleExecutable | `kgvn` |

## Cấu trúc bundle (điểm đáng chú ý)

- Engine: **Unity IL2CPP**
  - `Frameworks/UnityFramework.framework/UnityFramework` — 240.904.064 B
  - `Data/Managed/Metadata/global-metadata.dat` — 41.280.608 B
  - `Data/resources.assets`, `Data/globalgamemanagers`, các `Data/sharedassets*.assets`.
- `Data/Raw/game_resources.png` — 94.206.200 B, **magic `37 7A BC AF 27 1C` = 7z**. Nhiều khả năng là archive 7z chứa `game_resources.ifs` (theo `Data/Raw/filelist.json.png`: `{"filelist":[{"filename":"game_resources.ifs","url":"http://defulturl"}]}`).
- `Data/Raw/BuiltinRes/gamelet/2693/gamelet2693aovdownloader_bin.zip` — gamelet tải resource (aovdownloader).
- `Data/Raw/assetbundle/...` — asset bundle khởi động.
- Nhiều extension/framework Tencent: `aovai.framework`, `PixUI_Unity.framework`, `aovnet.framework`, `anogs/anort.framework` (anti-cheat), `CrashSight`.

## Chuỗi khoá tìm thấy trong `global-metadata.dat`

Tại offset `863279`:

```
...Thanos/HeroSkin{0}{1}{2}.bytes...
```

→ Game tự dựng đường dẫn dạng `Thanos/HeroSkin{0}{1}{2}.bytes`. Khớp với thư mục tài nguyên tải về trên thiết bị:

```
/private/var/mobile/Containers/Data/Application/<UUID>/
└── Documents/Resources/<version>/Thanos/HeroSkin_1.bytes
    Documents/Resources/<version>/Thanos/HeroSkin_2.bytes
```

Đây là ứng viên chính cho **resource-level injection**: thay nội dung `.bytes` bằng script Lua đã chỉnh sửa (payload seen ở dạng Lua: file ~1.8 MB / ~3 MB, engine Lua 5.x, hàm mở đầu obfuscate để dựng key). Ghi chú từ ngữ cảnh cũ: đường dẫn cụ thể từng thấy là `Documents/Resources/1.84.1/...` hay `1.64.1/...` — **cần xác nhận lại trên máy thật** (sẽ ghi vào `docs/RESEARCH_MUMU.md`).

## Giả thuyết luồng nạp

1. Game khởi động → `aovdownloader` kiểm tra tài nguyên trong `Documents/Resources/<ver>/`.
2. Module `Thanos` đọc `Thanos/HeroSkin_*.bytes`, giải mã/phiên dịch thành Lua và chạy trong VM của game.
3. Payload Lua dựng menu overlay + các chức năng → thao tác được với state game.

## Việc cần làm tiếp (Phase 2)

- [ ] Xác nhận đường dẫn + tên file chính xác sau lần chạy game đầu (dump container trên máy thật/MuMu).
- [ ] Xác định định dạng `.bytes` (có phải Lua thuần / có header / mã hoá gì không).
- [ ] Tìm biến/hàm hook trong Lua runtime của game (menu, esp, object list).
- [ ] Dựng gói `.koi` thật: đích `Documents/Resources/<ver>/Thanos/HeroSkin_*.bytes`.

## Cập nhật 2026-12-27 — xác nhận trên MuMu Android root (Liên Quân 1.64.1.1810130)

Thiết bị ảo: MuMu Player 12, Android 15, `adb root` OK (uid=0, context `u:r:su:s0`).

### Đường dẫn thực tế (Android)

```text
/sdcard/Android/data/com.garena.game.kgvn/files/Resources/1.64.1/
├── Thanos/
│   ├── HeroSkin_1.bytes   114.504 B  (wrapper)  → plain 114.482 B
│   ├── HeroSkin_2.bytes    22.280 B  (wrapper)  → plain  22.261 B
│   ├── HeroSkin_3.bytes     2.472 B  (wrapper)  → plain   2.452 B
│   └── HeroSkin_4.bytes     2.216 B  (wrapper)  → plain   2.197 B
├── ILua_3.pkg.bytes         44.342 B  (ZIP: Lua_Signed/AOV/ILuaActivity/...)
├── LuaSystem_m_n.pkg.bytes  88.893 B  (ZIP, entry "_lua.bytes")
├── KernelLua.pkg.bytes     140.646 B  (ZIP)
└── ... (~60 file .pkg.bytes + nhiều thư mục)
```

- App data nội bộ: `/data/data/com.garena.game.kgvn/files/Resources/181013064/` chứa `arm64-v8a/libil2cpp.so`, `Managed/Metadata/global-metadata.dat` (41.278.084 B).
- Trên iOS tương ứng: `<Data-Container>/Documents/Resources/1.64.1/Thanos/HeroSkin_N.bytes` (Android dùng external files dir, iOS dùng Documents).
- `Thanos` trong Android `global-metadata.dat` offset `886957` giống hệt iOS: `Thanos/HeroSkin{0}{1}{2}.bytes`.

### Định dạng `.pkg.bytes` (Lua)

`ZIP` chứa entry `Lua_Signed/.../*_lua.bytes`; mỗi entry:

```text
"J\0"  ef  u32 uncompressed_len  zstd frame...
```

(`22 4a 00 ef` + zstd magic `28 b5 2f fd`).

### Định dạng `Thanos/HeroSkin_N.bytes`

```text
off 0  u32 LE magic 0x00674A22  ("Jg\0")
off 4  u32 LE plain_len
off 8  AES-128-CBC(zero IV, PKCS7) ciphertext
plain  = InjectFix hotfix binary: u64 magic 0x1FD45F460E2CDBD0, chuỗi "[IFix.ILFixInterfaceBridge, Proj..."
```

Key suy ra từ stem (tên file không đuôi, viết hoa):

```text
h    = java_hash32(stem.upper())         # h = (h*31 + c) & 0xFFFFFFFF
key  = (LE32(h) lặp 4 lần) XOR BASE_KEY  # BASE_KEY = 9964b1b06b038d7fb77db6a754908b73
```

Đã kiểm chứng: decrypt cả 4 file giải ra đúng `IFix` magic.

### Công cụ mới — `tools/heroskin_codec.py`

- `info` — kiểm tra wrapper + IFix magic;
- `decrypt` / `encrypt` — round-trip nội dung IFix (dùng cho quy trình dựng payload);
- test: `tests/test_heroskin_codec.py`.

### Ý nghĩa

Payload cuối cùng sẽ là một **IFix hotfix binary** đã chỉnh sửa (hoặc script hotfix chèn vào) được bọc AES đúng định dạng `HeroSkin_N.bytes`, đặt vào `Documents/Resources/1.64.1/Thanos/`. Game tự nạp `Thanos/HeroSkin{0}{1}{2}.bytes` lúc khởi động → không cần sửa bundle/ký lại.

### Bước tiếp theo

- [ ] Tìm chức năng nào dựng path `Thanos/HeroSkin{0}{1}{2}.bytes` (Il2CppDumper trên `libil2cpp.so` + metadata) để biết `{0}{1}{2}` có giá trị gì và thời điểm nạp.
- [ ] Decrypt + parse 1 file `HeroSkin_N.bytes` → lập bản đồ IFix (method/insn/string) và tìm entry-point tiện chèn (ví dụ log/menu hook).
- [ ] Thử nghiệm: sửa tối thiểu một IFix patch vô hại, encrypt lại, ghi vào MuMu `Thanos/`, khởi động game để quan sát có bị verify/hash-check không.
- [ ] Dựng gói `.koi` thật: đích `Documents/Resources/1.64.1/Thanos/HeroSkin_X.bytes`.
