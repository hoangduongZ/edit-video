# Thư viện SFX & BGM dùng chung (`projects/share/sfx/`)

Tài liệu danh mục **39 file âm thanh** hiện có trong `projects/share/sfx/` (không sửa hay đổi tên file gốc). `scripts/auto_sfx.py` hỗ trợ gọi theo **tên gốc (không đuôi)** hoặc **alias ngắn**, đồng thời hỗ trợ cắt đoạn (`"start"`, `"duration"`) cho các file dài.

---

## 1. Chuyển cảnh & Cú nhấn mạnh (Transitions / Impacts / Cinematic)
| Alias (`auto_sfx.py`) | File gốc | Thời lượng | Ngữ cảnh sử dụng |
| --- | --- | --- | --- |
| `cinematic_whoosh` | `05_Cinematic_Whoosh_Impact.wav` | 1.00s | Chuyển cảnh mạnh, mở đầu ấn tượng, sang phần giải pháp |
| `whoosh_01` | `whoosh 01.aac` | 0.98s | Chuyển cảnh mượt, lướt B-roll / lướt chữ |
| `whoosh` | `whoosh.wav` | 0.42s | Chuyển cảnh nhanh, nhịp gọn |
| `whoosh_deep` | `whoosh_deep.wav` | 0.52s | Chuyển chương / chuyển sang cảnh tối, cảnh cảnh báo |
| `swoosh_out` | `swoosh_out.wav` | 0.34s | Thu cảnh, đóng thẻ, chuyển sang outro |
| `bass_drop` | `07_Deep_Bass_Drop.wav` | 1.30s | Cú nhấn trầm cực mạnh, hook gây sốc / sự thật bất ngờ |
| `tonal_hit` | `01_Resonant_Tonal_Hit.wav` | 1.54s | Nhấn tiêu đề chính, mở chương có chiều sâu |
| `impact` | `impact.wav` | 0.72s | Hook mở đầu ngắn gọn |
| `punch` | `punch.aac` | 0.93s | Cú đấm nhấn mạnh từ khóa gắt / đánh thẳng nỗi đau |
| `static_hit` | `06_Sharp_Static_Hit.wav` | 0.45s | Cắt cảnh gắt kiểu kỹ thuật số / chuyển ý đột ngột |
| `glitch` | `03_Digital_Glitch_Burst.wav` | 0.70s | Lỗi, sai lầm công nghệ, hiệu ứng nhiễu chữ |
| `riser` | `riser.wav` | 1.15s | Tạo hồi hộp ngắn trước khi tiết lộ sản phẩm/kết quả |
| `riser_real` | `Riser - Sound Effect (Free).mp3` | 5.39s | Tạo cao trào dài (nên cắt `duration: 2.0–3.5s`) |

## 2. Đúng / Sai, Cảnh báo, Cảm xúc & Hài hước (Reactions / Alerts)
| Alias (`auto_sfx.py`) | File gốc | Thời lượng | Ngữ cảnh sử dụng |
| --- | --- | --- | --- |
| `correct` | `correct.aac` | 0.87s | Xác nhận đúng, giải pháp chuẩn, dấu tích xanh ✓ |
| `wrong` | `wrong.aac` | 1.81s | Chỉ ra sai lầm phổ biến, dấu X đỏ ✗ |
| `error` | `error.aac` | 1.42s | Cảnh báo lỗi, thói quen sai hại sức khỏe |
| `right_wrong_pack` | `Correct and Incorrect sound effect - right or wrong - YouTube.mp3` | 9.61s | Clip gộp đúng/sai *(cần truyền `start`/`duration` nếu dùng)* |
| `shocked` | `Shocked sound effect.mp3` | 1.35s | Bất ngờ, tiết lộ sự thật gây sốc / plot twist |
| `oof` | `oof.aac` | 0.77s | Phản ứng đau / hụt hẫng / lỗi nhỏ mang sắc thái gần gũi |
| `dizzy` | `Sound Effects - Cartoon Dizzy - YouTube.mp3` | 4.27s | Hoa mắt, chóng mặt, căng thẳng đầu óc, thiếu ngủ *(nên cắt `1.5–2.5s`)* |
| `wobble` | `08_Cartoon_Wobble_Bounce.wav` | 1.71s | Hiệu ứng nhún vui mắt, meme, tạo nét sinh động |
| `glass_break` | `broken Mirror Effect for video #short #saarvendra #effects #ytshorts.mp3` | 8.87s | Phá vỡ định kiến / cú sốc vỡ òa *(nên cắt `1.5–2.0s`)* |
| `siren` | `Ambulance Siren Sound - YouTube.mp3` | 84.10s | Cảnh báo khẩn cấp / sức khỏe báo động *(BẮT BUỘC cắt `duration: 1.5–2.5s`)* |
| `cicadas` | `Anime Cicadas chirping satisfying sound effect.mp3` | 19.64s | Không khí đêm hè tĩnh lặng / khoảng lặng gượng *(BẮT BUỘC cắt `duration: 2.0–4.0s`)* |

