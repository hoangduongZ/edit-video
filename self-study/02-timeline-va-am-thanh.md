# Bài 2: Đọc Hiểu Timeline & Âm Thanh Chuẩn Senior

Hãy tưởng tượng **Timeline** giống như một **bánh hamburger nhiều tầng** nhìn ngang theo thời gian (từ trái = `00:00` sang phải = `00:34`). Tầng nằm trên sẽ đè lên tầng nằm dưới.

---

## 1. Phần Hình (Video & Đồ họa — `V1` đến `V5`)

Trong dự án `quang-cao-dep-nesty`, bạn sẽ thấy các tầng sau trên HyperFrames Studio:

1. **Track 0 (`V1` — 13 clip rời nhau: `V1 01 Hook Run` → `V1 13 Cta Hero End`):**
   - Đây là tầng đáy chứa video thật.
   - Dân chuyên nghiệp **tách thành 13 clip nhỏ rời nhau** (thay vì gộp 1 file) để muốn cắt bớt, kéo dài hay thay riêng cảnh số 5 đều sửa được ngay trong vài giây.
2. **Track 1 (`V3` — `V3 Scrim Bottom`):**
   - Là một lớp phủ màu đen trong suốt mờ dần từ dưới lên.
   - **Tác dụng:** Làm nền phía dưới hơi tối nhẹ để chữ phụ đề màu trắng/vàng nổi bật lên, không bị chìm vào mặt đất hay quần áo sáng màu.
3. **Track 2 & 3 (`V4` — Thẻ tiêu đề, USP, nút CTA, mũi tên):**
   - Tại sao lại cần **2 track** (Track 2 và Track 3)?
   - **Quy tắc Timeline:** Hai thứ xuất hiện **cùng một thời điểm** không nên nằm đè lên nhau trên cùng 1 hàng. Ví dụ ở giây `0.22s–3.3s`, thẻ `V4 Hook 1` nằm ở Track 2 thì thẻ `V4 Hook 2` nằm ở Track 3; cuối video `V4 Cta Btn` nằm ở Track 2 thì `V4 Cta Arrow` nằm ở Track 3.
4. **Track 4 (`V5` — `V5 Cap 01` → `V5 Cap 26`):**
   - 26 cụm phụ đề ngắn (mỗi cụm 3–7 từ) chạy nhả chữ từng từ. Nằm ở tầng trên cùng để không bao giờ bị thẻ khác che mất.

---

## 2. Phần Tiếng (Audio — `A1`, `A2`, `A3`)

Cuộn thanh Timeline xuống dưới cùng, bạn sẽ thấy **3 dải sóng âm (Waveform)** tách biệt — đây là bí quyết làm video nghe "rất cuốn":

- **Track 5 (`A1 Voiceover` — Giọng đọc):**
  - Là **xương sống** của cả video. Dân edit luôn dựng giọng đọc trước (gọi là **Radio Cut**), rồi mới cắt hình `V1` và gắn chữ `V5` bám theo nhịp sóng âm này.
- **Track 6 (`A2 Sfx` — Hiệu ứng âm thanh):**
  - Nhìn sóng âm của `A2`, bạn sẽ thấy đa số là đường thẳng im lặng, thỉnh thoảng nhô lên **9 gai sóng nhọn**.
  - Hãy dóng thẳng 9 gai sóng đó lên trên: chúng rơi **trùng khít** vào lúc mở Hook (`pop_cartoon`), lúc sản phẩm hiện ra (`ding_real`), lúc đổi cảnh (`whoosh`), lúc nhắc tới sticker (`twinkle`), và lúc kêu bấm giỏ hàng (`money` + `mouse_click`).
  - **Tác dụng:** Đánh thức tai người xem mỗi 3–4 giây để họ không bị buồn ngủ.
- **Track 7 (`A3 Bgm` — Nhạc nền):**
  - Sóng âm đều, nhỏ nhẹ suốt video (`volume = 0.14` so với giọng nói, có tăng dần ở đầu và nhỏ dần ở cuối — gọi là **Fade-in / Fade-out**).
  - **Nguyên tắc vàng:** Nhạc nền chỉ để tạo không khí vui tươi, **tuyệt đối không được to ngang giọng nói**.

---

## 🧪 Thử nghịch ngay (3 phút)
Trên HyperFrames Studio (`http://localhost:4321`):
1. Cuộn xuống nhìn 3 dải sóng `A1`, `A2`, `A3` và thử **tắt tiếng (Mute)** từng track một để cảm nhận sự khác biệt:
   - Tắt `A2 Sfx` và `A3 Bgm` (chỉ nghe giọng `A1`): thấy video khô khan hơn hẳn.
   - Bật lại cả 3 track: thấy video có nhịp và sinh động ngay lập tức.
2. Kéo thanh thời gian đến đúng một gai nhọn trên `A2 Sfx` (ví dụ `00:21` — tiếng `twinkle` lấp lánh), nhìn lên `V1` và `V4` xem lúc đó hình đang hiện gì!
