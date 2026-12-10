# Lessons Learned (Đọc trước khi dựng — 1 dòng = 1 luật)

- **[HF-01]** Thẻ tiêu đề/badge/CTA/phụ đề: dùng HTML/CSS thuần `width: max-content`, KHÔNG dùng PNG full-screen `1080×1920`, KHÔNG đặt `pointer-events: none` (để kéo/sửa được trong Studio).
- **[HF-02]** Khóa video nền & lớp tối đáy bằng `pointer-events: none` trên `.bg-video`, `.scrim` (tránh kéo nhầm nền). Đóng/reload `index.html` ở editor ngoài khi chỉnh trên Studio.
- **[HF-03]** Hiệu ứng lặp (`repeat`/`yoyo`, vd mũi tên CTA): đặt vị trí tĩnh (`top`/`left`) ở wrapper, chỉ tween offset tương đối (`x`/`y`/`scale`) ở `.inner`; nếu kéo trên Studio làm giãn tween thì reset tween.
- **[HF-04]** Copy đủ file vào `hf_project/assets/` TRƯỚC khi chạy `npx hyperframes preview`; thêm asset mới thì restart server preview để tránh lỗi 404.
- **[HF-05]** Phụ đề TikTok: tách từng từ `<span class="word">` theo cụm 3–7 từ, tween GSAP bật vàng `#FFE600` lúc nói rồi chuyển trắng `#FFFFFF` khi sang từ tiếp theo.
- **[VID-01]** Footage iPhone HDR (`.MOV`): luôn chuẩn hóa sang `1080×1920`, `30fps`, `yuv420p`, `bt709`, `tv` range trước khi nạp `assets/` (khớp màu Studio vs render).
- **[VID-02]** Timeline chuẩn Senior: giữ từng clip SDR rời nhau ở `V1` + tách riêng 3 track audio (`A1` Voice / `A2` SFX / `A3` BGM); nếu ghép `xfade` phải trừ `(N-1) * xfade_dur`.
- **[VID-03]** Luôn tạo contact sheet kiểm tra trực quan toàn bộ ảnh/video nguồn trước khi chọn clip (tránh lẫn sản phẩm khác).
- **[VID-04]** KHÔNG dùng FFmpeg `deshake` (1-pass) cho footage iPhone có chủ thể di chuyển lớn: iPhone đã có chống rung quang học OIS (`jitter ~0.04`), chạy `deshake` sẽ nhầm chuyển động chủ thể thành rung máy làm nền giật 0→3→0 px từng frame.
- **[AUD-01]** `edge-tts`: chỉ truyền `--voice` + `--text` (bỏ `--pitch`/`--rate`), tăng tốc bằng FFmpeg `atempo=1.18`, cache từng câu + retry nghỉ `2–3s` để tránh `NoAudioReceived`.

<!-- Mẫu thêm mới: - **[MÃ-XX]** Luật hành động cụ thể (ngắn 1 dòng). -->
