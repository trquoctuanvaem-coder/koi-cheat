# HANDOFF & YÊU CẦU TRIỂN KHAI — KoiCheat iOS (`com.garena.game.kgvn` 1.64.1)

- **Repo GitHub:** `https://github.com/trquoctuanvaem-coder/koi-cheat` (nhánh `main`)
- **CI Build IPA:** Codemagic (`Build KoiCheat Unsigned IPA`, `mac_mini_m2`)

## 0. Bộ tài liệu & Demo trong thư mục này (`ui-demo/v3-handoff/`)
- `koicheat_interactive_demo.html` — Bản demo **tương tác trực tiếp** Menu In-Game (Bento v8) với đầy đủ hiệu ứng tác động (mở bằng trình duyệt để xem & bấm thử).
- `demo_menu_bento_v8.png` — Ảnh chuẩn giao diện **Menu In-Game (Bento v8)**.
- `demo_ios_app_v2.png` — Ảnh chuẩn giao diện **App iOS bên ngoài** (đủ 3 trạng thái: Sẵn sàng, Lửa cháy khi kích hoạt, Sóng xanh khi khôi phục).
- `art_blood_moon.jpg` — Artwork gốc **Trăng Máu & Tùng Lửa**.
- `art_flame_avatar.jpg` — Artwork gốc **Avatar Hỏa Linh**.

---

## 1. Trạng thái hiện tại của dự án (Đã chạy ổn định 119 FPS trên thiết bị thật)
- **`HeroSkin_2` (`tools/build_skin2.py` — `Project.Plugins_d`):**
  - Đã gỡ hook `LGameActorMgr.PostUpdateFrame` khỏi bản build mặc định (chỉ giữ `ActorServerDataProvider.ConvertServerHeroInfo` và `PlayerBase.IsAtMyTeam` giống V2 `0756a82`).
  - Đã sửa dứt điểm lỗi không cộng được chiêu (`+`), lỗi thanh máu bản thân, và giật lag di chuyển.
- **`HeroSkin_1` (`tools/test_esp17.py` — `Project_d`):**
  - Đã khôi phục `myTransform.position` (fallback `ActorLinker.get_position()`) và `MinimapSys` (`1.0 / 109.0`) từ V2; gỡ `VInt3.op_Explicit`, `SLevelContext`, và `SkillControl`/`SkillSlot`/`CrypticInt32` cũ gây abort `OnGUI`.
- **Kiểm tra local hiện tại:** `build_koicheat.py`, `koipkg.py verify`, và `16/16` unit test (`tests/test_ifix_verify.py`) đều PASS.

---

## 2. Yêu cầu triển khai tiếp

### A. Giao diện App iOS bên ngoài (`ios/KoiCheat/Sources/Views/ContentView.swift` + `Assets.xcassets`)
Áp dụng theo `demo_ios_app_v2.png` cùng 2 artwork `art_blood_moon.jpg` & `art_flame_avatar.jpg`:
1. **Màn 1 (Sẵn sàng kích hoạt):** Hero Header Trăng Máu phủ đỉnh màn hình chuyển mượt vào nền obsidian `#0C0406`; icon Avatar Hỏa Linh bo góc viền vàng-đỏ; các thẻ kính mờ (`Mục tiêu trò chơi`, `Trạng thái hoạt động` 3 bước, 2 ô mini `Gói tài nguyên` + `Khôi phục gốc`); nút chính gradient vàng-cam-đỏ **`Kích hoạt ngay`** (**LƯU Ý: bỏ icon lửa trên nút `Kích hoạt ngay`, chỉ để chữ sạch**) + nút `↺` bên phải.
2. **Màn 2 (Đã kích hoạt — Hiệu ứng lửa cháy):** Khi kích hoạt xong, chạy animation SwiftUI/Canvas lửa cháy bốc nhẹ từ cạnh dưới + tia tàn lửa bay lên, viền màn hình & thẻ phát sáng nóng chảy, badge `Đang bùng cháy`, nút chính chuyển `Mở Liên Quân Mobile`.
3. **Màn 3 (Đang khôi phục — Hiệu ứng khôi phục gốc):** Khi bấm `↺`, chuyển tông sang xanh băng thanh lọc, chạy vệt sóng quét ngang (`scanline`) + vòng xung tỏa ra từ nút `↺` đang xoay + thanh tiến trình xanh (`0% -> 100%`).
4. **Sửa lỗi `Gỡ kích hoạt` (`ios/KoiCheat/Sources/Core/AppModel.swift` & PatchEngine):**
   - Hiện tượng cũ: khi bấm `Gỡ kích hoạt` rồi out game vô lại phòng tập thì game bị lỗi cũ (do restore trả lại bản snapshot cũ từng dính `.bytes` lỗi). Cần đảm bảo khôi phục/xoá sạch file patch trong `Documents/Resources/1.64.1/Thanos/` về đúng trạng thái game gốc.

