# Kiến trúc KoiCheat

## 1. Tổng quan

```
┌───────────────────────────── iPhone (non-jailbreak) ─────────────────────────────┐
│                                                                                   │
│  KoiCheat.app (IPA, ký bằng cert cá nhân)                                         │
│   ├─ Hotd0gBridge (Swift) ──► Hotd0gShim.m (ObjC, GPL-3.0)                        │
│   │      └─ NSXPCConnection "com.apple.siri.VoiceShortcuts.xpc"                   │
│   │         └─ resolveBookmarkData: (thiếu check allowFileBookmarksAccess)        │
│   │            └─ FileProvider bookmark giả → PhotosFileProvider traversal       │
│   │               └─ sandbox_extension_consume → R/W Data/Application             │
│   ├─ SandboxService: quét container → tìm com.garena.game.kgvn                    │
│   ├─ InjectionEngine: backup → apply → journal → restore                          │
│   └─ UI SwiftUI: Dashboard / Mục tiêu / Gói .koi / Nhật ký                        │
│                                                                                   │
│  /private/var/mobile/Containers/Data/Application/<UUID-LQ>/                       │
│   ├─ Documents/Resources/<ver>/Thanos/...      ← đích đến của payload            │
│   └─ ... (dữ liệu game, không đụng bundle cài đặt)                                │
│                                                                                   │
│  Liên Quân (com.garena.game.kgvn, Unity IL2CPP)                                  │
│   └─ nạp resource trong Documents/Resources/... → chạy Lua payload (Phase 2)      │
└───────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Tầng loader — KoiCheat.app

### 2.1 Luồng chính

1. `bootstrap`: cài logger cho shim (`hd_set_logger`), nạp danh sách gói `.koi` từ `Documents/Packages`.
2. `Thoát sandbox`:
   - `hd_connect()` — mở XPC tới `com.apple.siri.VoiceShortcuts.xpc`, kiểm chứng bằng `getVoiceShortcutsWithCompletion:` (control).
   - `hd_photos_grant("/private/var/mobile/Containers/Data/Application")` — resolve bookmark giả qua PhotosFileProvider (item `../../../../Data/Application`), consume sandbox extension.
3. `Dò container`: đọc `.com.apple.mobile_container_manager.metadata.plist` trong từng thư mục UUID; so khớp `MCMMetadataIdentifier == "com.garena.game.kgvn"`.
4. `Inject`: áp gói `.koi` lên container đã chọn.
5. `Restore`: hoàn tác theo journal.

### 2.2 Vì sao không sửa bundle game?

AMFI kiểm tra chữ ký code; sửa `Payload/kgvn.app` sẽ làm app bị kill khi mở. hotd0g chỉ là sandbox escape ở tầng userland (không phải kernel R/W), nên hướng đi là **ghi dữ liệu trong data container** — nơi game tự đọc/ghi resource, không bị chữ ký ràng buộc.

## 3. Tầng gói — định dạng `.koi` (KOIPKG1)

Little-endian:

| Offset | Kiểu | Giá trị |
| --- | --- | --- |
| 0 | 8 B | magic `KOIPKG1\0` |
| 8 | u32 | format version = 1 |
| 12 | u32 | độ dài manifest JSON (UTF-8) |
| 16 | n B | manifest JSON |
| 16+n | ... | các blob nối tiếp theo đúng thứ tự `files[]` |

Manifest:

```json
{
  "formatVersion": 1,
  "id": "probe-1",
  "name": "KoiCheat Probe",
  "version": "1.0.0",
  "author": "koi",
  "note": "payload thử nghiệm",
  "createdAt": "2026-12-27T00:00:00Z",
  "files": [
    { "path": "Documents/KoiCheat/probe.txt", "mode": "replace", "size": 19, "sha256": "…" }
  ]
}
```

Quy tắc:
- `path` luôn tương đối so với container (`/private/var/mobile/Containers/Data/Application/<UUID>`), không bắt đầu bằng `/`, không chứa `..`, `.`, `\`, NUL.
- `mode`: `replace` (ghi đè, có backup) hoặc `add` (bắt buộc file chưa tồn tại).
- `size` + `sha256` của từng blob được kiểm tra khi nạp — sai là từ chối cả gói.

Cài đặt: `tools/koipkg.py` (Python) và `KoiPackage.swift` (iOS) cùng theo spec này.

## 4. Tầng giao dịch — InjectionEngine

Thư mục làm việc của loader: `Documents/koicheat/` (trong container của chính KoiCheat.app).

```
Documents/koicheat/
└── tx/<txid>/
    ├── tx.json          # journal
    └── backup/<path>    # bản gốc các file đã tồn tại
```

`tx.json`:

```json
{
  "id": "UUID",
  "packageID": "probe-1",
  "packageName": "KoiCheat Probe",
  "containerPath": "/private/var/mobile/Containers/Data/Application/<UUID>",
  "startedAt": "ISO-8601",
  "state": "applying | applied | restored | rolledBack",
  "files": [
    { "relativePath": "Documents/...", "existed": true, "backupFile": "Documents/...", "newSha256": "…" }
  ]
}
```

Thứ tự apply:
1. `state=applying` được ghi TRƯỚC khi ghi đè bất kỳ file đích nào.
2. Với từng file: nếu đích tồn tại → copy vào `backup/`; ghi record vào journal.
3. Ghi blob bằng `Data.write(options: .atomic)`.
4. `state=applied`.
5. Lỗi bất kỳ → rollback (khôi phục backup / xoá file mới thêm) → `rolledBack`.

Restore: đọc `tx.json`, với mỗi file (`files.reversed()`):
- `existed == true` → copy backup trở lại đích;
- `existed == false` → xoá file đã thêm.
→ `state=restored`.

App khởi động lại sau khi bị kill giữa chừng sẽ thấy `applying`/`applied` và cho phép restore.

## 5. Tầng payload runtime (Phase 2)

- Đích nghiên cứu: game nạp các file `.bytes` trong `Documents/Resources/<version>/Thanos/` (chuỗi `Thanos/HeroSkin{0}{1}{2}.bytes` có trong `global-metadata.dat`).
- Hướng đi: thay file `.bytes` bằng script Lua đã chỉnh sửa để game thực thi menu/ESP.
- Việc này cần nghiên cứu thêm qua MuMu Android root (`docs/RESEARCH_MUMU.md`) và bản iOS thật.
