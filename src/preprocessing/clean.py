"""Bước 3: làm sạch + lọc -> data/processed/comments_clean.jsonl (đủ cờ, để kiểm tra) và comments_model.jsonl (dùng cho mô hình)."""
import re, unicodedata
from pathlib import Path
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data/interim/all_comments.jsonl"
OUT = ROOT / "data/processed"; OUT.mkdir(parents=True, exist_ok=True)
TAB = ROOT / "outputs/tables"; TAB.mkdir(parents=True, exist_ok=True)
MIN_WORDS = 3                       # bình luận ít hơn 3 từ bị loại khỏi tập mô hình

df = pd.read_json(SRC, lines=True, dtype={"post_id": str, "uid": str})
df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
df["text"] = df["text"].fillna("").astype(str)

# ---------- 1. Dọn rác giao diện của Threads, lấy lại ngày từ đầu bình luận ----------
RE_T_DATE = re.compile(r"^\s*(\d{1,2}/\d{1,2}/\d{4})\s+")
RE_T_REL = re.compile(r"^\s*\d+\s*(?:giờ|phút|ngày|tuần|tháng|năm)\s+", re.I)
RE_T_DICH = re.compile(r"\n\s*Dịch\b[\s\S]*$")
RE_T_TAIL = re.compile(r"(?:\s+\d{1,3}){1,3}\s*$")          # số like/reply dính cuối câu
RE_PROFILE = re.compile(r"người theo dõi|followers", re.I)    # thẻ giới thiệu tài khoản, không phải bình luận

df["is_profile_card"] = False
for i in df.index[df["platform"] == "threads"]:
    t = df.at[i, "text"]
    if RE_PROFILE.search(t): df.at[i, "is_profile_card"] = True
    m = RE_T_DATE.match(t)
    if m:
        if pd.isna(df.at[i, "time"]):
            df.at[i, "time"] = pd.to_datetime(m.group(1), format="%d/%m/%Y", utc=True, errors="coerce")
        t = t[m.end():]
    else:
        t = RE_T_REL.sub("", t, count=1)
    t = RE_T_TAIL.sub("", RE_T_DICH.sub("", t))
    df.at[i, "text"] = t

# ---------- 2. Làm sạch chung ----------
RE_URL = re.compile(r"https?://\S+|www\.\S+")
RE_MENTION = re.compile(r"@[\w\.]+")
RE_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2190-\u21FF]")
RE_REP = re.compile(r"([^\W\d_])\1{2,}")                      # "quáaaa" -> "quá" (chỉ với chữ cái)

def clean(t):
    t = unicodedata.normalize("NFC", t)
    t = re.sub("[\uFE0F\u200d]", "", t)
    t = RE_URL.sub(" ", t); t = RE_MENTION.sub(" ", t)
    n_emo = len(RE_EMOJI.findall(t)); t = RE_EMOJI.sub(" ", t)
    t = RE_REP.sub(r"\1", t)
    return re.sub(r"\s+", " ", t).strip(), n_emo

res = df["text"].map(clean)
df["text_clean"] = res.str[0]; df["emoji_n"] = res.str[1]
df["words"] = df["text_clean"].str.split().str.len()
df["emoji_only"] = (df["text_clean"].str.len() == 0) & (df["emoji_n"] > 0)

# ---------- 3. Tiếng Việt? Không dấu? ----------
VN_ONLY = re.compile(r"[ăắằẳẵặâấầẩẫậđêếềểễệôốồổỗộơớờởỡợưứừửữựạảãẹẻẽịỉĩọỏụủũỳỷỹỵ]", re.I)
VN_SW = set("khong la va cua nhung duoc cho toi minh em anh chi bac si nay khi rat dep thi co bi lam mui mat ma nhu cung roi "
            "voi nhieu nen the sao khong bi nua thay can can phai chua muon cam on".split())

def lang(t):
    letters = [c for c in t if c.isalpha()]
    if not letters: return False, False
    if sum("LATIN" in unicodedata.name(c, "") for c in letters) / len(letters) < 0.8: return False, False
    if VN_ONLY.search(t): return True, False
    hits = sum(w in VN_SW for w in re.findall(r"\w+", t.lower()))
    return hits >= 2, hits >= 2

