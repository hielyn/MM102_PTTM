# WORKLOG – MM102_PTTM

## 2026-11-18
**Đã làm**
- Sửa lỗi `max_scrolls` của Threads (đọc từ yaml thành chuỗi → dùng `int(cfg["max_scrolls"])`), chạy xong Threads
- Chạy `count_raw.py`: **CHỐT THU THẬP – Bước 1 hoàn tất**
- Viết `src/storage/merge_raw.py` (hợp nhất lược đồ) và `mongo_loader.py` (tùy chọn)

**Số liệu thu thập (count_raw.py)**
| Nền tảng | File | Bình luận | Ghi chú |
|---|---|---|---|
| YouTube | 177 | 9.816 | 13 từ khóa |
| TikTok | 83 | 8.396 | 100% từ API (không dùng DOM); 6 từ khóa |
| Threads | 62 | 1.212 | mẫu URL thủ công |
| Facebook | 58 | 1.154 | mẫu URL thủ công; không có thời gian/likes |
| **TỔNG** | 380 | **20.578** | |

**Quan sát**
- YouTube: chỉ 177 video có bình luận lấy được trên 650 video tìm thấy (nhiều video tắt bình luận/trùng giữa các từ khóa)
- Từ khóa YouTube lệch nhiều: "độn cằm" 16, "biến chứng phẫu thuật thẩm mỹ" 64, "review nâng mũi" 73 so với "phẫu thuật thẩm mỹ" 2.691. Cột `keyword` là từ khóa tìm thấy video **đầu tiên** (video trùng bị bỏ qua) → không dùng làm tỷ lệ chủ đề; chủ đề sẽ lấy từ BERTopic
- Số "84" của TikTok trước đó gồm cả thư mục `_debug`; số file đúng là 83

**Vướng mắc**
- Không có

**Việc tiếp theo**
1. Chạy `python src/storage/merge_raw.py`, ghi lại bảng thống kê (trùng nội dung %, độ dài median, khoảng thời gian)
2. (Tùy chọn) cài MongoDB và chạy `src/storage/mongo_loader.py`
3. Bước 3: tiền xử lý (làm sạch, lọc spam, chuẩn hóa slang, tách từ)

## 2026-11-10
**Đã làm**
- Viết `facebook_playwright.py` (đọc URL từ `configs/fb_urls.txt`), chọn tay bài Facebook công khai, chạy xong
- Viết `threads_playwright.py` và `src/utils/count_raw.py` (chưa chạy)

**Số liệu Facebook**
- **1.154 bình luận** sau lượt chạy lại (lượt đầu: 31 file, 437 bình luận)
- Số file bài viết hiện tại: **(điền)** – lấy bằng `ls data/raw/facebook/*.jsonl | wc -l`
- Không có trường thời gian và lượt thích (script chưa lấy được)

**Vướng mắc**
- (điền nếu có: bài 0 bình luận, yêu cầu xác minh, selector phải sửa)

**Việc tiếp theo**
1. Threads: lập `configs/threads_urls.txt` (15–30 bài), chạy `--n 1` rồi chạy đủ
2. Chạy `python src/utils/count_raw.py`, điền số liệu YouTube, tỷ lệ api/dom của TikTok, tổng
3. Bước 2: hợp nhất lược đồ + lưu MongoDB/PySpark

## 2026-11-06
**Đã làm**
- Rà soát và viết lại `src/scraping/tiktok_playwright.py`: thêm `open_comments` (mở + chờ khung bình luận), `scroll_comments` (cuộn đúng thẻ cuộn), `handle_blockers` (CAPTCHA/popup), dict `SEL`, dự phòng đọc DOM, ảnh debug
- Chạy scraper TikTok thành công

**Số liệu TikTok**
- `data/raw/tiktok`: 84 mục (có thể gồm cả thư mục `_debug`, nên số file video có thể là 83–84)
- **8.396 bình luận** (tổng số dòng trong các file `.jsonl`)
- Chưa thống kê tỷ lệ nguồn `api` vs `dom`: kiểm tra bằng `grep -h '"source": "dom"' data/raw/tiktok/*.jsonl | wc -l`

**Vướng mắc**
- (điền nếu có: video 0 bình luận, CAPTCHA, selector phải sửa)

**Việc tiếp theo**
1. Điền số liệu YouTube còn trống (ngày 2026-10-29)
2. Xem 5–10 dòng mẫu TikTok, kiểm tra độ liên quan theo cột `keyword`
3. Facebook groups (lấy mẫu nhỏ, hoặc bỏ qua nếu bị chặn) → Threads
4. Sau đó: lưu trữ MongoDB/PySpark → tiền xử lý

## 2026-10-29
**Đã làm**
- Tạo cấu trúc thư mục, README, .gitignore, requirements.txt
- Viết `configs/keywords.yaml` (13 từ khóa YouTube, gồm "phẫu thuật thẩm mỹ thái lan")
- Viết và chạy `src/scraping/youtube_api.py` – hoàn tất lượt chạy đầu cho 13 từ khóa

**Số liệu YouTube**
- 13 từ khóa × 50 video = 650 video tìm được (chưa trừ trùng)
- 5 video bị bỏ qua do lỗi 403 (tắt bình luận): `nbdPbtsVS9k`, `go_Zuv47RQE`, `n0YnnLbTzoA`, `Kyrw30HO4GI`, `WRajzeJZ6jM`
- Tổng video lưu được / tổng bình luận: **(điền)**
  ```bash
  ls data/raw/youtube | wc -l
  cat data/raw/youtube/*.jsonl | wc -l
  ```

**Vướng mắc**
- Từ khóa "dao kéo" có nhiều video tắt bình luận, có thể nhiều video không liên quan

## Kế hoạch tổng
Bước 1 thu thập → 2 lưu trữ → 3 tiền xử lý → 4 gán nhãn + PhoBERT → 5 BERTopic → 6 hành trình → 7 timeline → 8 paper