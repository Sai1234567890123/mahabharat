import sys, pathlib
from playwright.sync_api import sync_playwright
src, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto(pathlib.Path(src).resolve().as_uri()); pg.wait_for_timeout(300); pg.screenshot(path=out); b.close()
