import os, json, hashlib, yaml
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/raw/youtube"; OUT.mkdir(parents=True, exist_ok=True)
cfg = yaml.safe_load(open(ROOT / "configs/keywords.yaml", encoding="utf-8"))
yt = build("youtube", "v3", developerKey=os.environ["YT_API_KEY"])
SALT = "mm102"  # đổi thành chuỗi riêng của bạn

def h(s): return hashlib.sha1((SALT + s).encode()).hexdigest()[:12]

def search_videos(q):
    r = yt.search().list(
        q=q, part="id,snippet", type="video", maxResults=cfg["youtube"]["videos_per_keyword"],
        regionCode="VN", relevanceLanguage="vi",
        publishedAfter=cfg["time_range"]["start"] + "T00:00:00Z",
        publishedBefore=cfg["time_range"]["end"] + "T23:59:59Z",
    ).execute()
    return [(i["id"]["videoId"], i["snippet"]["title"], i["snippet"]["publishedAt"]) for i in r["items"]]

def get_comments(vid, limit):
    n, token = 0, None
    while n < limit:
        try:
            r = yt.commentThreads().list(part="snippet,replies", videoId=vid, maxResults=100,
                                         pageToken=token, textFormat="plainText").execute()
        except HttpError as e:
            print(f"  bỏ qua {vid}: {e.resp.status}")  # 403 = tắt bình luận / hết quota
            return
        for it in r["items"]:
            top = it["snippet"]["topLevelComment"]
            yield top, None
            for rep in it.get("replies", {}).get("comments", []):
                yield rep, top["id"]
        n += len(r["items"]); token = r.get("nextPageToken")
        if not token: break

def main():
    seen = {p.stem for p in OUT.glob("*.jsonl")}
    for q in cfg["keywords"]:
        print("TỪ KHÓA:", q)
        for vid, title, pub in tqdm(search_videos(q)):
            if vid in seen: continue
            rows = []
            for c, parent in get_comments(vid, cfg["youtube"]["max_comments_per_video"]):
                s = c["snippet"]
                rows.append({"platform": "youtube", "id": c["id"], "parent_id": parent,
                             "video_id": vid, "video_title": title, "keyword": q,
                             "text": s["textDisplay"], "author_hash": h(s.get("authorChannelId", {}).get("value", "")),
                             "time": s["publishedAt"], "likes": s["likeCount"]})
            if rows:
                with open(OUT / f"{vid}.jsonl", "w", encoding="utf-8") as f:
                    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
            seen.add(vid)

if __name__ == "__main__":
    main()