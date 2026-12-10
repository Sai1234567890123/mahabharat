"""Fetch one small thumbnail per picked asset, for the asset sheet page.

Runs on sai's PC (or any box with open internet; Megascans needs gcloud with access to the bucket).
Reads the pick lists in studio/refs/asset-catalogue/ and writes OUT/<source>/<id>.jpg (160 px, JPEG q80),
then OUT/thumbs_index.csv and OUT.zip. Resumes: a thumbnail that exists is skipped.

    python tools/asset_catalogue/fetch_thumbs.py OUT_DIR [--only PH,ACG,SK,SI,QK,FS,MS] [--limit N]

Sources and how each thumbnail is found (public preview images only, nothing is downloaded in full):
  PH  Poly Haven        https://cdn.polyhaven.com/asset_img/thumbs/<id>.png
  ACG ambientCG         api v2 full_json?include=imageData -> previewImage
  SK  Sketchfab         api v3 models/<uid> -> thumbnails (public API, no token)
  SI  Smithsonian 3D    og:image of the object page
  QK  Quaternius        og:image of the pack page
  FS  Freesound         waveform PNG: API images.waveform_m if FREESOUND_KEY is set, else og:image of the sound page
  MS  Megascans/Megaplants  the preview image inside our own bucket copy (gs://.../megascans/<type>/<listing_id>/raw/),
                        read with byte ranges when it sits inside a zip. Fab pages are NOT scraped (Fab terms).
Polite: one request at a time per host, 0.5 s apart (1 s for Freesound), robots-respecting user agent.
"""
import csv, io, json, os, re, ssl, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, zipfile, struct, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PICKS = ROOT / "studio" / "refs" / "asset-catalogue"
BUCKET = "gs://mahabharat-ue-render-07zg/asset-catalogue/megascans"
UA = "mahabharat-asset-sheet/1.0 (private catalogue thumbnails)"
SIZE = 160
_last = {}
try:  # some hosts (3d.si.edu) send chains Windows' store cannot verify; certifi's bundle can
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _CTX = None


def get(url, host_gap=0.5, as_json=False, headers=None):
    host = url.split("/")[2]
    wait = _last.get(host, 0) + host_gap - time.time()
    if wait > 0: time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=40, context=_CTX) as r:
            data = r.read()
    finally:
        _last[host] = time.time()
    return json.loads(data) if as_json else data


def og_image(url, gap=0.5):
    html = get(url, gap).decode("utf-8", "ignore")
    m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', html)
    return urllib.parse.urljoin(url, m.group(1).replace("&amp;", "&")) if m else None


def save_thumb(data, dest):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((SIZE * 2, SIZE * 2))
    w, h = im.size; s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((SIZE, SIZE), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "JPEG", quality=80)


def rows(name):
    p = PICKS / name
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


# ---- per-source url finders -------------------------------------------------------------------------------
def ph(r): return get(f"https://cdn.polyhaven.com/asset_img/thumbs/{r['id']}.png?width=320&height=320")


def acg(r):
    j = get(f"https://ambientcg.com/api/v2/full_json?id={r['id']}&include=imageData", as_json=True)
    prev = j["foundAssets"][0].get("previewImage", {})
    url = next((prev[k] for k in ("256-JPG-242424", "512-JPG-242424", "256-PNG") if k in prev), None) or next(iter(prev.values()))
    return get(url)


def sk(r):
    j = get(f"https://api.sketchfab.com/v3/models/{r['id']}", as_json=True)
    imgs = sorted(j["thumbnails"]["images"], key=lambda i: abs(i["width"] - 256))
    return get(imgs[0]["url"])


def si(r):
    try:
        u = og_image(r["url"])
        if u: return get(u)
    except Exception:
        pass  # 3d.si.edu answers 403 to scripts: use the first texture of our own GLB copy instead
    for line in _gcloud(["ls", r["gcs_path"] + "/**"]).splitlines():
        if line.strip().lower().endswith(".glb"): return _glb_image(_gcloud(["cat", line.strip()], binary=True))
    return None


def _glb_image(b):
    """first embedded image of a GLB (base colour texture where the material names one)."""
    jl, = struct.unpack("<I", b[12:16]); j = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
    idx = 0
    for m in j.get("materials", []):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is not None: idx = j["textures"][t["index"]].get("source", 0); break
    bv = j["bufferViews"][j["images"][idx]["bufferView"]]
    o = bin0 + bv.get("byteOffset", 0)
    return b[o:o + bv["byteLength"]]


def qk(r):
    u = og_image(r["url"]); return get(u) if u else None


def fs(r):
    key = os.environ.get("FREESOUND_KEY")
    if key:
        j = get(f"https://freesound.org/apiv2/sounds/{r['id']}/?fields=images&token={key}", 1.0, as_json=True)
        return get(j["images"]["waveform_m"], 1.0)
    u = og_image(r["url"], 1.0)
    return get(u, 1.0) if u else None


