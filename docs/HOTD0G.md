# Ghi chú hotd0g

Nguồn: https://github.com/lostfnm/hotd0g (GPL-3.0, tác giả Simon Münch / `lostfnm`).
Bản sao shim trong dự án: `ios/KoiCheat/ThirdParty/hotd0g/Hotd0gShim.{h,m}` + `LICENSE` (commit `74196395492f8c1132587869b60984aa7f8ab978`).

## Chuỗi lỗi (tóm tắt)

1. `siriactionsd` vends XPC `com.apple.siri.VoiceShortcuts.xpc` với protocol `VCVoiceShortcutManagerXPCInterface`.
2. `-[VCVoiceShortcutManagerAccessWrapper resolveBookmarkData:completion:]` **thiếu kiểm tra** `allowFileBookmarksAccess` (khác với `resolveFilePath:workflowID:completion:`). Nó resolve bất kỳ bookmark nào caller đưa, và trả về `FPSandboxingURLWrapper` có sandbox extension.
3. Blob trong bookmark không được kiểm tra → có thể giữ blob hợp lệ rồi đổi provider/item.
4. Chuyển provider → `com.apple.mobileslideshow.PhotosFileProvider` (item traversal `../../../../Data/Application`) → resolve ra container của app khác → nhận scope token.
5. `sandbox_extension_consume(token)` → app có quyền đọc/ghi trên cây đó (`/private/var/mobile/Containers`, `/private/var/mobile/Media`, `/private/var/mobile/Library`).
6. Biến thể `LocalStorage` + `fid=<inode>`: resolve theo inode (inode lấy qua `fsgetpath` sweep) cho các path không `lstat` được.

Ảnh hưởng: iOS 15.0 → 27.3 RC (0-day tại thời điểm công bố).

## API shim (Hotd0gShim.h)

```c
void hd_set_logger(void (^log)(NSString *line));
NSDictionary *hd_connect(void);
NSDictionary *hd_grant(NSString *path);        // bookmark route
NSDictionary *hd_status(NSString *path);
NSDictionary *hd_list(NSString *path);
NSDictionary *hd_read(NSString *path, unsigned long long offset, unsigned long long maxBytes);
NSDictionary *hd_identity(void);
NSDictionary *hd_fid_grant(NSString *path);    // LocalStorage fid=<inode>
NSDictionary *hd_photos_grant(NSString *path); // PhotosFileProvider traversal
```

Lưu ý khi dùng:
- `hd_set_logger` chỉ nhận block một lần là tốt nhất; giữ block trong closure tĩnh.
- Các hàm grant đều chờ tối đa 8 giây (dispatch_semaphore) — **gọi ở background queue**, không gọi trên main thread.
- `hd_photos_grant` chỉ nhận path dưới `/private/var/mobile/Containers/...` hoặc `/private/var/mobile/Media/...`; `ok` khi wrapper resolve đúng URL, khớp path kỳ vọng và mở được file (errno 0).
- Shim tự `sandbox_extension_consume` token → sau grant, `FileManager`/`Data` thường dùng được trực tiếp. `hd_status` để kiểm tra `readable/writable/listable`.
- `hd_fid_grant` yêu cầu inode map (có thể mất vài giây vì sweep) — chỉ dùng khi đường bookmark không đủ.

## Tích hợp trong KoiCheat

- `ios/KoiCheat/Sources/Core/Hotd0gBridge.swift`: gọi C API, chuẩn hoá `NSDictionary` → `[String: Any]`.
- `ios/KoiCheat/Sources/Core/SandboxService.swift`:
  - `connect()` → `hd_connect()`
  - `reachApplications()` → `hd_photos_grant("/private/var/mobile/Containers/Data/Application")`
  - `scanContainers()` → đọc metadata plist tìm `com.garena.game.kgvn`
  - `ensureContainerGrant(container)` → nếu chưa read/list được thì `hd_photos_grant(container.path)`
- `hd_grant`/`hd_fid_grant` có sẵn trong bridge để dự phòng khi cần đường khác.

## Giấy phép

Hotd0g là GPL-3.0. Việc phân phối IPA chứa shim phải tuân thủ GPL (kèm nguồn + LICENSE). Dự án giữ nguyên `LICENSE` cạnh shim và ghi công trong `docs/HOTD0G.md` này.
