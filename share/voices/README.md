# Thư mục giọng mẫu dùng chung (`share/voices/`)

Đặt các file audio giọng mẫu (`.wav`, `.mp3`, `.flac`, `.m4a`) vào đây để tái sử dụng cho tính năng **Clone giọng** của **VieNeu-TTS** trên mọi dự án.

## Tiêu chuẩn clip giọng mẫu tốt
- **Thời lượng**: 3–8 giây (nói tự nhiên, liên tục, không quá ngắn dưới 2s và không cần dài quá 15s).
- **Chất lượng**: Thu rõ tiếng, ít vang, không có nhạc nền (VieNeu-TTS có tự động khử nhiễu nhẹ, có thể tắt bằng `--no-denoise` nếu clip đã thu phòng sạch).
- **Đặt tên**: Không dấu, không khoảng trắng, ví dụ: `giong_kenh_nam.wav`, `mc_nu_bac.wav`.

## Ví dụ sử dụng
```bash
python scripts/run_tts.py \
  --script "projects/$DU_AN/input/script.txt" \
  --ref-audio "share/voices/giong_kenh_nam.wav" \
  --out "projects/$DU_AN/work/voiceover.wav"
```