def _gcloud(args, binary=False):
    p = subprocess.run(["gcloud", "storage", *args], capture_output=True, shell=(os.name == "nt"))
    if p.returncode: raise RuntimeError(p.stderr.decode("utf-8", "ignore")[-300:])
    return p.stdout if binary else p.stdout.decode("utf-8", "ignore")


_TOK = [None, 0]


def _token():
    if time.time() - _TOK[1] > 1800:
        p = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, shell=(os.name == "nt"))
        _TOK[0] = p.stdout.decode().strip(); _TOK[1] = time.time()
    return _TOK[0]


def _gs_get(url, headers=None):
    for attempt in range(4):
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + _token(), **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=60, context=_CTX) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 401: _TOK[1] = 0
            elif e.code < 500 and e.code != 429: raise
            if attempt == 3: raise
        except OSError:
            if attempt == 3: raise
        time.sleep(2 * (attempt + 1))


def _obj_url(gs):
    b, o = gs[5:].split("/", 1)
    return f"https://storage.googleapis.com/{b}/{urllib.parse.quote(o)}"


def _range(url, start, end):  # inclusive byte range of a bucket object
    return _gs_get(_obj_url(url), {"Range": f"bytes={start}-{end}"})


def _cat(url): return _gs_get(_obj_url(url))


_LIST = {}


def _bucket_index():
    """one paged listing of the whole megascans prefix: listing_id -> [(size, gs_url)]."""
    if _LIST: return _LIST
    b, pre = BUCKET[5:].split("/", 1); tok = ""
    while True:
        q = f"https://storage.googleapis.com/storage/v1/b/{b}/o?prefix={urllib.parse.quote(pre + '/')}&fields=nextPageToken,items(name,size)&maxResults=1000"
        j = json.loads(_gs_get(q + (f"&pageToken={urllib.parse.quote(tok)}" if tok else "")))
        for it in j.get("items", []):
            parts = it["name"][len(pre) + 1:].split("/")
            if len(parts) > 2: _LIST.setdefault(parts[1], []).append((int(it["size"]), f"gs://{b}/{it['name']}"))
        tok = j.get("nextPageToken")
        if not tok: break
    print("bucket index:", len(_LIST), "listings", flush=True)
    return _LIST


def _zip_member(url, size, want):
    """read one member of a zip in the bucket with byte ranges only (EOCD -> central dir -> local header)."""
    tail = _range(url, max(0, size - 65558), size - 1)
    i = tail.rfind(b"PK\x05\x06")
    cd_size, cd_off = struct.unpack("<II", tail[i + 12:i + 20])
    cd = _range(url, cd_off, cd_off + cd_size - 1)
    p = 0
    while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
        meth, = struct.unpack("<H", cd[p + 10:p + 12]); csize, = struct.unpack("<I", cd[p + 20:p + 24])
        n, m, k = struct.unpack("<HHH", cd[p + 28:p + 34]); loff, = struct.unpack("<I", cd[p + 42:p + 46])
        name = cd[p + 46:p + 46 + n].decode("utf-8", "ignore")
        if want(name):
            lh = _range(url, loff, loff + 29); ln, lm = struct.unpack("<HH", lh[26:30])
            raw = _range(url, loff + 30 + ln + lm, loff + 30 + ln + lm + csize - 1)
            return raw if meth == 0 else zlib.decompress(raw, -15)
        p += 46 + n + m + k
    return None


def _ue_thumb(b):
    """the editor thumbnail (256 px JPEG, stored B/R swapped) inside a .uasset header."""
    from PIL import Image
    i = -1
    while True:
        i = b.find(b"\xff\xd8\xff", i + 1)
        if i < 0: return None
        j = b.find(b"\xff\xd9", i)
        while 0 <= j < i + 300000:
            try:
                im = Image.open(io.BytesIO(b[i:j + 2])).convert("RGB"); r, g, bl = im.split()
                out = io.BytesIO(); Image.merge("RGB", (bl, g, r)).save(out, "JPEG", quality=90); return out.getvalue()
            except Exception:
                j = b.find(b"\xff\xd9", j + 1)


def _swatch(hexcol, label):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (SIZE, SIZE), hexcol); d = ImageDraw.Draw(im)
    d.rectangle((0, SIZE - 22, SIZE, SIZE), fill=(0, 0, 0)); d.text((4, SIZE - 18), label[:26], fill=(255, 255, 255))
    out = io.BytesIO(); im.save(out, "JPEG", quality=90); return out.getvalue()


def _avg(j):
    """the scan's average colour; the top-level value is #000000 on many scans, the basecolor map's is not."""
    c = j.get("averageColor") or "#000000"
    if c.lower() in ("#000000", "#ffffff"):
        c = next((m.get("averageColor") for m in j.get("maps", []) if m.get("type") in ("albedo", "basecolor")
                  and m.get("averageColor")), c)
    return c if c.lower() != "#000000" else "#777777"


SWATCH = set()  # ids whose image is only a colour swatch (no thumbnail stored for them)


