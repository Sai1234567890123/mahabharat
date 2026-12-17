"""Per character: ~1000 concept-art candidates -> Gemini ranks -> top 90 concept + 10 serial refs.
python -I concept90.py <id>   (reads chars90.json)
Out: D:/mahabharat_refs/<id>/v2/{thumbs/,raw/001..100.jpg,manifest.json,review_*.jpg}"""
import base64, hashlib, io, json, pathlib, re, subprocess, sys, time, urllib.parse, urllib.request, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from refs100 import bing, UA, BADHOST
ROOT = pathlib.Path(r"D:\mahabharat_refs")
BRAIN = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity\brain\e5d2a741-ff14-4964-9ff7-ed3769a8187f")
PROJ = "project-af55d56b-c3c7-4bf5-af5"
SERIAL = re.compile(r"(star ?plus|serial|episode|actor|actress|tv show|chopra|sony|colors|swastik|radhakrishn|suryaputra|dharmakshetra|hotstar|disney|photo ?shoot|still|behind the scenes|bts|interview|cast of|look test|trailer|movie|film)", re.I)
EPIC = re.compile(r"(mahabharat|pandav|kaurav|kurukshetra|hastinapur|vedic|indian mythology|hindu mythology|indian warrior|ancient india|dharma|epic)", re.I)
JUNK = re.compile(r"(book|cover|novel|cartoon|chibi|kids|colou?ring|clipart|clip art|vector|logo|quote|infographic|family tree|amar chitra|comic|anime|tattoo|toy|doll|statue|idol|t-shirt|tshirt|mug|meme|stock photo|icon|mandala|rangoli|madhubani|sticker|poster text|printable|template|font)", re.I)
TERMS = ["concept art", "character design", "artstation", "digital painting", "digital art", "fan art", "illustration",
         "3d character", "warrior art", "epic fantasy art", "cinematic art", "game character", "realistic art", "ai art"]
SITES = ["site:artstation.com", "site:pinterest.com", "site:deviantart.com", "site:behance.net", "site:cgsociety.org", "site:instagram.com"]

def font(s):
    try: return ImageFont.truetype("arialbd.ttf", s)
    except Exception: return ImageFont.load_default()

def tok():
    g = shutil.which("gcloud") or shutil.which("gcloud.cmd")
    return subprocess.run([g, "auth", "print-access-token"], capture_output=True, text=True, shell=False).stdout.strip()

TOKEN = [None]
def gemini(prompt, jpg_bytes, t):
    t = TOKEN[0] or t
    body = {"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(jpg_bytes).decode()}}, {"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1}}
    u = f"https://aiplatform.googleapis.com/v1/projects/{PROJ}/locations/global/publishers/google/models/gemini-3-flash-preview:generateContent"
    for a in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, json.dumps(body).encode(), {"Authorization": "Bearer " + (TOKEN[0] or t), "x-goog-user-project": PROJ, "Content-Type": "application/json"}), timeout=180)
            res = json.loads(r.read())
            txt = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"] if not p.get("thought"))
            return json.loads(txt)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503): time.sleep(30 * (a + 1)); continue
            if e.code == 401: t = tok(); TOKEN[0] = t; continue
            print("gemini http", e.code, e.read()[:300]); return []
        except Exception as e:
            print("gemini err", e); time.sleep(10)
    return []

def fetch(item):
    url, title, named = item
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://www.bing.com/"}), timeout=15).read(15_000_000)
        im = Image.open(io.BytesIO(data)); im.load()
        if min(im.size) < 500: return None
        w, h = im.size; im = im.convert("RGB"); im.thumbnail((300, 400))
        return url, title, hashlib.md5(data).hexdigest(), (w, h), im, named
    except Exception:
        return None

