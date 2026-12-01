"""Xem mẫu + nội dung lặp nhiều nhất theo nền tảng: python src/utils/peek.py [số mẫu, mặc định 5]"""
import sys
from pathlib import Path
import pandas as pd

df = pd.read_json(Path(__file__).resolve().parents[2] / "data/interim/all_comments.jsonl", lines=True)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
for plat, g in df.groupby("platform"):
    print(f"\n===== {plat}: {len(g)} bình luận, {n} mẫu ngẫu nhiên")
    for t in g["text"].sample(min(n, len(g)), random_state=1): print("-", t[:140].replace("\n", " / "))
    print(f"--- top 5 nội dung lặp nhiều nhất ({plat})")
    for t, c in g["text"].str.lower().str.slice(0, 100).value_counts().head(5).items(): print(f"{c:4d} x {t!r}")