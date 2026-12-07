# Bài 3: Hiểu HyperFrames & 6 Bài Tập Nghịch Trực Tiếp

HyperFrames thực chất chỉ là **1 trang web HTML (`index.html`) biến thành video**. Bạn không cần biết lập trình sâu — chỉ cần biết **3 khái niệm nhỏ** trong file `projects/quang-cao-dep-nesty/work/hf_project/index.html` là tự sửa được hầu hết mọi thứ!

---

## 1. Chỉ cần nhớ 3 thứ trong `index.html`

### (1) Mỗi thứ xuất hiện trên video là 1 thẻ HTML có 3 thông số thời gian
Ví dụ thẻ tiêu đề Hook đầu video:
```html
<div id="v4-hook-1" class="clip drag-badge pos-hook-1 badge-hook-1"
     data-start="0.000" data-duration="3.306" data-track-index="2">
  <div class="inner">LƯỜI BUỘC DÂY GIÀY?</div>
</div>
```
- `data-start="0.000"`: Bắt đầu hiện ở giây thứ `0`.
- `data-duration="3.306"`: Hiện trong `3.306` giây rồi tự biến mất.
- `data-track-index="2"`: Nằm ở Track số 2 trên Timeline.

### (2) Màu sắc, cỡ chữ, vị trí nằm ở phần `<style>` (CSS)
- `top: 180px; left: 48px;` → Cách mép trên `180px`, mép trái `48px`.
- `background: #FFE600; color: #111;` → Nền vàng, chữ đen.
- `font-size: 48px;` → Cỡ chữ.
- `pointer-events: none;` → **Khóa chuột** (dùng cho video nền `.bg-video` và `.scrim` để không kéo nhầm). Những thẻ muốn kéo thả được trên Studio thì **không** ghi dòng này.

### (3) Chuyển động nằm ở phần `<script>` (GSAP)
Ví dụ hiệu ứng trượt từ trái sang cho thẻ Hook:
```js
tl.fromTo("#v4-hook-1 .inner",
  { x: -700, opacity: 0 },                      // Trạng thái lúc bắt đầu (nằm ngoài mép trái, ẩn)
  { x: 0, opacity: 1, duration: 0.22 },         // Trạng thái sau 0.22 giây (về đúng chỗ, hiện rõ)
  0.000                                         // Chạy đúng tại giây 0.000
);
```

---

## 2. 6 Bài Tập Thực Hành Trực Tiếp (Làm từ dễ đến khó)

> **Nhớ:** Mọi thay đổi lưu trong `index.html` đều tự hiện ngay trên `http://localhost:4321`. Nếu làm hỏng, chạy lại `python3 projects/quang-cao-dep-nesty/work/build_hf_pro.py` là về nguyên bản ngay!

### 🧪 Bài tập 1 — Kéo thả trực tiếp trên Studio (Không cần đụng code)
1. Kéo thanh thời gian tới `00:01`.
2. Bấm chuột thẳng vào thẻ vàng **`LƯỜI BUỘC DÂY GIÀY?`** trên khung video, kéo dịch sang phải hoặc xuống thấp hơn một chút.
3. Thử bấm vào video nền xung quanh → bạn sẽ thấy **không bị kéo nhầm video nền** vì `.bg-video` đã được khóa.

### 🧪 Bài tập 2 — Đổi nội dung chữ của thẻ tiêu đề
1. Mở `projects/quang-cao-dep-nesty/work/hf_project/index.html`.
2. Tìm dòng `LƯỜI BUỘC DÂY GIÀY?`, sửa thành `CHÁN BUỘC DÂY GIÀY?` rồi bấm Lưu (`Cmd+S`).
3. Quay lại trình duyệt `http://localhost:4321` → chữ đổi ngay lập tức!

### 🧪 Bài tập 3 — Đổi màu sắc thương hiệu
1. Trong `<style>` của `index.html`, tìm `.badge-hook-2 .inner` (đang là `background: #FF3B7F;` — màu hồng).
2. Đổi `#FF3B7F` thành `#00C853` (xanh lá) hoặc `#FF6D00` (cam nổi), lưu lại và xem trên Studio.

### 🧪 Bài tập 4 — Chỉnh cỡ chữ phụ đề to/nhỏ
1. Trong `<style>`, tìm `.word { font-size: 56px; ... }`.
2. Thử đổi `56px` thành `68px` (to hơn) hoặc `44px` (nhỏ hơn), lưu lại và kéo timeline qua giây `00:05` xem bố cục chữ có bị tràn sang mép phải không.

### 🧪 Bài tập 5 — Thay đổi tốc độ nhún của mũi tên CTA
1. Kéo timeline tới `00:31` để nhìn thấy mũi tên hồng chỉ góc trái.
2. Tìm dòng `tl.fromTo("#v4-cta-arrow .inner", ... duration: 0.22, yoyo: true, repeat: 21 ...)`.
3. Đổi `duration: 0.22` thành `0.12` (nhún siêu nhanh) hoặc `0.40` (nhún chậm nhẹ), bấm Play xem cảm giác nhịp thay đổi thế nào.

### 🧪 Bài tập 6 — Tự xuất video thành phẩm (Publish)
Khi bạn đã chỉnh ưng ý trên Studio, chạy đúng 1 lệnh sau để xuất ra file MP4 hoàn chỉnh:
```bash
cd /Users/macbook/Documents/projects/MEDIA/edit-video/projects/quang-cao-dep-nesty/work/hf_project
npx hyperframes render --output "../../output/final.mp4"
```
Mở file `projects/quang-cao-dep-nesty/output/final.mp4` lên xem thành quả đầu tiên tự tay mình chỉnh!

---

## 3. Khi làm việc với AI, bạn chỉ cần nói yêu cầu như thế nào?
Bạn không cần nhớ code — sau khi hiểu 3 bài trên, bạn chỉ cần nói ngắn gọn bằng ngôn ngữ edit là AI hiểu chính xác 100%, ví dụ:
- *"Rút ngắn clip `V1 05` đi 0.8 giây cho nhanh nhịp hơn."*
- *"Đổi màu thẻ `V4 Usp Stickers` sang vàng, chữ đen."*
- *"Giảm nhạc nền `A3 Bgm` nhỏ thêm chút để giọng `A1` rõ hơn."*
- *"Tăng cỡ chữ phụ đề `V5` lên `62px` và nâng cao thêm `50px`."*
