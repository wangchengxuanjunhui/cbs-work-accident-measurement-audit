# -*- coding: utf-8 -*-
import sys, time
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
out = r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_cbs\stage3\_probe_aweh.txt"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36")
    pg = ctx.new_page()
    r = pg.goto("https://academic.oup.com/annweh/pages/author-guidelines", timeout=90000, wait_until="domcontentloaded")
    print("status", r.status if r else None)
    pg.wait_for_timeout(6000)
    txt = pg.inner_text("body")
    print("chars", len(txt))
    open(out, "w", encoding="utf-8").write(txt)
    b.close()
