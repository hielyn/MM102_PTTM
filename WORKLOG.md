# WORKLOG – MM102_PTTM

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