lg = df["text_clean"].map(lang)
df["is_vi"] = lg.str[0]; df["no_diacritics"] = lg.str[1]

# ---------- 4. Quảng cáo / spam ----------
RE_PHONE = re.compile(r"(?:\+?84|\b0)[\d\.\s\-]{8,12}\d")
RE_AD = re.compile(r"\b(?:check\s*inb|inb|ib|inbox|zalo|hotline|sđt|sdt)\b", re.I)
df["is_spam"] = df["text_clean"].map(lambda t: bool(RE_PHONE.search(t) or RE_AD.search(t)))

# ---------- 5. Video YouTube lạc đề (theo tiêu đề) ----------
TERMS = ["thẩm mỹ", "thẩm mĩ", "phẫu thuật", "nâng mũi", "độn mũi", "sửa mũi", "cắt mí", "bấm mí", "độn cằm", "hút mỡ",
         "filler", "botox", "dao kéo", "nâng ngực", "căng da", "gọt hàm", "tạo hình", "làm đẹp", "nhan sắc",
         "cosmetic", "plastic surgery", "bác sĩ", "bệnh viện thẩm mỹ", "spa", "da mặt", "triệt lông", "cấy mỡ"]
RE_TITLE = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, TERMS)) + r")(?!\w)", re.I)
df["off_topic_video"] = False
if "post_title" in df.columns:
    yt = (df["platform"] == "youtube") & df["post_title"].notna()
    df.loc[yt, "off_topic_video"] = ~df.loc[yt, "post_title"].map(lambda s: bool(RE_TITLE.search(s)))
    (df[df["off_topic_video"]].groupby(["post_id", "post_title"]).size().rename("n_comments").reset_index()
       .sort_values("n_comments", ascending=False).to_csv(TAB / "yt_titles_dropped.csv", index=False, encoding="utf-8-sig"))
else:
    print("!! Chưa có cột post_title -> chạy lại merge_raw.py (bản mới) rồi chạy lại file này để lọc video lạc đề")

# ---------- 6. Trùng lặp sau làm sạch ----------
df["text_key"] = df["text_clean"].str.lower()
d1 = df.duplicated(["platform", "post_id", "text_key"], keep="first")           # cùng bài, cùng nội dung
cnt = df.groupby("text_key")["text_key"].transform("size")
d2 = (cnt >= 3) & (df["words"] >= 8) & df.duplicated("text_key", keep="first")  # copy-paste dài lặp nhiều nơi
df["is_dup"] = d1 | d2

# ---------- 7. Chọn tập dùng cho mô hình ----------
df["too_short"] = df["words"] < MIN_WORDS
df["use"] = (df["is_vi"] & ~df["is_spam"] & ~df["is_profile_card"] & ~df["too_short"]
             & ~df["off_topic_video"] & ~df["is_dup"])
df = df.drop(columns="text_key")
df.to_json(OUT / "comments_clean.jsonl", orient="records", lines=True, force_ascii=False, date_format="iso")
df[df["use"]].to_json(OUT / "comments_model.jsonl", orient="records", lines=True, force_ascii=False, date_format="iso")

g = df.groupby("platform")
print(pd.DataFrame({"tổng": g.size(), "không-VN": g["is_vi"].apply(lambda s: (~s).sum()), "spam": g["is_spam"].sum(),
                    "thẻ-profile": g["is_profile_card"].sum(), f"<{MIN_WORDS} từ": g["too_short"].sum(),
                    "video-lạc-đề": g["off_topic_video"].sum(), "trùng": g["is_dup"].sum(), "GIỮ": g["use"].sum()}))
k = df[df["use"]]
print(f"\nGiữ {len(k)}/{len(df)} ({len(k)/len(df):.0%}); không-dấu trong tập giữ: {k['no_diacritics'].mean():.1%}; "
      f"có thời gian: {k['time'].notna().mean():.0%}")