# Theme — Modern Technical Education (slide nền tối)

Slide luôn nền tối (người học yêu cầu). Bảng màu gốc từ góp ý: deep navy #14243A, blue #3478F6, teal #19A88A, light gray #F3F5F8.
Trên nền navy, blue/teal gốc hơi tối cho chữ nhỏ → dùng biến thể sáng cho chữ, bản gốc cho khối màu.

| Token | Màu | Dùng cho |
|---|---|---|
| `--deck` | #0B1422 | nền ngoài slide |
| `--bg` | #14243A | nền slide (deep navy) |
| `--panel` | #1B3050 | thẻ, ô, bảng |
| `--line` | #2B4568 | viền, kẻ bảng |
| `--ink` | #F3F5F8 | chữ chính (light gray) |
| `--mute` | #A9B8CC | chữ phụ, caption |
| `--blue` / `--blue-ink` | #3478F6 / #7FAAF9 | màu nhấn chính / chữ nhấn |
| `--teal` / `--teal-ink` | #19A88A / #4FD1B2 | "đúng", "có cache", kết quả tốt |
| `--warn` | #F5A524 | lưu ý, giả thuyết |
| `--red` | #F06A6A | sai lầm, "không cache", bottleneck |

Quy tắc: tối đa 2 màu nhấn trên 1 slide (thường blue + teal hoặc blue + red). Màu mang nghĩa cố định xuyên suốt khóa học:
teal = có cache / tốt · red = không cache / vấn đề · blue = khái niệm chính · warn = giả thuyết / cẩn thận.
