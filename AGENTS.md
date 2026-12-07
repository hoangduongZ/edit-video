# Quy trình Tạo & Edit Video Chuẩn (HyperFrames-First)

Tài liệu này quy định cấu trúc thư mục và quy trình chuẩn để AI Agent dựng, **review trực tiếp trên HyperFrames Studio** và **publish/render thành phẩm** tại `output/final.mp4`.

---

## 1. Công cụ dùng chung (`../edit-video-toolchain`)

Repo này **chuyên dùng để dựng dự án video và không chứa mã nguồn tool**. Toàn bộ công cụ mã nguồn mở được quản lý tách biệt ở repo cạnh bên `../edit-video-toolchain/tools/` (có thể ghi đè đường dẫn qua biến môi trường `VIDEO_TOOLS_DIR`).

Đặt biến môi trường thuận tiện khi chạy lệnh:
```bash
export VIDEO_TOOLS_DIR="../edit-video-toolchain/tools"
export DU_AN="ten-du-an"
```

| Công cụ | Vị trí / Cách chạy | Vai trò |
| --- | --- | --- |
| **HyperFrames** | `npx hyperframes` *(hoặc `$VIDEO_TOOLS_DIR/hyperframes`)* | **Công cụ dựng, review live (Studio) và publish/render video chính** bằng HTML/CSS/JS + GSAP. |
| **FFmpeg** | `ffmpeg` *(hoặc `$VIDEO_TOOLS_DIR/FFmpeg`)* | Chuẩn hóa footage (đặc biệt iPhone HDR → SDR `yuv420p`), cắt clip, tách/trộn audio. |
| **VieNeu-TTS** | `python3 scripts/run_tts.py` *(dùng `$VIDEO_TOOLS_DIR/vieneu-tts`)* | TTS tiếng Việt 48 kHz, 25 giọng dựng sẵn, clone giọng tức thì, lồng tiếng theo `.srt`. |
| **edge-tts / Piper** | `edge-tts` / `$VIDEO_TOOLS_DIR/piper` | TTS dự phòng siêu nhanh / đa ngôn ngữ khi chưa cài `.venv` của VieNeu-TTS. |
| **Whisper** | `whisper` *(hoặc `$VIDEO_TOOLS_DIR/whisper`)* | Nhận diện giọng nói (Speech-to-Text), xuất phụ đề `.srt` / `.vtt` / `.json`. |
| **yt-dlp** | `yt-dlp` *(hoặc `$VIDEO_TOOLS_DIR/yt-dlp`)* | Tải video/audio mẫu từ YouTube, TikTok vào `projects/$DU_AN/template/`. |
| **RobustVideoMatting** | `$VIDEO_TOOLS_DIR/RobustVideoMatting/run_rvm.py` | Tách nền / xoá phông chủ thể người bằng AI local. |
| **Remotion** | `$VIDEO_TOOLS_DIR/remotion` | Dự phòng khi dự án yêu cầu React/TypeScript hoặc batch render phức tạp. |

> **Nguyên tắc:** Không đặt tool vào `edit-video/` và không sửa trực tiếp mã nguồn upstream trong `../edit-video-toolchain/tools/`.

---

## 2. Cấu trúc thư mục làm việc

```text
MEDIA/
├── edit-video-toolchain/           # Repo riêng chứa các tool mã nguồn mở được clone về
│   ├── tools.json
│   ├── scripts/sync_tools.py
│   └── tools/                      # FFmpeg, hyperframes, remotion, vieneu-tts, ...
└── edit-video/                     # Repo này — chuyên quản lý & dựng dự án video
    ├── AGENTS.md                   # Quy trình chuẩn (file này)
    ├── scripts/                    # Wrapper của dự án (run_tts.py, auto_sfx.py, ...)
    ├── share/                      # BGM, SFX, font, logo, watermark, voice mẫu dùng chung
    └── projects/
        └── <ten-du-an>/            # Toàn bộ nguyên liệu và kết quả của một dự án
            ├── input/              # Kịch bản, footage gốc, ảnh gốc, ghi chú yêu cầu
            ├── template/           # Video mẫu và tài liệu tham chiếu riêng của dự án
            ├── work/
            │   ├── hf_project/     # Project HyperFrames (index.html, compositions/, assets/)
            │   ├── vo_segs/        # Các đoạn voiceover & vo_timings.json
            │   └── mixed_audio.wav # Audio đã trộn (Voiceover + BGM + SFX)
            ├── review/             # (Tùy chọn) Snapshot kiểm tra từ `hyperframes snapshot`
            └── output/
                └── final.mp4       # Video thành phẩm cuối cùng xuất từ HyperFrames
```

