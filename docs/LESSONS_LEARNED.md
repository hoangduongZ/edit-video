# Sổ Tay Lỗi Đã Gặp & Cách Phòng Tránh (`LESSONS_LEARNED.md`)

> **Quy tắc bắt buộc cho AI Agent:** Đọc nhanh tài liệu này **trước khi dựng dự án mới** để không lặp lại các lỗi đã từng xử lý. Khi phát sinh lỗi mới trong quá trình làm video, ghi bổ sung ngay vào cuối file theo mẫu chuẩn.

---

## 1. HyperFrames Studio & Giao diện chỉnh sửa

### [HF-01] Không bấm chọn / kéo thả / sửa chữ được trên canvas Studio
- **Triệu chứng:** Thẻ tiêu đề, badge USP, nút CTA hiện đúng nhưng trỏ chuột vào không chọn hay di chuyển được.
- **Nguyên nhân:** Xuất chữ thành ảnh PNG full màn hình `1080×1920` hoặc gắn `pointer-events: none` lên lớp thẻ chữ.
- **Cách phòng tránh:** Luôn dựng tiêu đề, badge, CTA và phụ đề bằng **HTML/CSS thuần đúng kích thước nội dung (`width: max-content`)** và **không đặt `pointer-events: none`**.

### [HF-02] Kéo nhầm video nền hoặc mất thẻ `<video>` khi sửa song song
- **Triệu chứng:** Video nền bị dịch lệch khung hoặc mất hẳn `Base Sdr` sau khi thao tác trên Studio/editor.
- **Nguyên nhân:** Video nền không khóa tương tác chuột; hoặc mở song song `index.html` ở editor ngoài rồi bấm `Cmd+S` ghi đè trạng thái mới.
- **Cách phòng tránh:**
  - Luôn đặt `pointer-events: none;` cho `.bg-video` và lớp `.scrim` nền tối.
  - Đóng hoặc reload tab `index.html` ở editor ngoài khi đang chỉnh trực tiếp trong HyperFrames Studio.

### [HF-03] Hiệu ứng lặp (mũi tên nhún, icon rung) bị đứng yên sau khi kéo vị trí trên Studio
- **Triệu chứng:** Mũi tên CTA đang nhún đều bỗng đứng yên sau khi kéo di chuyển vị trí bằng chuột trên Studio.
- **Nguyên nhân:** Studio tự động gộp toạ độ kéo mới vào tween lặp (`repeat`, `yoyo`) và kéo giãn `duration` tween thành hàng chục giây.
- **Cách phòng tránh:** Đặt vị trí tĩnh bằng CSS (`top` / `left`) trên phần tử bọc ngoài, chỉ animate độ lệch tương đối (`x`, `y`, `scale`) trên `.inner`. Nếu đã kéo trên Studio làm giãn tween, reset lại `top`/`left` và tween lặp gọn trong `index.html`.

### [HF-04] Asset mới copy vào `hf_project/assets/` bị lỗi `HTTP 404` trên Studio
- **Triệu chứng:** Khung preview đen, hiện icon ảnh vỡ, console báo 404 dù file tồn tại trên ổ cứng.
- **Nguyên nhân:** Server `npx hyperframes preview` chạy trước khi copy asset mới vào `assets/` nên chưa index file mới.
- **Cách phòng tránh:** Copy đủ video, audio, ảnh vào `hf_project/assets/` **trước** khi chạy `npx hyperframes preview`; nếu thêm asset mới khi server đang chạy thì khởi động lại server preview.

### [HF-05] Phụ đề hiện cả câu tĩnh thay vì "nói tới đâu chữ nhả ra tới đấy"
- **Triệu chứng:** Cả câu dài hiện ra cùng lúc, thiếu nhịp TikTok.
- **Nguyên nhân:** Gom toàn bộ câu vào một `<div>` và chỉ fade-in 1 lần.
- **Cách phòng tránh:** Chia mỗi câu thành các cụm 3–7 từ (`cg-01`..`cg-XX`), bọc từng từ trong `<span class="word">`, và dùng GSAP bật từng từ màu nổi (`#FFE600`) đúng mốc nói rồi chuyển về màu trắng (`#FFFFFF`) khi từ kế tiếp xuất hiện.

---

## 2. Footage, Màu sắc & Đồng bộ thời lượng

### [VID-01] Cảnh báo lệch màu HDR / SDR với video quay bằng iPhone (`.MOV`)
- **Triệu chứng:** HyperFrames báo video là HDR và FFmpeg thiếu `libzimg`, màu bản preview khác bản render SDR.
- **Nguyên nhân:** Footage gốc từ iPhone là HEVC 10-bit HDR (`bt2020`).
- **Cách phòng tránh:** Luôn chuẩn hóa footage nguồn sang **`1080×1920`, `30 fps`, `yuv420p`, `bt709`, `color_range tv`** trước khi đưa vào `hf_project/assets/`.

### [VID-02] Video bị dài hơn âm thanh & lệch khớp cảnh khi có chuyển cảnh `xfade`
- **Triệu chứng:** Timeline HyperFrames dài hơn bản gốc ~1.5–2s, hình bị trễ dần so với giọng đọc.
- **Nguyên nhân:** Nối nối tiếp các clip rời mà quên trừ đi độ chồng lấn của từng chuyển cảnh (`(N - 1) × xfade_duration`).
- **Cách phòng tránh:** Ghép sẵn `base_video_sdr.mp4` đã tính đúng offset `xfade` (hoặc tính chính xác `data-start` có trừ độ chồng lấn) và đối chiếu tổng thời lượng khớp 100% với `vo_timings.json`.

### [VID-03] Chọn nhầm footage không liên quan trong thư mục nguồn (AirDrop)
- **Triệu chứng:** Trong 1 thư mục AirDrop lẫn nhiều sản phẩm khác nhau (giày, dép khác mẫu, màn hình máy tính).
- **Nguyên nhân:** Chọn clip theo tên file mà chưa kiểm tra hình ảnh thực tế.
- **Cách phòng tránh:** Luôn tạo **contact sheet** (lưới thumbnail kèm tên file + thời lượng) cho toàn bộ ảnh/video nguồn và xem trực quan trước khi viết kịch bản và cắt clip.

---

## 3. Âm thanh & TTS

### [AUD-01] `edge-tts` báo lỗi `NoAudioReceived`
- **Triệu chứng:** Lệnh `edge-tts` trả về mã lỗi 1 với `NoAudioReceived`.
- **Nguyên nhân:** Cờ `--pitch` hoặc `--rate` bị từ chối, hoặc gọi nhiều câu liên tiếp quá nhanh bị giới hạn tần suất (rate-limit).
- **Cách phòng tránh:** Gọi `edge-tts` chỉ với `--voice` và `--text`, tăng tốc nhịp đọc bằng FFmpeg (`atempo=1.18`), có cơ chế cache file đã tạo + retry kèm nghỉ `2–3s` giữa các request.

---

## Mẫu ghi nhận lỗi mới (copy khi cập nhật)

```markdown
### [MÃ-XX] Tên lỗi ngắn gọn
- **Triệu chứng:** ...
- **Nguyên nhân:** ...
- **Cách phòng tránh:** ...
```
