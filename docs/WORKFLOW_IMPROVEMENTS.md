# Workflow Improvements (Chỉ đọc/cập nhật khi tối ưu quy trình)

## Đã áp dụng
- HyperFrames-First: dựng, kiểm tra (`check`), review live (`preview`), xuất (`render`) ngay trong HyperFrames.
- Tách 2 repo: `edit-video` (dự án/quy trình) + `edit-video-toolchain` (tools clone).
- Timeline chuẩn Senior (`projects/quang-cao-dep-nesty/`): tách từng clip SDR `V1` + tách 3 stem âm thanh `A1/A2/A3` + HTML kéo thả.
- Pipeline Clean Luxury Cinema (`projects/hotboyminhkhoi/`): VieNeu-TTS 48 kHz offline + đồng bộ màu Kodak 2383 toàn phim + tách chủ thể RVM (chữ 3D sau người & Color Spotlight) + danh thiếp VIP 6.5s đồng bộ bảng màu + kiểm chứng MP4 parity 1:1.

## Backlog ưu tiên
- [ ] `P0` Tạo `scripts/init_hf_tiktok.py` sinh khung HyperFrames `9:16` (V1 clip rời SDR + V4 HTML + V5 caption từng từ lower-third + A1/A2/A3 tự sync vào `assets/audio/`) trong 1 lệnh.
- [ ] `P0` Tách `index.html` sang `compositions/` (`badges.html`, `captions.html`, `vip_outro.html`) để hết warning lint `composition_file_too_large`.
- [ ] `P1` Đóng gói template danh thiếp VIP & bộ CSS theme preset (Obsidian × Champagne Gold, Clean Editorial…) vào `share/templates/` dùng biến CSS đổi màu nhanh theo thương hiệu.
- [ ] `P1` Tạo kho `share/bgm/` (upbeat, review, sale, luxury) + rà soát bản quyền `share/sfx/` trước khi publish CLI.
- [ ] `P2` Thêm script kiểm tra tự động `scripts/verify_render.py` (`ffprobe` + trích khung hình đầu/giữa/cuối từ `output/final.mp4` kèm contact-sheet + kiểm tra dấu tiếng Việt).
- [ ] `P2` Thêm `@hyperframes/shader-transitions` vào thư viện chuyển cảnh dùng chung.

<!-- Sau mỗi dự án: thêm 1 dòng [ ] vào Backlog nếu thấy bước nào tốn thời gian. -->
