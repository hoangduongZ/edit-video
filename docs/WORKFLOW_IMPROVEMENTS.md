# Workflow Improvements (Chỉ đọc/cập nhật khi tối ưu quy trình)

## Đã áp dụng
- HyperFrames-First: dựng, kiểm tra (`check`), review live (`preview`), xuất (`render`) ngay trong HyperFrames.
- Tách 2 repo: `edit-video` (dự án/quy trình) + `edit-video-toolchain` (tools clone).
- Timeline chuẩn Senior (`projects/quang-cao-dep-nesty/`): tách từng clip SDR `V1` + tách 3 stem âm thanh `A1/A2/A3` + HTML kéo thả.

## Backlog ưu tiên
- [ ] `P0` Tạo `scripts/init_hf_tiktok.py` sinh khung HyperFrames `9:16` (V1 clip rời SDR + V4 HTML + V5 caption từng từ + A1/A2/A3) trong 1 lệnh.
- [ ] `P0` Tách `index.html` sang `compositions/` (`badges.html`, `captions.html`) để hết warning lint `composition_file_too_large`.
- [ ] `P1` Cài `../edit-video-toolchain/tools/vieneu-tts/.venv` dùng TTS tiếng Việt 48 kHz offline.
- [ ] `P1` Tạo kho `share/bgm/` (upbeat, review, sale) + rà soát bản quyền `share/sfx/` trước khi publish CLI.
- [ ] `P2` Thêm `@hyperframes/shader-transitions` và bộ CSS theme preset trong `share/templates/`.

<!-- Sau mỗi dự án: thêm 1 dòng [ ] vào Backlog nếu thấy bước nào tốn thời gian. -->