### B. Giao diện Menu In-Game (`tools/test_esp17.py` + `tools/crimson_assets.py`)
Áp dụng bố cục **Floating Command Deck + Bento 3 vùng** theo `demo_menu_bento_v8.png` và `koicheat_interactive_demo.html`:
1. **Thanh Dock nổi trên cùng:** Avatar Hỏa Linh + `Koi Cheat` (**không** để chữ `Hỏa Nguyệt V3`), các tab ngang dạng pill (`Chính`, `Trang phục`, `Quái rừng`, `+ Mở rộng`, `Cài đặt`), badge `120 FPS`, nút đóng tròn `×`.
2. **Khối Totem bên trái:** Hiển thị tranh `art_blood_moon.jpg` tỉ lệ dọc (chỉ để nhãn `1.64.1`), phía dưới gắn nút nguồn **`Vẽ ESP Tổng` (`BẬT`/`TẮT`)** + 2 ô nhanh **`Minimap`** và **`Icon Tròn`**.
3. **Khối Bento giữa:**
   - Trên: `Hiển thị chiến đấu` gồm lưới 6 ô (`Hộp 4 góc`, `Thanh máu`, `Vòng 3D`, `Hồi chiêu`, `Bổ trợ HUD`, `Cảnh báo`) kèm nút chuyển **`‹ Trang 1 / 2 ›`** để mở rộng chức năng về sau.
   - Dưới: Thanh **`Tầm nhìn Camera`** mảnh gọn 1 hàng kèm nút nhanh `1.0x / 1.4x / 1.6x / 1.8x` và pill số `1.60x`.
4. **Khối phải (`Bổ sung`):** 1 khối liền mạch (`Tên tướng`, `Khoảng cách`, `Đường kẻ`, `Ẩn khi thấy` + ô chờ mở rộng). **Không** có mục `Chế độ nhanh` và **không** có dòng chữ `Ẩn / Hiện nhanh · Chạm đúp 3 ngón`.
5. **Tab Quái rừng:** Xoá mục `Máu Quái` (`koi_o_m_hp` / `omhp`).
6. **Hiệu ứng tác động trên Menu (nhẹ, giữ 120 FPS, không dùng hiệu ứng lửa kiểu IPA):**
   - Chuyển tab: pill active trượt mượt (`lerp` theo `Time.unscaledDeltaTime`) + chuyển nội dung êm.
   - Bấm bật/tắt ô & công tắc: phản hồi nhấn đàn hồi + gợn sáng ngắn khi bật `ON`; tắt `Vẽ ESP Tổng` sẽ hạ sáng 2 khối chức năng.

### C. Nâng cấp ESP theo chuẩn V2 `koi4th` (`tools/test_esp17.py`)
1. **Dải HUD giữa trên màn hình (`Bổ Trợ` + `Ulti CD`):** Mỗi tướng địch xếp dọc: Kim cương xanh → Icon tướng **tròn viền đỏ** → Thanh mảnh xanh → Icon **Bổ Trợ tròn** → Icon **Chiêu cuối + số giây CD to rõ**.
2. **Minimap:** Đổi icon tướng địch từ vuông sang **hình tròn viền đỏ** (bake circular mask 1 lần ở `LobbyLogic.LateUpdate`).
3. **ESP trên người địch:** Hộp **4 góc L** mảnh thoáng (bỏ portrait vuông đè thân tướng), `Vòng 3D` mượt dưới chân (**bỏ sạch các chấm trắng** và đường chấm trắng đi theo địch), 3 icon tròn **Hồi Chiêu `S1 / S2 / S3`** + khoảng cách ngay dưới chân địch.
4. **Độ bám & gọn:** Bỏ cache `30` frame của `Camera.main` và xoá dòng debug `ESP: am=... cam=... h=... d=...` ở góc trái trên.
5. **Đọc `Bổ Trợ` & `Hồi Chiêu` an toàn:** Đọc `ActorLinker.SkillControl.SkillSlotArray` trong `OnGUI` với đầy đủ null-guard từng slot (tuyệt đối không hook `PostUpdateFrame`).

---

## 3. Ràng buộc kỹ thuật bắt buộc (không được phá vỡ)
- Giữ **119–120 FPS**: trong `LogConsole.OnGUI` tuyệt đối **0 `GUI.DrawTexture` 8 tham số**, **0 `Texture2D.ReadPixels` / `SetPixel`**, giữ early-exit `EventType.Layout`. Toàn bộ texture UI phải bake/load 1 lần ở `LobbyLogic.LateUpdate` hoặc nhúng base64 tĩnh trong `tools/crimson_assets.py`.
- Tuyệt đối **không** hook `LGameActorMgr.PostUpdateFrame` trong `HeroSkin_2` (`tools/build_skin2.py`).
- Trước khi build IPA trên Codemagic (`Build KoiCheat Unsigned IPA`), bắt buộc pass 100%:
  1. `python tools/build_koicheat.py`
  2. `python tools/koipkg.py verify ios/KoiCheat/Resources/koicheat.koi`
  3. `python -m unittest discover -s tests -v`
