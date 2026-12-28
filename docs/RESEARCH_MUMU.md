# Nghiên cứu với MuMu Android root

Mục đích: dùng bản Android của Liên Quân (chạy trong MuMu Player 12, bật root) để mổ xẻ resource/Lua của game trước khi port payload sang iOS.

## Chuẩn bị MuMu

1. Cài MuMu Player 12 → Settings → bật **Root** (và tắt "Remove root" nếu có), khởi động lại instance.
2. Kiểm tra ADB:
   ```powershell
   adb connect 127.0.0.1:7555      # cổng mặc định MuMu 12, xem trong Settings nếu khác
   adb devices
   adb shell su -c id               # kỳ vọng uid=0(root)
   ```
3. Cài Liên Quân Android: `adb install "C:\Users\TUF FX607\Downloads\Garena-Lien-Quan-Mobile-1.64.1.14.xapk"`
   (file .xapk có thể là zip: giải nén lấy apk chính + obb → `adb install-multiple` / copy obb vào `/sdcard/Android/obb/com.garena.game.kgvn/`).

## Lấy dữ liệu

```powershell
adb shell su -c "ls -la /data/data/com.garena.game.kgvn"
adb shell su -c "ls -la /data/data/com.garena.game.kgvn/files"
adb shell su -c "find /data/data/com.garena.game.kgvn -iname '*game_resources*'"
```

- Dump thư mục game: `adb exec-out su -c "tar -c /data/data/com.garena.game.kgvn 2>/dev/null" > kgvn_data.tar`
- Tìm script Lua/resource:
  ```powershell
  adb exec-out su -c "tar -c /sdcard/Android/data/com.garena.game.kgvn 2>/dev/null" > kgvn_sd.tar
  ```
- Ghi chú path đã xác nhận vào `docs/TARGET_LIENQUAN.md`.

## Mục tiêu phân tích

- Cấu trúc `Documents/Resources/<version>/Thanos/` + file `HeroSkin_*.bytes`.
- Định dạng `.bytes`: đọc 64 byte đầu (magic? có phải Lua thuần? có mã hoá XOR/header?).
- Tìm trong Lua/IL2CPP: hàm nạp `Thanos/HeroSkin`, tên biến quản lý resource, hook menu/ESP.
- Kiểm chứng bằng Frida trên Android (tuỳ chọn):
  ```powershell
  adb push frida-server /data/local/tmp/ && adb shell su -c "chmod 755 /data/local/tmp/frida-server && /data/local/tmp/frida-server &"
  ```

## Kết nối với iPhone / IPA

- Nghiệm thu trên iOS: build IPA (docs/BUILD.md) → ký → cài → chạy "Thoát sandbox" → "Dò container" → inject `.koi` → mở Liên Quân.
- Log app + log hotd0g hiển thị ở tab Nhật ký; copy ra để đối chiếu.
