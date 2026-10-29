# WORKLOG – MM102_PTTM

## 2026-10-29 (kết thúc phiên)
**Đã làm**
- Tạo cấu trúc thư mục, README, .gitignore, requirements.txt
- Viết `configs/keywords.yaml` (thêm từ khóa "phẫu thuật thẩm mỹ thái lan" → tổng 13 từ khóa)
- Viết và chạy `src/scraping/youtube_api.py` – **hoàn tất lượt chạy đầu cho cả 13 từ khóa**

**Số liệu lượt chạy YouTube**
- 13 từ khóa × 50 video/từ khóa = 650 video tìm được (chưa trừ video trùng giữa các từ khóa; script bỏ qua video đã lấy)
- 5 video bị bỏ qua do lỗi 403 (bình luận bị tắt): `nbdPbtsVS9k` (biến chứng PTTM), `go_Zuv47RQE`, `n0YnnLbTzoA`, `Kyrw30HO4GI`, `WRajzeJZ6jM` (dao kéo)
- Không bị hết quota trong lượt chạy
- Tổng số video lưu được / tổng bình luận: **(điền)** — lấy bằng:
  ```bash
  ls data/raw/youtube | wc -l
  cat data/raw/youtube/*.jsonl | wc -l
  ```

**Vướng mắc**
- Từ khóa "dao kéo" có nhiều video tắt bình luận (4/50) → có thể nhiều video không liên quan; cần kiểm tra chất lượng

**Việc tiếp theo (phiên sau)**
1. Điền tổng số video/bình luận ở trên; xem 5–10 dòng mẫu, kiểm tra độ liên quan theo từ khóa (cột `keyword`)
2. Thu thập TikTok comments bằng Playwright (hashtag #phauthuatthammy, #PTTM)
3. Sau đó: Facebook groups → Threads → lưu trữ MongoDB/PySpark → tiền xử lý

## Kế hoạch tổng
Bước 1 thu thập → 2 lưu trữ → 3 tiền xử lý → 4 gán nhãn + PhoBERT → 5 BERTopic → 6 hành trình → 7 timeline → 8 paper