- Tạo một thư mục `projects/<ten-du-an>/` cho mỗi dự án (không dấu, không khoảng trắng, ví dụ `projects/quang-cao-dep-nesty/`).
- Giữ nguyên file gốc trong `input/`, `template/` và `share/`. Toàn bộ file sinh ra đặt trong `work/`, bản xuất cuối đặt tại `output/final.mp4`.

---

## 3. Quy trình tạo, review & publish video chuẩn (5 giai đoạn)

### Giai đoạn 1: Chuẩn bị dự án & Chọn footage (`input/`)
1. Tạo cấu trúc thư mục dự án:
   ```bash
   mkdir -p "projects/$DU_AN"/{input,template,work,review,output}
   ```
2. Đưa kịch bản, footage, hình ảnh vào `projects/$DU_AN/input/`. Nếu có link video mẫu, tải vào `template/` bằng `yt-dlp`:
   ```bash
   yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "projects/$DU_AN/template/%(title)s.%(ext)s" "<URL>"
   ```
3. Kiểm tra nhanh nguyên liệu (tỷ lệ `9:16` hay `16:9`, thời lượng, độ phân giải, chọn lọc đúng các cảnh cần dùng).

### Giai đoạn 2: Xử lý âm thanh & Mốc thời gian (`work/`)
1. **Tạo giọng đọc (Voiceover):**
   - Ưu tiên `VieNeu-TTS` qua `scripts/run_tts.py` (tự động trỏ sang `../edit-video-toolchain/tools/vieneu-tts`):
     ```bash
     python3 scripts/run_tts.py --script "projects/$DU_AN/input/script.txt" --voice "Hải Đăng" --out "projects/$DU_AN/work/voiceover.wav"
     ```
   - Hoặc tạo từng câu bằng `edge-tts` / `Whisper` để lấy mốc thời gian chính xác lưu vào `projects/$DU_AN/work/vo_timings.json` và `voiceover.srt`.
2. **Trộn BGM + SFX (`scripts/auto_sfx.py`):**
   - Trộn giọng đọc + nhạc nền (âm lượng nhẹ ~`0.12–0.16` dưới giọng) + hiệu ứng SFX từ `share/sfx/` (xem danh mục trong `share/sfx/CATALOG.md`) thành `projects/$DU_AN/work/mixed_audio.wav`.

### Tách nền / Xoá phông chủ thể (nếu cần — `RobustVideoMatting`)
```bash
"$VIDEO_TOOLS_DIR/RobustVideoMatting/.venv/bin/python" "$VIDEO_TOOLS_DIR/RobustVideoMatting/run_rvm.py" \
  --variant resnet50 --downsample-ratio 0.35 \
  --input-source "projects/$DU_AN/input/source.mp4" \
  --output-foreground "projects/$DU_AN/work/fgr.mp4" \
  --output-alpha "projects/$DU_AN/work/alpha.mp4" \
  --output-video-mbps 20
```
*(Nếu quay phông xanh, chạy `despill=type=green:mix=0.5:expand=0` trước khi `alphamerge`).*

### Giai đoạn 3: Chuẩn hóa footage & Dựng trực tiếp trên HyperFrames (`work/hf_project/`)
1. **Khởi tạo project HyperFrames:**
   ```bash
   npx hyperframes init "projects/$DU_AN/work/hf_project" --skip-skills --skill=hyperframes
   ```
2. **Chuẩn hóa footage sang SDR (`yuv420p`) trước khi nạp vào `hf_project/assets/`:**
   - Với footage quay từ iPhone (thường là HEVC HDR), luôn chuẩn hóa sang `1080×1920` (hoặc `1920×1080`), `30 fps`, `yuv420p` khi cắt clip/tạo base video để **màu sắc trong HyperFrames Studio khớp 100% với file xuất ra**.
   - Đưa `mixed_audio.wav` và các asset cần dùng vào `projects/$DU_AN/work/hf_project/assets/`.
