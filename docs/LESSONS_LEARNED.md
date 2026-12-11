# Lessons Learned (Đọc trước khi dựng — 1 dòng = 1 luật)

- **[HF-01]** Thẻ tiêu đề/badge/CTA/phụ đề: dùng HTML/CSS thuần `width: max-content`, KHÔNG dùng PNG full-screen `1080×1920`, KHÔNG đặt `pointer-events: none` (để kéo/sửa được trong Studio).
- **[HF-02]** Khóa video nền & lớp tối đáy bằng `pointer-events: none` trên `.bg-video`, `.scrim` (tránh kéo nhầm nền). Đóng/reload `index.html` ở editor ngoài khi chỉnh trên Studio.
- **[HF-03]** Hiệu ứng lặp (`repeat`/`yoyo`, vd mũi tên CTA): đặt vị trí tĩnh (`top`/`left`) ở wrapper, chỉ tween offset tương đối (`x`/`y`/`scale`) ở `.inner`; nếu kéo trên Studio làm giãn tween thì reset tween.
- **[HF-04]** Copy đủ file vào `hf_project/assets/` TRƯỚC khi chạy `npx hyperframes preview`; thêm asset mới thì restart server preview để tránh lỗi 404.
- **[HF-05]** Phụ đề TikTok: tách từng từ `<span class="word">` theo cụm 3–7 từ, tween GSAP bật vàng `#FFE600` lúc nói rồi chuyển trắng `#FFFFFF` khi sang từ tiếp theo.
- **[HF-06]** Chữ tiếng Việt in hoa dùng `-webkit-background-clip: text` (màu gradient): BẮT BUỘC đặt `display: inline-block; line-height: 1.32+; padding-top: 0.34em;` (và kiểm tra ảnh crop 1:1) để không bị cắt mất dấu mũ/dấu thanh xếp tầng (`Ố`, `Ễ`, `Ằ`, `Ứ`, `È`, `Í`).
- **[HF-07]** Vị trí phụ đề `9:16`: đặt ở lower-third căn giữa (`bottom: ~340px; left: 50%; max-width: 820px`) để không che chủ thể/xe ở giữa khung hình, và TẮT phụ đề ở màn danh thiếp/CTA toàn màn hình.
- **[HF-08]** Cỡ chữ đọc & ngắt dòng trên mobile (`1080×1920`): giữ tối thiểu `28px` (đạt `0` cảnh báo `CRAFT` trong `hyperframes check`), đặt `data-layout-ignore` cho lớp scrim trang trí toàn màn hình, và kiểm tra ngắt dòng chủ động để không rớt 1 từ mồ côi.
- **[HF-09]** Danh thiếp / màn CTA cuối video: giữ tối thiểu `5.5–6.5s` (kèm BGM fade-out êm `1.0–1.5s`) để người xem kịp đọc đủ quyền lợi và chụp màn hình; luôn căn giữa `50%` và chuyển màu đồng bộ 100% với bảng màu toàn phim.
- **[VID-01]** Footage iPhone HDR (`.MOV`): luôn chuẩn hóa sang `1080×1920`, `30fps`, `yuv420p`, `bt709`, `tv` range trước khi nạp `assets/` (khớp màu Studio vs render).
- **[VID-02]** Timeline chuẩn Senior: giữ từng clip SDR rời nhau ở `V1` + tách riêng 3 track audio (`A1` Voice / `A2` SFX / `A3` BGM); nếu ghép `xfade` phải trừ `(N-1) * xfade_dur`.
- **[VID-03]** Luôn tạo contact sheet kiểm tra trực quan toàn bộ ảnh/video nguồn trước khi chọn clip (tránh lẫn sản phẩm khác).
- **[VID-04]** KHÔNG dùng FFmpeg `deshake` (1-pass) cho footage iPhone có chủ thể di chuyển lớn: iPhone đã có chống rung quang học OIS (`jitter ~0.04`), chạy `deshake` sẽ nhầm chuyển động chủ thể thành rung máy làm nền giật 0→3→0 px từng frame.
- **[VID-05]** Đạo diễn & thẩm mỹ ("ít mà đắt"): KHÔNG bịa thông số HUD kiểu AI (như góc nghiêng `34°`) hoặc gắn lửa/filter nhiệt giả lên footage đời thật; ưu tiên chỉnh màu đồng nhất toàn phim + tách nền RVM (chữ 3D sau chủ thể, Color Spotlight) để sang và chân thực.
- **[VID-06]** Nhịp cắt & đồng bộ lời đọc: cho mỗi cảnh thời gian "thở" hợp lý (tránh cắt giật liên tục gây mỏi mắt), KHÔNG nhồi thẻ chữ lướt `<0.5s` không có giọng đọc, và khóa thời điểm đổi ảnh/cảnh địa điểm đúng theo mốc `vo_timings.json` thay vì chia đều ước lượng.
- **[AUD-01]** `edge-tts`: chỉ truyền `--voice` + `--text` (bỏ `--pitch`/`--rate`), tăng tốc bằng FFmpeg `atempo=1.18`, cache từng câu + retry nghỉ `2–3s` để tránh `NoAudioReceived`.
- **[AUD-02]** Script trộn âm thanh (`work/mixed_audio.wav`) PHẢI tự động copy đồng bộ sang `work/hf_project/assets/audio/mixed_audio.wav` và kiểm chứng thời lượng bằng `ffprobe` (tránh Studio/render dùng nhầm bản audio cũ khi nới timeline).
- **[QA-01]** Nghiệm thu bắt buộc 2 lớp: (1) `npx hyperframes check --json` đạt `0 error` + soi ảnh snapshot 1:1 kiểm tra dấu tiếng Việt/bố cục trước khi render; (2) trích khung hình trực tiếp từ `output/final.mp4` đối chiếu 100% parity sau khi render.

<!-- Mẫu thêm mới: - **[MÃ-XX]** Luật hành động cụ thể (ngắn 1 dòng). -->
