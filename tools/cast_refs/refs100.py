"""100-ref moodboard builder from Bing image search (serial / webseries / concept art).

collect: python -I refs100.py collect <id> "<display name>" "<query>" ["<query>" ...]
  -> ref_moodboards/<id>/cand/NNN.jpg, candidates.json, cand_review.jpg (130 cells, numbered)
final:   python -I refs100.py final <id> <rejects comma list or ->
  -> ref_moodboards/<id>/raw/1..100.jpg, manifest.json, brain/<id>_serial_sheet_{1,2}_50.jpg
"""
import hashlib, html, io, json, pathlib, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

BRAIN = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity\brain\e5d2a741-ff14-4964-9ff7-ed3769a8187f")
OUT = pathlib.Path(r"D:\mahabharat_refs")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
BAD = re.compile(r"(book|cover|novel|sketch|drawing|draw |cartoon|chibi|kids|colou?ring|clipart|clip art|vector|logo|quote|"
                 r"infographic|family tree|amar chitra|comic|anime|tattoo|toy|doll|statue|idol|t-shirt|tshirt|mug|"
                 r"wallpaper hd text|meme|stock photo|png|transparent|icon|mandala|rangoli|painting by|madhubani)", re.I)
CAND = 156
MUST = json.load(open(pathlib.Path(__file__).with_name("must.json")))
BADHOST = re.compile(r"(ytimg|youtube|lookaside|indiaforums|timesnownews|republicworld|tellychakkar|bollywoodlife|filmibeat|indiatoday|news|tumblr|liveinternet|mobile/thumb)", re.I)


def bing(q, pages=5):
    out = []
    for i in range(pages):
        u = ("https://www.bing.com/images/async?q=" + urllib.parse.quote(q) +
             f"&first={1 + 35 * i}&count=35&qft=+filterui:imagesize-large&mmasync=1")
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en-US"}), timeout=20).read().decode("utf-8", "ignore")
        except Exception:
            continue
        for m in re.findall(r'm="(\{[^"]+\})"', t):
            try:
                d = json.loads(html.unescape(m))
            except Exception:
                continue
            if d.get("murl"):
                out.append((d["murl"], d.get("t", "")))
    return out


def fetch(item):
    url, title = item
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://www.bing.com/"}), timeout=15).read(12_000_000)
        im = Image.open(io.BytesIO(data)); im.load(); im = im.convert("RGB")
        if min(im.size) < 400:
            return None
        return url, title, hashlib.md5(data).hexdigest(), im
    except Exception:
        return None


def font(sz):
    try:
        return ImageFont.truetype("arialbd.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def sheet(files, start, path, cols, rows, cw, ch, fs):
    pad = 6
    W = cols * cw + (cols + 1) * pad; H = rows * ch + (rows + 1) * pad
    c = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(c); f = font(fs)
    for i, p in enumerate(files):
        r, k = divmod(i, cols); x = pad + k * (cw + pad); y = pad + r * (ch + pad)
        im = Image.open(p).convert("RGB"); im.thumbnail((cw, ch))
        c.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2))
        t = f"#{start + i:02d}"; d.rectangle([x, y, x + int(fs * 2.7), y + fs + 6], fill=(200, 30, 30)); d.text((x + 3, y + 2), t, fill="white", font=f)
    c.save(path, quality=85)


def collect(cid, name, queries):
    must = re.compile(MUST.get(cid, name[:5]), re.I)
    d = OUT / cid; cand = d / "cand"; cand.mkdir(parents=True, exist_ok=True)
    seen, items = set(), []
    for q in queries:
        for u, t in bing(q):
            if not (must.search(t) or must.search(u)):
                continue
            if u in seen or BAD.search(t) or BAD.search(u) or BADHOST.search(u):
                continue
            seen.add(u); items.append((u, t))
    (d / "urls.json").write_text(json.dumps(items, indent=0))
    kept, md5s = [], set()
    with ThreadPoolExecutor(12) as ex:
        for r in ex.map(fetch, items[:400]):
            if not r or r[2] in md5s:
                continue
            md5s.add(r[2]); n = len(kept) + 1; p = cand / f"{n:03d}.jpg"
            im = r[3]; w, h = im.size; im.thumbnail((700, 950)); im.save(p, quality=85)
            kept.append({"n": n, "url": r[0], "title": r[1], "w": w, "h": h, "file": str(p)})
            if len(kept) >= CAND:
                break
    (d / "candidates.json").write_text(json.dumps(kept, indent=1))
    sheet([k["file"] for k in kept], 1, d / "cand_review.jpg", cols=13, rows=12, cw=150, ch=200, fs=18)
    print(cid, "urls", len(items), "candidates", len(kept))


def final(cid, rej):
    d = OUT / cid; kept = json.loads((d / "candidates.json").read_text())
    good = [k for k in kept if k["n"] not in rej][:100]
    raw = d / "raw"; raw.mkdir(exist_ok=True); (OUT / "sheets").mkdir(exist_ok=True)
    man = []
    for i, k in enumerate(good, 1):
        Image.open(k["file"]).save(raw / f"{i}.jpg", quality=90)
        man.append({"ref": i, "cand": k["n"], "url": k["url"], "title": k["title"]})
    (d / "manifest.json").write_text(json.dumps(man, indent=1))
    files = [str(raw / f"{i}.jpg") for i in range(1, len(good) + 1)]
    for j in range(0, len(files), 50):
        sheet(files[j:j + 50], j + 1, OUT / "sheets" / f"{cid}_serial_sheet_{j // 50 + 1}_50.jpg", cols=10, rows=5, cw=240, ch=320, fs=24)
    print(cid, "final", len(good))


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        collect(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        rej = set() if sys.argv[3] == "-" else {int(x) for x in sys.argv[3].split(",") if x}
        final(sys.argv[2], rej)
