"""Bước 2a: hợp nhất 4 nền tảng về 1 lược đồ -> data/interim/all_comments.jsonl (+ .parquet nếu có pyarrow)."""
import json, hashlib, datetime as dt
from pathlib import Path
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"; OUT = ROOT / "data/interim"; OUT.mkdir(parents=True, exist_ok=True)

def to_iso(t):
    if t in (None, ""): return None
    if isinstance(t, (int, float)) or (isinstance(t, str) and t.isdigit()):   # TikTok: unix giây
        return dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return str(t)

rows = []
for plat in ["youtube", "tiktok", "facebook", "threads"]:
    for f in (RAW / plat).glob("*.jsonl"):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            post = r.get("video_id") or hashlib.sha1((r.get("post_url") or "").encode()).hexdigest()[:12]
            rows.append({"uid": f"{plat}:{r['id']}", "platform": plat, "post_id": post,
                         "parent_id": r.get("parent_id"), "is_reply": bool(r.get("is_reply") or r.get("parent_id")),
                         "post_title": r.get("video_title"), "keyword": r.get("keyword"), "text": (r.get("text") or "").strip(),
                         "author_hash": r.get("author_hash"), "time": to_iso(r.get("time")),
                         "likes": r.get("likes"), "source": r.get("source", "-")})
df = pd.DataFrame(rows); n0 = len(df)
df = df.drop_duplicates("uid")
df = df[df["text"].str.len() > 0].copy()
df["text_norm"] = df["text"].str.lower().str.replace(r"\s+", " ", regex=True)
df["is_dup_text"] = df.duplicated(["platform", "text_norm"], keep="first")   # chỉ ĐÁNH DẤU, bước 3 quyết định bỏ
df["text_len"] = df["text"].str.len()
df["likes"] = pd.to_numeric(df["likes"], errors="coerce")
df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
df = df.drop(columns="text_norm")

df.to_json(OUT / "all_comments.jsonl", orient="records", lines=True, force_ascii=False, date_format="iso")
try: df.to_parquet(OUT / "all_comments.parquet", index=False)
except Exception as e: print("(bỏ qua parquet:", type(e).__name__, ")")

print(f"Đọc {n0} dòng -> giữ {len(df)} (bỏ trùng uid / rỗng: {n0 - len(df)})")
g = df.groupby("platform")
print(pd.DataFrame({"bình luận": g.size(), "bài/video": g["post_id"].nunique(),
                    "trùng nội dung %": (g["is_dup_text"].mean() * 100).round(1),
                    "độ dài median": g["text_len"].median(),
                    "có thời gian %": (g["time"].apply(lambda s: s.notna().mean()) * 100).round(0),
                    "từ": g["time"].min().dt.date, "đến": g["time"].max().dt.date}))