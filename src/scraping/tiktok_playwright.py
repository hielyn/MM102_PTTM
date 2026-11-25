import json, re, time, random, hashlib, yaml, argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/raw/tiktok"; OUT.mkdir(parents=True, exist_ok=True)
DEBUG = OUT / "_debug"; DEBUG.mkdir(exist_ok=True)
PROFILE = ROOT / ".tiktok_profile"
cfg = yaml.safe_load(open(ROOT / "configs/keywords.yaml", encoding="utf-8"))["tiktok"]
SALT = "mm102"

# >>> Selector tập trung 1 chỗ. Nếu TikTok đổi, chỉ sửa ở đây (kiểm tra bằng F12). <<<
SEL = {
    "comment_icon": '[data-e2e="comment-icon"], [data-e2e="browse-comment-icon"]',
    "comment_item": '[data-e2e="comment-level-1"]',
    "blockers": '#captcha_container, .captcha-verify-container, [data-e2e="login-modal"], [id*="captcha"]',
}
# JS: tìm thẻ cha CÓ THỂ CUỘN gần nhất của bình luận rồi cuộn thẻ đó (không cuộn cả trang)
JS_SCROLL = """(sel) => {
  const it = document.querySelector(sel); if (!it) return false;
  let el = it.parentElement;
  while (el && el !== document.body) {
    const s = getComputedStyle(el);
    if (/(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight) { el.scrollTop = el.scrollHeight; return true; }
    el = el.parentElement;
  }
  window.scrollTo(0, document.body.scrollHeight); return false;
}"""

def h(s): return hashlib.sha1((SALT + str(s)).encode()).hexdigest()[:12]
def nap(a=1.5, b=3.5): time.sleep(random.uniform(a, b))

def handle_blockers(page):
    """Nếu có CAPTCHA/popup đăng nhập -> dừng cho người dùng xử lý tay."""
    if page.locator(SEL["blockers"]).count() > 0:
        input(">> Phát hiện CAPTCHA/đăng nhập. Hãy xử lý xong trong trình duyệt rồi nhấn Enter...")

def open_comments(page):
    """Mở khung bình luận (nếu đang đóng) và CHỜ bình luận xuất hiện trên DOM."""
    handle_blockers(page)
    try:
        if page.locator(SEL["comment_item"]).count() == 0 and page.locator(SEL["comment_icon"]).count() > 0:
            page.locator(SEL["comment_icon"]).first.click(timeout=3000)
    except PWTimeout:
        pass
    try:
        page.wait_for_selector(SEL["comment_item"], timeout=15000)
        return True
    except PWTimeout:
        handle_blockers(page)       # có thể bị chặn -> cho 1 cơ hội thử lại
        try:
            page.wait_for_selector(SEL["comment_item"], timeout=8000); return True
        except PWTimeout:
            return False

def scroll_comments(page):
    still = 0
    for _ in range(cfg["comment_scrolls"]):
        before = page.locator(SEL["comment_item"]).count()
        page.evaluate(JS_SCROLL, SEL["comment_item"])
        nap(1.2, 2.5)
        after = page.locator(SEL["comment_item"]).count()
        still = still + 1 if after == before else 0
        if still >= 3: break        # hết bình luận để tải

def collect_video_urls(page, kw):
    page.goto(f"https://www.tiktok.com/search/video?q={kw}", wait_until="domcontentloaded")
    nap(4, 6); handle_blockers(page)
    for _ in range(cfg["search_scrolls"]):
        page.mouse.wheel(0, 3000); nap()
    hrefs = page.eval_on_selector_all("a[href*='/video/']", "els => els.map(e => e.href)")
    urls = list(dict.fromkeys(u.split("?")[0] for u in hrefs))
    return urls[: cfg["videos_per_keyword"]]

def scrape_video(page, url, kw):
    vid = re.search(r"/video/(\d+)", url).group(1)
    if (OUT / f"{vid}.jsonl").exists(): return 0, "skip"
    rows = {}
    def on_resp(resp):                      # nguồn chính: bắt API TikTok tự gọi
        if "/api/comment/list" in resp.url:
            try:
                for c in resp.json().get("comments") or []:
                    rows[c["cid"]] = {
                        "platform": "tiktok", "id": c["cid"], "parent_id": None, "source": "api",
                        "video_id": vid, "video_url": url, "keyword": kw,
                        "text": c.get("text", ""), "author_hash": h(c.get("user", {}).get("uid", "")),
                        "time": c.get("create_time"), "likes": c.get("digg_count", 0),
                        "reply_count": c.get("reply_comment_total", 0)}
            except Exception:
                pass
    page.on("response", on_resp)
    try:
        page.goto(url, wait_until="domcontentloaded"); nap(3, 5)
        opened = open_comments(page)
        if opened: scroll_comments(page)
        if not rows and opened:             # dự phòng: đọc chữ từ DOM
            for t in page.eval_on_selector_all(SEL["comment_item"], "els => els.map(e => e.innerText)"):
                t = t.strip()
                if t:
                    rid = "dom_" + h(vid + t)
                    rows[rid] = {"platform": "tiktok", "id": rid, "parent_id": None, "source": "dom",
                                 "video_id": vid, "video_url": url, "keyword": kw, "text": t,
                                 "author_hash": None, "time": None, "likes": None, "reply_count": None}
        if not rows:
            page.screenshot(path=str(DEBUG / f"{vid}.png"))   # để bạn xem vì sao 0 bình luận
    finally:
        page.remove_listener("response", on_resp)
    if rows:
        with open(OUT / f"{vid}.jsonl", "w", encoding="utf-8") as f:
            for r in rows.values(): f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows), ("ok" if rows else ("0 cmt" if opened else "không mở được khung"))

# takenote

def main(n_kw):
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=False,
                                                   viewport={"width": 1280, "height": 900}, locale="vi-VN")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.tiktok.com/")
        input(">> Đăng nhập TikTok + giải CAPTCHA XONG hẳn trong cửa sổ trình duyệt rồi mới nhấn Enter...")
        for kw in cfg["keywords"][:n_kw]:
            print("TỪ KHÓA:", kw)
            for url in collect_video_urls(page, kw):
                n, status = scrape_video(page, url, kw)
                print(f"  {url[-19:]}: {n} bình luận [{status}]")
        ctx.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--kw", type=int, default=99)
    main(ap.parse_args().kw)