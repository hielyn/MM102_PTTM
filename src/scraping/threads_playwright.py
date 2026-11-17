"""Lấy bình luận/phản hồi từ DANH SÁCH URL bài Threads công khai (configs/threads_urls.txt)."""
import json, time, random, hashlib, yaml, argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/raw/threads"; OUT.mkdir(parents=True, exist_ok=True)
DEBUG = OUT / "_debug"; DEBUG.mkdir(exist_ok=True)
PROFILE = ROOT / ".threads_profile"
URLS = ROOT / "configs/threads_urls.txt"
cfg = yaml.safe_load(open(ROOT / "configs/keywords.yaml", encoding="utf-8"))["threads"]
SALT = "mm102"

# >>> Selector tập trung 1 chỗ; nếu Threads đổi giao diện, kiểm tra F12 và sửa ở đây. <<<
SEL_ITEM = 'div[data-pressable-container="true"]'
JS_EXTRACT = """(sel) => [...document.querySelectorAll(sel)].map(e => {
  const u = e.querySelector('a[href^="/@"]');
  const t = e.querySelector('time');
  const spans = [...e.querySelectorAll('span[dir="auto"]')]
      .filter(s => !s.closest('a')).map(s => s.innerText.trim()).filter(Boolean);
  return {user: u ? u.getAttribute('href') : '', time: t ? t.getAttribute('datetime') : null, texts: spans};
})"""

def h(s): return hashlib.sha1((SALT + str(s)).encode()).hexdigest()[:12]
def nap(a=2, b=4): time.sleep(random.uniform(a, b))

def scrape_post(page, url):
    pid = h(url)
    if (OUT / f"{pid}.jsonl").exists(): return 0, "skip"
    page.goto(url, wait_until="domcontentloaded"); nap(4, 6)
    still = 0
    for _ in range(int(cfg["max_scrolls"])):
        before = page.locator(SEL_ITEM).count()
        page.mouse.wheel(0, 2500); nap(1.5, 3)
        still = still + 1 if page.locator(SEL_ITEM).count() == before else 0
        if still >= 3: break
    rows = {}
    for i, it in enumerate(page.evaluate(JS_EXTRACT, SEL_ITEM)):
        text = " ".join(it["texts"]).strip()
        if not text: continue
        rid = h(url + it["user"] + text)
        rows[rid] = {"platform": "threads", "id": rid, "parent_id": None, "post_url": url,
                     "text": text, "author_hash": h(it["user"]), "time": it["time"],
                     "likes": None, "is_reply": i > 0}   # phần tử đầu = bài gốc
    if rows:
        with open(OUT / f"{pid}.jsonl", "w", encoding="utf-8") as f:
            for r in rows.values(): f.write(json.dumps(r, ensure_ascii=False) + "\n")
    else:
        page.screenshot(path=str(DEBUG / f"{pid}.png"))
    return len(rows), ("ok" if rows else "0 cmt")

def main(n):
    urls = [u.strip() for u in open(URLS, encoding="utf-8") if u.strip().startswith("http")][:n]
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=False,
                                                   viewport={"width": 1280, "height": 900}, locale="vi-VN")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.threads.com/")
        input(">> Đăng nhập Threads (tài khoản phụ) xong hẳn rồi nhấn Enter...")
        for u in urls:
            c, st = scrape_post(page, u)
            print(f"{u[:70]}: {c} bình luận [{st}]")
            nap(6, 12)
        ctx.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=999)
    main(ap.parse_args().n)