## 3. Điểm nhấn, Hiện chữ, UI, Tiền bạc & Tích cực (Pops / Chimes / UI / CTA)
| Alias (`auto_sfx.py`) | File gốc | Thời lượng | Ngữ cảnh sử dụng |
| --- | --- | --- | --- |
| `ding_real` | `Ding Sound Effect.mp3` | 1.02s | Điểm nhấn quan trọng, ý tưởng hay, sản phẩm xuất hiện |
| `ding` | `ding.wav` | 0.95s | Chuông sáng gọn nhấn thông tin |
| `chime_sting` | `02_Metallic_Chime_Sting.wav` | 0.81s | Nhấn kim loại sắc nét, hiện thông số / chứng nhận GMP |
| `iphone_ding` | `IPHONE NOTIFICATION SOUND EFFECT (PING-DING).mp3` | 4.50s | Nhắc nhở, thông báo tin nhắn / lưu ý quan trọng *(nên cắt `1.5s`)* |
| `twinkle` | `Twinkle - Sound Effect (1).mp3` | 1.81s | Tỏa sáng, thành quả tốt đẹp, giấc ngủ ngon, CTA kết |
| `sparkle` | `sparkle.wav` | 0.78s | Lấp lánh nhẹ, chốt công dụng tích cực |
| `money` | `money sound.aac` | 2.09s | Giá hời, ưu đãi, săn deal, tiết kiệm chi phí, giỏ hàng |
| `pop_cartoon` | `pop cartoon.aac` | 1.46s | Hiện icon/sticker/thẻ thông tin kiểu vui mắt |
| `cute_pop` | `Cute Pop Sound Effects (1).mp3` | 6.69s | Chuỗi pop dễ thương *(cần cắt `duration: 0.6–1.2s`)* |
| `pop` | `pop.wav` | 0.14s | Pop ngắn cực gọn cho danh sách 1-2-3, con số |
| `pop_soft` | `pop_soft.wav` | 0.13s | Pop êm cho câu hỏi, liệt kê nhanh |
| `mouse_click` | `mouse click.aac` | 1.14s | Bấm nút, bấm giỏ hàng, thao tác trên màn hình |
| `click` | `click.wav` | 0.06s | Click siêu gọn cho UI / chuyển số |
| `ticks` | `04_Rapid_Electronic_Ticks.wav` | 0.87s | Đếm ngược, tốc độ, đồng hồ / dữ liệu chạy |

## 4. Nhạc nền (BGM) đang nằm trong `sfx/`
| Alias (`auto_sfx.py`) | File gốc | Thời lượng | Mô tả |
| --- | --- | --- | --- |
| `bgm_piano` | `snaptt.me-90838386.mp3` | 60.00s | **Nhạc nền Piano + Strings cảm xúc, nhẹ nhàng** — rất hợp làm BGM cho video sức khỏe, chia sẻ kiến thức, chăm sóc giấc ngủ *(nên đặt âm lượng thấp ~`0.10–0.16` khi mix dưới giọng đọc)*. |
