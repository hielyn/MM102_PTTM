# WORKLOG – MM102_PTTM

## 2026-11-20 – Hoàn tất Bước 3, bắt đầu Bước 4
**Kết quả clean.py (phễu lọc)**
| Nền tảng | Tổng | Không-VN | Spam | Thẻ profile | <3 từ | Video lạc đề | Trùng | **Giữ** |
|---|---|---|---|---|---|---|---|---|
| Facebook | 1.154 | – | – | – | – | – | – | 1.009 (suy ra) |
| Threads | 1.212 | 150 | 62 | 325 | 35 | 0 | 103 | 794 |
| TikTok | 8.367 | 1.401 | 32 | 0 | 1.595 | 0 | 921 | 6.480 |
| YouTube | 9.797 | 1.372 | 81 | 0 | 1.495 | 1.175 | 1.103 | 6.901 |
| **Tổng** | 20.530 | | | | | | | **15.184 (74%)** |
- Không dấu trong tập giữ: 1,0% (xử lý đơn giản: loại khỏi mẫu gán nhãn); có thời gian: 93% (phần thiếu chủ yếu là Facebook)
- Threads: 325 thẻ profile (27%) bị loại; ngày đăng được khôi phục từ văn bản
- Cột Facebook trong bảng in bị cắt khi chép → điền lại nếu cần (dòng đầu của bảng)

**Việc tiếp theo (Bước 4: gán nhãn + PhoBERT)**
1. Xem `outputs/tables/yt_titles_dropped.csv` (1.175 bình luận video lạc đề) xem có loại nhầm không
2. Chạy `src/models/make_label_sample.py` → `data/labeled/label_A.csv` (1.600) và `label_B.csv` (300 trùng)
3. Đọc `docs/label_guidelines.md`, gán nhãn (A: 1.600, B: 300 độc lập), tính Cohen's kappa
4. Fine-tune PhoBERT

## 2026-11-19 (tiếp) – Kiểm tra mẫu và Bước 3
**Phát hiện từ peek.py**
- Threads: lẫn **thẻ giới thiệu tài khoản** ("... 5.180 người theo dõi", lặp 24 lần), tiếng Ukraina/Indonesia/Trung; ngày `dd/mm/yyyy` dính đầu bình luận; chữ "Dịch" + số like/reply dính cuối → **lấy lại được ngày của Threads từ chính văn bản**
- Facebook: nhiều bình luận **không dấu** ("Lam dep cung hen xui..."), nhiều bình luận 1 ký tự (".", "...")
- TikTok/YouTube: nhiều bình luận chỉ có emoji ("🥰🥰🥰" lặp 97 lần), @mention, spam "check inb"
- YouTube: có video **lạc đề** (hỏi tên truyện, game) do từ khóa chung như "dao kéo"

**Đã làm**
- `merge_raw.py`: thêm cột `post_title` (tiêu đề video YouTube) → cần chạy lại
- Viết `src/preprocessing/clean.py`: dọn rác Threads, bỏ URL/@mention/emoji (lưu `emoji_n`), gộp chữ lặp, nhận diện tiếng Việt/không dấu, lọc spam, lọc video lạc đề theo tiêu đề, loại trùng, ngưỡng ≥3 từ

**Việc tiếp theo**
1. Chạy lại `merge_raw.py` rồi `clean.py`; ghi lại bảng phễu lọc (số bị loại từng lý do, tỷ lệ giữ, % không dấu)
2. Mở `outputs/tables/yt_titles_dropped.csv`, xem tiêu đề bị loại có đúng không, bổ sung `TERMS` nếu loại nhầm
3. Quyết định xử lý bình luận không dấu (khôi phục dấu bằng mô hình hoặc loại khỏi tập huấn luyện)

## 2026-11-19
**Đã làm**
- Chạy `merge_raw.py` thành công (Bước 2a xong): đọc 20.578 dòng → giữ **20.530** (bỏ 48 dòng trùng uid/rỗng)
- Viết `src/utils/peek.py` để xem mẫu và nội dung lặp nhiều nhất

**Thống kê hợp nhất** (`data/interim/all_comments.jsonl`)
| Nền tảng | Bình luận | Bài/video | Trùng nội dung | Độ dài median | Có thời gian | Khoảng thời gian |
|---|---|---|---|---|---|---|
| Facebook | 1.154 | 58 | 2,9% | 43,5 | 0% | – |
| Threads | 1.212 | 62 | 15,7% | 80 | 0% | – |
| TikTok | 8.367 | 83 | 9,0% | 27 | 100% | 2023-01-27 → 2026-11-05 |
| YouTube | 9.797 | 177 | 11,2% | 40 | 100% | 2025-10-03 → 2026-10-29 |

**Vấn đề cần xử lý**
- Threads không có trường thời gian (selector `time` không khớp) → Timeline chỉ dùng YouTube + TikTok, hoặc sửa selector
- Threads trùng nội dung 15,7% và median 80 ký tự: cần xem mẫu bằng `peek.py` xem có lẫn chữ giao diện (Dịch, Thích...) không
- TikTok có bình luận từ 2023, YouTube từ 10/2025 → khi làm Timeline cần thống nhất khoảng thời gian

**Việc tiếp theo**
1. Chạy `python src/utils/peek.py`, kiểm tra Threads/Facebook có chữ giao diện hoặc spam lặp
2. (Tùy chọn) MongoDB `mongo_loader.py`
3. Bước 3: tiền xử lý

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