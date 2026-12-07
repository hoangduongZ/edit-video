# Tự Học Edit Video Từ Con Số 0 (Thực Hành Trên HyperFrames)

Bộ tài liệu này viết riêng cho người mới chưa biết gì về edit video, bám sát **100% dự án mẫu thật** của bạn (`projects/quang-cao-dep-nesty/work/hf_project/`) để bạn **vừa đọc vừa bấm nghịch trực tiếp**.

## Cách học nhanh nhất (mỗi bài 10–15 phút)

1. Mở **HyperFrames Studio** của dự án mẫu:
   ```bash
   cd /Users/macbook/Documents/projects/MEDIA/edit-video/projects/quang-cao-dep-nesty/work/hf_project
   npx hyperframes preview --port 4321
   ```
   Sau đó mở trình duyệt tại `http://localhost:4321`.
2. Đọc lần lượt **3 bài trọng tâm** bên dưới — sau mỗi mục hãy làm ngay phần **🧪 Thử nghịch ngay**.
3. Nếu nghịch hỏng `index.html`, chỉ cần chạy lại 1 lệnh này để khôi phục nguyên trạng như mới:
   ```bash
   cd /Users/macbook/Documents/projects/MEDIA/edit-video
   python3 projects/quang-cao-dep-nesty/work/build_hf_pro.py
   ```

## Danh sách bài học

| Thứ tự | Tài liệu | Bạn sẽ nắm được gì? |
| --- | --- | --- |
| **Bài 1** | [01-tu-duy-va-thuat-ngu.md](01-tu-duy-va-thuat-ngu.md) | Hiểu sạch các từ dân edit hay nói: Footage, A-Roll, B-Roll, FPS, 9:16, Safe Zone, HDR/SDR, Hook, USP, CTA. |
| **Bài 2** | [02-timeline-va-am-thanh.md](02-timeline-va-am-thanh.md) | Đọc hiểu 8 track trên Timeline chuẩn Senior (`V1`–`V5` hình ảnh & chữ, `A1`–`A3` giọng đọc, SFX, nhạc nền) và bí quyết cắt nhịp giữ người xem. |
| **Bài 3** | [03-nghich-hyperframes.md](03-nghich-hyperframes.md) | Hiểu cấu trúc `index.html` trong HyperFrames + **6 bài tập tự sửa tay** (đổi chữ, đổi màu, đổi tốc độ nhảy chữ, đổi thời lượng clip, chỉnh mũi tên, xuất video). |

> **Mẹo học với AI:** Khi đọc tới chỗ nào khó hiểu hoặc muốn thử một hiệu ứng mới, cứ copy đúng đoạn đó nhắn lại cho AI giải thích hoặc làm mẫu trực tiếp trên dự án!
