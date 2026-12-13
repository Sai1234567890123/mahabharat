"""Run on sai's PC (free, no AI, nothing uploaded).
1) Shrinks our own 392 concept frames to 960px JPGs in OUT\\frames (for the online sheet and the local copy).
2) Writes OUT\\local_config.js so the local copy of the sheet shows each reel's contact sheet and the
   permitted screenshots straight from disk. Those third-party images stay on this PC.
Usage: python make_local_sheet.py "C:\\Users\\dharm\\OneDrive\\Desktop\\claude projects\\style-reference"
Then copy index.html, data.js, docs.js from the project files' style-reference\\site into the same folder
and open index.html in Chrome."""
import sys, json, pathlib
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); (OUT / "frames").mkdir(parents=True, exist_ok=True)
WORK = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work")
n = 0
for p in sorted((WORK / "concept_frames").glob("CON-*.png")):
    dst = OUT / "frames" / (p.stem + ".jpg")
    if not dst.exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((960, 960)); im.save(dst, quality=80, optimize=True)
    n += 1
screens = []
for root in [pathlib.Path.home() / "MAHABHARATA_STUDIO", pathlib.Path(r"C:\Users\dharm\OneDrive\Desktop\MAHABHARATA_STUDIO")]:
    for d in root.rglob("02_PERMITTED_SCREENSHOTS") if root.exists() else []:
        screens += [q.as_uri() for q in d.rglob("*") if q.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
for d in pathlib.Path(r"C:\Users\dharm").glob("**/mahabharat-stage1/studio/refs/study_reels"):
    screens += [q.as_uri() for q in d.rglob("*") if q.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
cfg = {"frames": sorted(q.stem for q in (OUT / "frames").glob("CON-*.jpg")), "sheets": (WORK / "contact_sheets").as_uri() + "/", "screens": sorted(set(screens))}
(OUT / "local_config.js").write_text("window.LOCAL=" + json.dumps(cfg) + ";", encoding="utf-8")
print(f"{n} concept frames, {len(cfg['screens'])} local screenshots, contact sheets at {cfg['sheets']}")
