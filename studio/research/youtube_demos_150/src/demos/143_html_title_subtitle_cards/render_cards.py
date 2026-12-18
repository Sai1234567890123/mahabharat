"""Render an animated HTML card to a transparent PNG sequence and ProRes 4444 (alpha) + preview mp4.
python render_cards.py --card title_card.html --seconds 6 --out <dir> [--aspect 16x9|9x16] [--fps 24]
Free and local: Playwright Chromium + ffmpeg. Not run in the study container."""
import argparse, os, pathlib, subprocess
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--card", required=True)
ap.add_argument("--seconds", type=float, default=4)
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--aspect", default="16x9")
ap.add_argument("--out", required=True)
a = ap.parse_args()
W, H = (1920, 1080) if a.aspect == "16x9" else (1080, 1920)
frames = os.path.join(a.out, "frames"); os.makedirs(frames, exist_ok=True)
url = pathlib.Path(a.card).resolve().as_uri()

with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:                                  # no Playwright-downloaded browser: use the installed Chrome
        b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": W, "height": H})
    page.goto(url)
    page.evaluate("document.fonts.ready")
    n = int(a.seconds * a.fps)
    for i in range(n):
        t = i / a.fps
        # pause every CSS animation and jump it to time t (negative delay = already t seconds in)
        page.evaluate("""t => document.getAnimations().forEach(an => { an.pause(); an.currentTime = t * 1000; })""", t)
        page.screenshot(path=os.path.join(frames, f"f_{i:04d}.png"), omit_background=True)
    b.close()

pat = os.path.join(frames, "f_%04d.png"); name = os.path.basename(os.path.normpath(a.out))
subprocess.run(["ffmpeg", "-y", "-framerate", str(a.fps), "-i", pat, "-c:v", "prores_ks", "-profile:v", "4444",
                "-pix_fmt", "yuva444p10le", os.path.join(a.out, name + ".mov")], check=True)
subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={a.fps}", "-framerate", str(a.fps),
                "-i", pat, "-filter_complex", "[0][1]overlay=shortest=1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                os.path.join(a.out, name + "_preview.mp4")], check=True)
print("wrote", n, "frames ->", a.out)