def ms(r):
    """Megascans: the colour-texture thumbnail UE saved in our bucket copy (uasset/), read with a byte range.
    Surfaces and decals carry none, so they get a swatch of the scan's average colour from its json."""
    objs = _bucket_index().get(r["listing_id"], [])
    if not objs: return None  # not installed yet
    tex = sorted((u for sz, u in objs if re.search(r"/T_[^/]*_B\.uasset$", u)), key=len)
    for u in tex[:2]:
        d = _ue_thumb(_range(u, 0, 99999))
        if d: return d
    for sz, u in objs:
        if re.search(r"/raw/.*/[^/_]+\.json$", u) and sz < 200000:
            j = json.loads(_cat(u)); SWATCH.add(r["listing_id"])
            return _swatch(_avg(j), r.get("title", ""))
    for sz, u in objs:
        if u.lower().endswith(".zip"):
            d = _zip_member(u, sz, lambda n: n.endswith(".json") and "/" not in n)
            if d:
                SWATCH.add(r["listing_id"])
                return _swatch(_avg(json.loads(d)), r.get("title", ""))
    return None


SOURCES = {
    "PH": ("polyhaven_picks.csv", "id", ph), "ACG": ("ambientcg_picks.csv", "id", acg),
    "SK": ("sketchfab_picks.csv", "id", sk), "SI": ("smithsonian_picks.csv", "id", si),
    "QK": ("quaternius_picks.csv", "id", qk), "FS": ("freesound_picks.csv", "id", fs),
    "MS": ("megascans_picks.csv", "listing_id", ms), "MP": ("megaplants_picks.csv", "listing_id", ms),
}


def main():
    out = Path(sys.argv[1]); only = None; limit = 0
    if "--only" in sys.argv: only = sys.argv[sys.argv.index("--only") + 1].split(",")
    if "--limit" in sys.argv: limit = int(sys.argv[sys.argv.index("--limit") + 1])
    log = open(out / "fetch_log.txt", "a", encoding="utf-8") if out.mkdir(parents=True, exist_ok=True) is None else None
    for code, (fn, key, finder) in SOURCES.items():
        if only and code not in only: continue
        done = ok = miss = 0
        if code in ("MS", "MP"):  # bucket reads: no host to be polite to, run 8 at a time
            from concurrent.futures import ThreadPoolExecutor
            todo = [r for r in rows(fn) if not (out / code / f"{r[key]}.jpg").exists() and not (out / code / f"{r[key]}.miss").exists()]
            if limit: todo = todo[:limit]
            _bucket_index()

            def one(r):
                dest = out / code / f"{r[key]}.jpg"
                try:
                    data = finder(r)
                    if not data: raise RuntimeError("not in bucket" if not _LIST.get(r[key]) else "no thumbnail or json found")
                    save_thumb(data, dest)
                    if r[key] in SWATCH: (out / code / f"{r[key]}.swatch").write_text("", encoding="utf-8")
                    return True
                except Exception as e:
                    (out / code).mkdir(parents=True, exist_ok=True)
                    (out / code / f"{r[key]}.miss").write_text(str(e)[:300], encoding="utf-8")
                    log.write(f"{code}\t{r[key]}\t{str(e)[:200]}\n"); log.flush(); return False
            with ThreadPoolExecutor(8) as ex:
                for k, good in enumerate(ex.map(one, todo), 1):
                    ok += good; miss += not good
                    if k % 50 == 0: print(code, k, "tried", ok, "ok", miss, "missing", flush=True)
            print(code, "finished:", ok, "new thumbs,", miss, "missing", flush=True)
            continue
        for r in rows(fn):
            dest = out / code / f"{r[key]}.jpg"
            if dest.exists() or (out / code / f"{r[key]}.miss").exists(): continue
            if limit and done >= limit: break
            done += 1
            try:
                data = finder(r)
                if data:
                    save_thumb(data, dest); ok += 1
                    if r[key] in SWATCH: (out / code / f"{r[key]}.swatch").write_text("", encoding="utf-8")
                else: raise RuntimeError("no preview found")
            except Exception as e:
                miss += 1; (out / code).mkdir(parents=True, exist_ok=True)
                (out / code / f"{r[key]}.miss").write_text(str(e)[:300], encoding="utf-8")
                log.write(f"{code}\t{r[key]}\t{str(e)[:200]}\n"); log.flush()
            if done % 50 == 0: print(code, done, "tried", ok, "ok", miss, "missing", flush=True)
        print(code, "finished:", ok, "new thumbs,", miss, "missing", flush=True)
    with open(out / "thumbs_index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["source", "id", "file", "kind"])
        for p in sorted(out.glob("*/*.jpg")):
            kind = "swatch" if p.with_suffix(".swatch").exists() else "thumb"
            w.writerow([p.parent.name, p.stem, f"{p.parent.name}/{p.name}", kind])
    with zipfile.ZipFile(str(out) + ".zip", "w", zipfile.ZIP_STORED) as z:
        for p in sorted(out.rglob("*")):
            if p.is_file() and p.suffix in (".jpg", ".csv", ".txt"): z.write(p, p.relative_to(out))
    print("zip:", str(out) + ".zip")


if __name__ == "__main__":
    main()