def main(cid):
    C = {c[0]: c for c in json.load(open(pathlib.Path(__file__).with_name("chars90.json")))}
    _, name, alias, extra = C[cid][:4]; role = C[cid][4] if len(C[cid]) > 4 else "a character of the Mahabharata"
    must = re.compile(alias, re.I)
    V = ROOT / cid / "v2"; (V / "thumbs").mkdir(parents=True, exist_ok=True); (V / "raw").mkdir(exist_ok=True)
    qs = [f"{name} Mahabharata {t}" for t in TERMS] + [f"{name} warrior armour art", f"{name} {role} concept art", f"Mahabharata {role} concept art"] + [f"{s} {name} Mahabharata" for s in SITES] + [f"{s} {name} concept art" for s in SITES[:3]] + extra
    cj = V / "candidates.json"
    if cj.exists() and "--rescore" not in sys.argv:
        cands = json.load(open(cj)); select(cid, name, V, cands); return
    seen, urls = set(), []
    for q in qs:
        for u, t in bing(q, pages=6):
            if u in seen: continue
            seen.add(u)
            s = u + " " + t
            named = bool(must.search(s))
            if not (named or EPIC.search(s)) or BADHOST.search(u) or SERIAL.search(s) or JUNK.search(s): continue
            urls.append((u, t, named))
    print(cid, "queries", len(qs), "unique", len(seen), "filtered", len(urls), flush=True)
    cands, md5s = [], set()
    with ThreadPoolExecutor(12) as ex:
        urls.sort(key=lambda x: not x[2])
        for r in ex.map(fetch, urls[:1200]):
            if r and r[2] not in md5s:
                md5s.add(r[2]); n = len(cands) + 1
                r[4].save(V / "thumbs" / f"{n:04d}.jpg", quality=80)
                cands.append({"n": n, "url": r[0], "title": r[1], "size": r[3], "named": r[5]})
    print(cid, "candidates", len(cands), flush=True)
    t = tok(); scores = {}
    prompt = (f"The grid shows numbered images found online for {name}, a character of the Mahabharata. For EVERY number shown return an object "
              '{"n":int,"kind":"concept"|"serial"|"cartoon"|"traditional"|"text"|"other","match":true|false,"q":1-10,"adds":"<=8 words"}. '
              "concept = original digital painting, 3D render or realistic/semi-realistic illustration of a character. serial = TV/film frame or photo of an actor or real person. "
              "cartoon = chibi, kids, flat vector, anime, caricature. traditional = folk/temple painting, idol, statue, sculpture, print. text = book cover, poster dominated by text, infographic. "
              f"match = a single clear character who could plausibly be {name} ({role}): right gender, age and status; false for crowds, landscapes, deities with extra arms unless {name} is one, or obviously different figures. "
              "q = usefulness as a costume/character-design reference for a realistic game character (clear face, costume, armour, jewellery, full or 3/4 body, high craft). "
              "adds = what design detail this image contributes. Return a JSON array only.")
    for i in range(0, len(cands), 20):
        chunk = cands[i:i + 20]; G = Image.new("RGB", (5 * 260, 4 * 340), (20, 20, 24)); d = ImageDraw.Draw(G)
        for k, c in enumerate(chunk):
            im = Image.open(V / "thumbs" / f"{c['n']:04d}.jpg"); im.thumbnail((256, 310))
            x, y = (k % 5) * 260, (k // 5) * 340; G.paste(im, (x + 2, y + 28)); d.rectangle([x, y, x + 70, y + 26], fill=(190, 20, 20)); d.text((x + 6, y + 2), str(c["n"]), font=font(20), fill="white")
        b = io.BytesIO(); G.save(b, "JPEG", quality=85)
        for o in gemini(prompt, b.getvalue(), t) or []:
            if isinstance(o, dict) and "n" in o: scores[int(o["n"])] = o
        if i % 200 == 0: print(cid, "scored", len(scores), flush=True)
    for c in cands: c.update(scores.get(c["n"], {}))
    json.dump(cands, open(V / "candidates.json", "w"))
    select(cid, name, V, cands)

def ahash(p):
    im = Image.open(p).convert("L").resize((12, 12)); px = list(im.getdata()); m = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > m)

def colorful(p):
    im = Image.open(p).convert("HSV").resize((40, 40)); return sum(px[1] for px in im.getdata()) / 1600 / 255

def select(cid, name, V, cands):
    good = [c for c in cands if c.get("kind") == "concept" and c.get("match") and c.get("q", 0) >= 5]
    good.sort(key=lambda c: (not c["named"], -c["q"], -min(c["size"])))
    keep, hs = [], []
    for c in good:
        tp = V / "thumbs" / f"{c['n']:04d}.jpg"
        if colorful(tp) < 0.12: continue
        h = ahash(tp)
        if any(bin(h ^ x).count("1") < 18 for x in hs): continue
        hs.append(h); keep.append(c)
    good = keep
    # serial: up to 10 from the earlier reviewed set (first entries = serial/screen refs)
    old = sorted((ROOT / cid / "raw").glob("*.jpg"), key=lambda p: int(p.stem)) or sorted((BRAIN / "scratch" / "ref_moodboards" / cid / "raw").glob("*.jpg"), key=lambda p: int(p.stem))
    ser = []
    om = {}
    for mf in (ROOT / cid / "manifest.json", BRAIN / "scratch" / "ref_moodboards" / cid / "manifest.json"):
        if mf.exists():
            try: om = {str(e.get("ref")): e for e in json.load(open(mf))}; break
            except Exception: pass
    for p in old:
        e = om.get(p.stem, {})
        ser.append(p)
        if len(ser) >= 10: break
    for f in (V / "raw").glob("*.jpg"): f.unlink()
    man = []
    for i, p in enumerate(ser, 1):
        shutil.copy(p, V / "raw" / f"{i:03d}.jpg"); man.append({"ref": i, "kind": "serial", "src": str(p)})
    def full(c):
        try:
            data = urllib.request.urlopen(urllib.request.Request(c["url"], headers={"User-Agent": UA, "Referer": "https://www.bing.com/"}), timeout=20).read(15_000_000)
            im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((1100, 1400)); return c, im
        except Exception: return c, None
    k = len(ser)
    with ThreadPoolExecutor(8) as ex:
        for c, im in ex.map(full, good[:110]):
            if im is None or k >= len(ser) + 90: continue
            k += 1; im.save(V / "raw" / f"{k:03d}.jpg", quality=88)
            man.append({"ref": k, "kind": "concept", "named": c["named"], "q": c["q"], "adds": c.get("adds", ""), "url": c["url"], "title": c["title"], "cand": c["n"]})
    json.dump(man, open(V / "manifest.json", "w"), indent=1)
    kinds = {}
    for c in cands: kinds[c.get("kind", "?")] = kinds.get(c.get("kind", "?"), 0) + 1
    print(f"DONE {cid} candidates={len(cands)} kinds={kinds} concept_kept={k - len(ser)} named_kept={sum(1 for m in man if m.get('named'))} serial={len(ser)}", flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
