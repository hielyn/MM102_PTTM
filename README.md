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
MM102_PTTM/
├── README.md
├── WORKLOG.md              # nhật ký + việc sắp làm
├── requirements.txt
```text
MM102_PTTM/
├── README.md
├── WORKLOG.md             # nhật ký + việc sắp làm
├── requirements.txt
├── configs/               # keywords.yaml, config.yaml (đường dẫn, seed, tham số)
├── data/
│   ├── raw/               # facebook/ tiktok/ youtube/ threads/ (JSONL, không sửa)
│   ├── interim/           # sau làm sạch, khử trùng lặp
│   ├── processed/         # tập cuối cho mô hình
│   ├── labeled/           # mẫu gán nhãn tay
│   └── external/          # dữ liệu công khai (UIT-VSMEC...), từ điển slang
├── src/
│   ├── scraping/          # scrapy_spiders/, playwright_fb.py, youtube_api.py
│   ├── preprocessing/     # clean.py, normalize.py (slang, ViT5), dedup.py
│   ├── storage/           # mongo_loader.py, spark_jobs.py
│   ├── models/            # train_phobert.py, predict.py, topic_bertopic.py
│   ├── analysis/          # stage_mapping.py, timeline.py, cross_platform.py
│   └── utils/
├── notebooks/             # 01_eda, 02_sentiment, 03_topics, 04_journey
├── models/                # checkpoint PhoBERT (không commit lên git)
├── outputs/
│   ├── figures/           # biểu đồ, WordCloud
│   ├── tables/
│   └── topics/
├── docs/                  # outline paper, ghi chú, trích dẫn
└── paper/                 # bản thảo theo template mục II
```

## Tiến độ
- [x] Bước 0: Cấu trúc thư mục, keywords.yaml
- [x] Bước 1a: Thu thập YouTube – lượt chạy đầu xong, 13 từ khóa (script `src/scraping/youtube_api.py`)
- [x] Bước 1b: Thu thập TikTok – 8.396 bình luận (script `src/scraping/tiktok_playwright.py`)
- [ ] Bước 1c: Facebook · Threads
- [ ] Bước 2: Lưu trữ MongoDB/PySpark
- [ ] Bước 3: Tiền xử lý
- [ ] Bước 4: Gán nhãn + fine-tune PhoBERT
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