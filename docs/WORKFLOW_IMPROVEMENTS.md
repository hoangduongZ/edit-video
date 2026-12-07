# Nhật Ký Cải Tiến Quy Trình (`WORKFLOW_IMPROVEMENTS.md`)

Tài liệu này theo dõi quá trình tiến hóa của quy trình dựng video trong `edit-video` và lưu danh sách các hạng mục cần tối ưu tiếp theo.

> **Thói quen cải tiến sau mỗi dự án (2 phút):** Sau khi xuất `output/final.mp4`, ghi nhanh 1 điểm làm tốt cần giữ và 1 điểm tốn thời gian cần tự động hóa vào mục Backlog bên dưới.

---

## 1. Lịch sử cải tiến đã áp dụng

| Ngày | Hạng mục cải tiến | Tác động thực tế |
| --- | --- | --- |
| 2026-12-07 | **Chuyển sang quy trình HyperFrames-First** | Review được trực tiếp hình + chuyển động + tiếng trên trình duyệt (`HyperFrames Studio`) thay vì chỉ soi ảnh tĩnh; sửa chữ/nhịp thấy ngay không cần render lại cả video. |
| 2026-12-07 | **Tách riêng 2 repo `edit-video` và `edit-video-toolchain`** | Repo `edit-video` gọn nhẹ (chỉ quản lý quy trình, script, share/sfx), dễ push lên GitHub; toàn bộ tool clone được quản lý riêng qua `tools.json` + `sync_tools.py`. |
| 2026-12-07 | **Chuẩn hóa dự án mẫu `quang-cao-dep-nesty`** | Có bộ mẫu hoàn chỉnh: footage SDR `bt709`, âm thanh trộn VO + BGM + SFX, thẻ tiêu đề HTML kéo thả được, phụ đề nhả chữ từng từ 26 cụm. |
| 2026-12-07 | **Bổ sung `docs/LESSONS_LEARNED.md`** | Chốt các bài học thực chiến (khóa video nền, không dùng PNG full-screen `pointer-events: none`, xử lý `edge-tts`, chuẩn hóa HDR→SDR) để không lặp lại lỗi cũ. |

---

## 2. Backlog cải tiến ưu tiên (Làm dần)

### Ưu tiên cao (Tiết kiệm nhiều thời gian nhất)
- [ ] **Tạo script khởi tạo nhanh project HyperFrames (`scripts/init_hf_tiktok.py`):** Tự động chuẩn hóa SDR, đọc `vo_timings.json`, sinh khung `hf_project/index.html` có sẵn track video nền đã khóa, thẻ tiêu đề HTML kéo thả được, phụ đề nhả chữ từng từ và nút CTA chuẩn vùng an toàn TikTok `9:16`.
- [ ] **Tách `index.html` thành các sub-composition (`compositions/`):** Tách riêng `scene-badges.html` và `scene-captions.html` để giữ `index.html` dưới 100 dòng, hết cảnh báo lint `composition_file_too_large` và dễ sửa từng phần.
- [ ] **Cài sẵn môi trường `VieNeu-TTS` `.venv` trong `../edit-video-toolchain/tools/vieneu-tts`:** Chủ động tạo giọng tiếng Việt 48 kHz offline siêu tự nhiên, không phụ thuộc rate-limit của `edge-tts` và hỗ trợ clone giọng thương hiệu.

### Ưu tiên trung bình (Nâng tầm chất lượng hình ảnh & âm thanh)
- [ ] **Kho nhạc nền (BGM) dùng chung trong `share/bgm/`:** Phân loại sẵn theo tâm trạng (`upbeat-vui-nhon/`, `review-nhe-nhang/`, `sale-gap/`) để không phải tổng hợp lại từng dự án.
- [ ] **Tích hợp chuyển cảnh mượt (`@hyperframes/shader-transitions`):** Dùng các transition đẹp (whip-pan, zoom blur, glitch) ngay trong HyperFrames cho các đoạn cắt cảnh TikTok.
- [ ] **Bộ preset thương hiệu (`share/templates/`):** Lưu sẵn 3–4 bảng màu & font chữ TikTok (Comic Vui Nhộn, Minimal Sạch Đẹp, Flash Sale Chốt Đơn) để đổi giao diện toàn video chỉ bằng đổi biến CSS `:root`.

---

## 3. Ghi chú Retrospective các dự án gần đây

### Dự án mẫu `quang-cao-dep-nesty` (2026-12-07)
- **Điểm làm tốt:** Chọn lọc footage chính xác qua contact sheet (loại sạch clip không liên quan); kịch bản vui nhộn khớp đúng USP Shopee; chuyển sang HTML kéo thả trực tiếp trong HyperFrames Studio rất tiện chỉnh sửa.
- **Điểm cần tối ưu tiếp:** Tách phần caption & badge ra sub-composition để giảm warning lint; bổ sung sẵn kho BGM upbeat thật vào `share/bgm/`.
