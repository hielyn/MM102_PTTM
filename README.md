# MM102 – Khảo sát nhận thức, rào cản và thái độ của người dùng MXH Việt Nam đối với Phẫu thuật thẩm mỹ (PTTM)

Dự án khai phá dữ liệu lớn đa nền tảng (Facebook, TikTok, YouTube, Threads).

## Câu hỏi nghiên cứu
- RQ1: Chủ đề/khía cạnh PTTM được thảo luận nhiều nhất?
- RQ2: Phân bố thái độ, cảm xúc theo từng loại PTTM/dịch vụ?
- RQ3: Yếu tố nào tác động mạnh nhất đến tâm lý người dùng?
- RQ4: Hành trình ra quyết định PTTM gồm những giai đoạn nào?
- RQ5: Vai trò và tương tác giữa các nền tảng trong từng giai đoạn?

## Pipeline
Scrapy/Playwright/API → MongoDB/PySpark → Tiền xử lý → PhoBERT (cảm xúc) → BERTopic (chủ đề) → Bản đồ hành trình

## Cấu trúc thư mục
configs/ (từ khóa, tham số) · data/{raw,interim,processed,labeled,external} · src/{scraping,preprocessing,storage,models,analysis,utils} · notebooks/ · models/ · outputs/ · docs/ · paper/

## Tiến độ
- [x] Bước 0: Cấu trúc thư mục, keywords.yaml
- [x] Bước 1a: Thu thập YouTube – lượt chạy đầu xong, 13 từ khóa (script `src/scraping/youtube_api.py`)
- [x] Bước 1b: Thu thập TikTok – 8.396 bình luận (script `src/scraping/tiktok_playwright.py`)
- [x] Bước 1c: Facebook (1.154) · Threads (1.212) – mẫu URL thủ công
- [x] Bước 1: THU THẬP XONG – 20.578 bình luận (YouTube 9.816 · TikTok 8.396 · Threads 1.212 · Facebook 1.154)
- [x] Bước 2a: Hợp nhất lược đồ – 20.530 bình luận (`merge_raw.py`) · [ ] 2b: MongoDB (tùy chọn)
- [x] Bước 3: Tiền xử lý – giữ 15.184/20.530 bình luận (74%) (`src/preprocessing/clean.py`)
- [~] Bước 4: Gán nhãn (`make_label_sample.py`, `docs/label_guidelines.md`) + fine-tune PhoBERT
- [ ] Bước 5: BERTopic
- [ ] Bước 6: Bản đồ hành trình
- [ ] Bước 7: Timeline
- [ ] Bước 8: Viết paper

## Chạy thử
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
export YT_API_KEY="..."   # không commit khóa
python src/scraping/youtube_api.py
```

## Đạo đức dữ liệu
Chỉ thu thập nội dung công khai; băm (hash) định danh tác giả; không công bố dữ liệu thô chứa thông tin cá nhân.