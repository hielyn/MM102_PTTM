"""Thống kê dữ liệu thô: python src/utils/count_raw.py"""
import json, collections
from pathlib import Path
RAW = Path(__file__).resolve().parents[2] / "data/raw"
tot = 0
for d in sorted(p for p in RAW.iterdir() if p.is_dir()):
    files = list(d.glob("*.jsonl")); n = 0; src = collections.Counter(); kw = collections.Counter()
    for f in files:
        for line in open(f, encoding="utf-8"):
            r = json.loads(line); n += 1; src[r.get("source", "-")] += 1; kw[r.get("keyword", "-")] += 1
    tot += n
    print(f"{d.name:10s} {len(files):4d} file  {n:7d} bình luận  nguồn={dict(src)}")
    if len(kw) > 1 or "-" not in kw: print("   theo từ khóa:", dict(kw.most_common()))
print("TỔNG:", tot)