3. **Dựng composition có thể chỉnh sửa được trong `hf_project/index.html` (và `compositions/`):**
   - Chia track rõ ràng: Video footage (`track 0`), Thẻ tiêu đề / Badge / CTA (`track 1`, `data-track-kind="graphics"`), Phụ đề nhả chữ từng từ bằng GSAP (`track 2`, `data-track-kind="captions"`), Âm thanh (`track 3`, `<audio id="main-audio">`).
   - **Luôn dựng tiêu đề, badge, CTA và phụ đề bằng HTML/CSS thuần đúng kích thước nội dung (`width: max-content`, KHÔNG dùng ảnh PNG full-screen `1080×1920` và KHÔNG đặt `pointer-events: none`)** để người dùng có thể bấm chọn, kéo di chuyển và sửa chữ trực tiếp trên canvas của HyperFrames Studio.
   - Đảm bảo vùng an toàn TikTok `9:16`: chữ & phụ đề không bị nút tương tác bên phải hoặc mô tả phía dưới che khuất.

### Giai đoạn 4: Kiểm tra tự động & Review trực tiếp trên HyperFrames Studio
**Bắt buộc thực hiện trước khi publish ra `output/final.mp4`:**
1. **Chạy kiểm tra tự động:**
   ```bash
   cd "projects/$DU_AN/work/hf_project"
   npx hyperframes check --json
   ```
   Kiểm tra và xử lý hết lỗi (`errorCount: 0`), rà soát cảnh báo về độ tương phản chữ, thời lượng đọc chữ và che mặt chủ thể.
2. **Mở HyperFrames Studio để review trực tiếp (có hình, chuyển động & âm thanh):**
   ```bash
   cd "projects/$DU_AN/work/hf_project"
   npx hyperframes preview --port 4321
   ```
   - Người dùng bấm Play / tua trực tiếp trên trình duyệt tại `http://localhost:4321`.
   - Kiểm tra: nhịp cắt cảnh, khớp giọng với phụ đề nhả chữ từng từ, bố cục Safe Zone, thẩm mỹ màu sắc & chuyển động.
   - Mọi chỉnh sửa trên `index.html` / `compositions/` tự động reload ngay trong Studio (không cần render lại cả video để xem thử).

### Giai đoạn 5: Publish / Render thành phẩm (`output/final.mp4`)
Sau khi người dùng duyệt bản preview trên HyperFrames Studio, xuất thẳng thành phẩm chuẩn `H.264 / AAC / +faststart` ra `output/final.mp4`:
```bash
cd "projects/$DU_AN/work/hf_project"
npx hyperframes render --output "../../output/final.mp4"
```
*(Nếu cần chuẩn hóa thêm `+faststart` hoặc kiểm tra stream sau render, xác minh nhanh bằng `ffprobe` trên `projects/$DU_AN/output/final.mp4`).*

---

## 4. Checklist nghiệm thu trước khi bàn giao
- [ ] `npx hyperframes check` đạt `0 error` và người dùng đã duyệt bản preview trực tiếp trên **HyperFrames Studio**.
- [ ] Video thành phẩm nằm đúng tại `projects/<ten-du-an>/output/final.mp4`, phát mượt, đúng màu SDR và khớp khung hình với bản Studio.
- [ ] Âm thanh rõ ràng, cân bằng giữa giọng đọc, nhạc nền và SFX (`share/sfx/`).
- [ ] Không chỉnh sửa hay làm hỏng file gốc trong `input/`, `template/`, `share/` và `../edit-video-toolchain/tools/`.

---

## 5. Phòng tránh lỗi cũ & Cải tiến quy trình liên tục (`docs/`)
- **Trước khi dựng dự án mới:** Đọc [docs/LESSONS_LEARNED.md](docs/LESSONS_LEARNED.md) để tránh lặp lại các lỗi kỹ thuật đã từng gặp (HyperFrames Studio, HDR→SDR, đồng bộ `xfade`, `edge-tts`, phụ đề nhả chữ từng từ).
- **Khi gặp lỗi mới hoặc tìm ra cách làm tốt hơn:**
  - Ghi bổ sung lỗi + cách phòng tránh vào [docs/LESSONS_LEARNED.md](docs/LESSONS_LEARNED.md).
  - Cập nhật lịch sử cải tiến / ý tưởng tối ưu tiếp theo vào [docs/WORKFLOW_IMPROVEMENTS.md](docs/WORKFLOW_IMPROVEMENTS.md).
- **Dự án mẫu tham chiếu chuẩn:** `projects/quang-cao-dep-nesty/` (có đủ `work/hf_project/`, `work/build_hf.py`, `work/mixed_audio.wav` và `output/final.mp4`).
