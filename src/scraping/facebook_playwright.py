"""Lấy bình luận từ DANH SÁCH URL bài viết Facebook CÔNG KHAI do bạn chọn tay (configs/fb_urls.txt).
Không tự tìm kiếm/duyệt group -> ít rủi ro bị khóa hơn, quy mô nhỏ có kiểm soát."""
import json, re, time, random, hashlib, yaml, argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/raw/facebook"; OUT.mkdir(parents=True, exist_ok=True)
DEBUG = OUT / "_debug"; DEBUG.mkdir(exist_ok=True)
PROFILE = ROOT / ".fb_profile"
URLS = ROOT / "configs/fb_urls.txt"
cfg = yaml.safe_load(open(ROOT / "configs/keywords.yaml", encoding="utf-8"))["facebook"]
SALT = "mm102"

# >>> Selector/regex tập trung 1 chỗ: nếu Facebook đổi giao diện, chỉ sửa ở đây (kiểm tra bằng F12). <<<
LABEL_RE = r"^(Bình luận|Comment|Trả lời|Reply)"
MORE_RE = re.compile(r"(Xem thêm bình luận|Xem các bình luận trước|Xem tất cả \d+ phản hồi|Xem \d+ phản hồi|"
                     r"View more comments|View previous comments|View all \d+ repl|View \d+ repl)", re.I)
BLOCKERS = 'input[name="pass"], [id*="captcha"], div[role="dialog"] input[name="email"]'
AUTHOR_RE = re.compile(r"^(Bình luận (của|dưới tên)|Trả lời (của|bởi)|Comment by|Reply by)\s*", re.I)
JS_EXTRACT = """(re) => {
  const rx = new RegExp(re, 'i');
  return [...document.querySelectorAll('div[role="article"][aria-label]')]
    .filter(e => rx.test(e.getAttribute('aria-label') || ''))
    .map(e => ({label: e.getAttribute('aria-label'),
                texts: [...e.querySelectorAll('div[dir="auto"]')].map(d => d.innerText.trim()).filter(Boolean)}));
}"""

def h(s): return hashlib.sha1((SALT + str(s)).encode()).hexdigest()[:12]
def nap(a=2, b=4): time.sleep(random.uniform(a, b))

def handle_blockers(page):
    if page.locator(BLOCKERS).count() > 0:
        input(">> Facebook yêu cầu đăng nhập/CAPTCHA. Xử lý xong trong trình duyệt rồi nhấn Enter...")

def expand(page):
    """Bấm 'Xem thêm bình luận/phản hồi' tối đa max_clicks lần."""
    for _ in range(cfg["max_clicks"]):
        btn = page.get_by_text(MORE_RE)
        if btn.count() == 0: break
        try: btn.first.click(timeout=3000)
        except PWTimeout: break
        nap(1.5, 3)
        page.mouse.wheel(0, 1500)

def scrape_post(page, url):
    pid = h(url)
    if (OUT / f"{pid}.jsonl").exists(): return 0, "skip"
    page.goto(url, wait_until="domcontentloaded"); nap(4, 6)
    handle_blockers(page)
    expand(page)
    items = page.evaluate(JS_EXTRACT, LABEL_RE)
    rows = {}
    for it in items:
        label = it["label"]; author = AUTHOR_RE.sub("", label).strip()
        texts = it["texts"]
        if texts and texts[0] in label: texts = texts[1:]       # bỏ tên tác giả (phần tử đầu)
        text = " ".join(texts).strip()
        if not text: continue
        rid = h(url + label + text)
        rows[rid] = {"platform": "facebook", "id": rid, "parent_id": None, "post_url": url,
                     "text": text, "author_hash": h(author), "time": None, "likes": None,
                     "is_reply": bool(re.match(r"^(Trả lời|Reply)", label, re.I))}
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
        page.goto("https://www.facebook.com/")
        input(">> Đăng nhập (dùng TÀI KHOẢN PHỤ) xong hẳn rồi nhấn Enter...")
        for u in urls:
            c, st = scrape_post(page, u)
            print(f"{u[:70]}: {c} bình luận [{st}]")
            nap(8, 15)                       # nghỉ dài giữa các bài để tránh bị chặn
        ctx.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=999)
    main(ap.parse_args().n)