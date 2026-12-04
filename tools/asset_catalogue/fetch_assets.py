#!/usr/bin/env python3
"""Open-licence asset copier for the catalogue (runs on the small cloud VM).

Sources, each through its official public API or download page only:
  ACG  ambientCG          api/v2/full_json            CC0   surfaces, 4K-JPG zip (2K if no 4K)
  PH   Poly Haven         api.polyhaven.com           CC0   models (4k glTF + textures), HDRIs (4k .hdr)
  SI   Smithsonian 3D     3d-api.si.edu file search   Smithsonian Open Access 3D (CC0) glb, best quality
  QK   Quaternius         pack page -> Google Drive   CC0   whole pack folder (gdown)
For every catalogue.json row with one of these src codes it picks assets matching the
row's search terms up to the row's count (no repeats, nothing modern), downloads each,
uploads it as Nearline to <bucket>/<source>/<type>/<asset id>/, checks the byte count,
deletes the local copy, and appends a line to picks/<source>_picks.csv.
2-4 s between API calls. Re-running resumes (ids already in the picks csv are skipped).
"""
import argparse, csv, glob, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request

UA = "asset-catalogue/1.0 (CC0 asset archive; polite)"
MODERN = re.compile(r"asphalt|concrete|cement|\btiles?\b|\btiled\b|\broads?\b|pavement|paving|\bpaint|metal sheet|sheet metal|corrugated|rebar|graffiti|tarmac|brick|plastic|\bcars?\b|sidewalk|\bcurbs?\b|\bkerbs?\b|industrial|asbestos|styrofoam|cardboard|\btyres?\b|\btires?\b|traffic|manhole|drywall|linoleum|carpet tile|vinyl|chrome|\bsteel\b|alumini?um|garage|parking|\burban\b|\bstreets?\b|modern|\bpipes?\b|\bcables?\b|\bfences?\b|\bbarriers?\b|\bpallets?\b|\bcrates?\b|\bbottles?\b|\bcans?\b|\btrash\b|garbage|\bbins?\b|office|computer|phone|electric|\bsofa\b|\bcouch\b|\bdesk\b|lamp ?post|street ?light|\bcity\b|\bcafe\b|kitchen|bathroom|toilet|\bgun\b|rifle|\bcar\b|\btruck\b|\bbike\b|bicycle|helmet|\bshoe\b|sneaker|\bcamera\b|\bpc\b|\btv\b", re.I)
# rows whose catalogue search field is empty, or too narrow to fill the count
FALLBACK = {
    "ACG": ["stone", "rock", "wood", "fabric", "leather", "wicker", "ground", "sand", "marble polished"],
    "PH": ["wooden", "wood", "basket", "pot", "vase", "jar", "bowl", "rock", "log", "stump", "boulder", "ancient", "statue", "column"],
    "PH_hdri": ["sunrise", "sunset", "overcast", "night", "storm", "desert", "field", "meadow", "mountain", "forest", "cloudy", "clear sky"],
    "SI": ["sculpture", "statue", "vessel", "shell", "jewelry", "bowl", "bronze", "buddha", "hindu", "temple", "goddess", "god"],
}
ROW_TERMS = {45: ["marble polished", "marble", "water"], 74: ["sunset", "evening", "dusk"], 61: ["cow", "bull", "cattle"]}
ROW_FALLBACK = {18: ["fabric", "cloth", "leather", "wicker", "rope", "straw", "fur"], 45: ["stone", "marble"]}
QK_PACKS = {"ultimateanimatedanimals": "https://quaternius.com/packs/ultimateanimatedanimals.html"}

def get(url, tries=3):
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if t == tries - 1: raise
            time.sleep(10)
def getj(url):
    b = get(url); time.sleep(3); return json.loads(b)

def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    time.sleep(2)
    return os.path.getsize(path)

def sh(*a):
    return subprocess.run(list(a), capture_output=True, text=True)

def upload(local_dir, dest):
    # one gcloud call to copy, one to list sizes (each CLI start costs seconds on a small VM)
    r = sh("gcloud", "storage", "cp", "-r", "--storage-class=NEARLINE", "--no-user-output-enabled", *sorted(glob.glob(local_dir + "/*")), dest + "/")
    if r.returncode: return -1
    d = sh("gcloud", "storage", "du", "-s", dest)
    try: return int(d.stdout.split()[0])
    except Exception: return -1

def local_bytes(d):
    return sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(d) for f in fs)

def words_match(term, text):
    return all(w in text for w in term.lower().split())

# ---------- candidate generators: yield dicts {id,title,text,licence,url,files:[(url,relpath,size)]} ----------
def acg_candidates(term):
    off = 0
    while off < 400:
        q = urllib.parse.urlencode({"type": "Material", "q": term, "limit": 100, "offset": off, "sort": "Popular", "include": "downloadData,tagData"})
        j = getj("https://ambientcg.com/api/v2/full_json?" + q)
        found = j.get("foundAssets") or []
        for a in found:
            dl = (((a.get("downloadFolders") or {}).get("default") or {}).get("downloadFiletypeCategories") or {}).get("zip", {}).get("downloads", [])
            pick = next((d for d in dl if d.get("attribute") == "4K-JPG"), None) or next((d for d in dl if d.get("attribute") == "2K-JPG"), None)
            if not pick: continue
            yield {"id": a["assetId"], "title": a.get("displayName") or a["assetId"], "text": " ".join([a["assetId"], a.get("displayName") or "", " ".join(a.get("tags") or []), a.get("displayCategory") or ""]).lower(),
                   "licence": "CC0", "url": "https://ambientcg.com/a/" + a["assetId"], "files": [(pick["downloadLink"], pick["fileName"], pick.get("size") or 0)]}
        if len(found) < 100: break
        off += 100

PH_CACHE = {}
def ph_index(kind):
    if kind not in PH_CACHE: PH_CACHE[kind] = getj("https://api.polyhaven.com/assets?t=" + kind)
    return PH_CACHE[kind]
def ph_candidates(term, kind):
    idx = ph_index(kind)
    for pid, a in sorted(idx.items(), key=lambda kv: -kv[1].get("download_count", 0)):
        text = " ".join([pid.replace("_", " "), a.get("name", ""), " ".join(a.get("tags", [])), " ".join(a.get("categories", []))]).lower()
        if not words_match(term, text): continue
        files = []
        try:
            fj = getj("https://api.polyhaven.com/files/" + pid)
            if kind == "hdris":
                res = fj["hdri"].get("4k") or fj["hdri"].get("2k")
                h = res["hdr"]; files = [(h["url"], os.path.basename(urllib.parse.urlsplit(h["url"]).path), h.get("size", 0))]
            else:
                g = fj["gltf"].get("4k") or fj["gltf"].get("2k")
                m = g["gltf"]; files = [(m["url"], os.path.basename(urllib.parse.urlsplit(m["url"]).path), m.get("size", 0))]
                for rel, inc in (m.get("include") or {}).items(): files.append((inc["url"], rel, inc.get("size", 0)))
        except Exception:
            continue
        yield {"id": pid, "title": a.get("name", pid), "text": text, "licence": "CC0", "url": "https://polyhaven.com/a/" + pid, "files": files}

def si_candidates(term):
    q = urllib.parse.urlencode({"q": term, "file_type": "glb", "rows": 100})
    j = getj("https://3d-api.si.edu/api/v1.0/content/file/search?" + q)
    best = {}
    rank = {"High": 4, "Medium": 3, "Low": 2, "Thumb": 1}
    for r in j.get("rows", []):
        c = r.get("content", {}); pkg = c.get("model_url", "")
        if c.get("usage") != "Web3D" or not pkg: continue
        k = rank.get(c.get("quality"), 0)
        if pkg not in best or k > best[pkg][0]: best[pkg] = (k, r.get("title", ""), c["uri"])
    for pkg, (k, title, uri) in best.items():
        pid = pkg.split(":")[-1]
        yield {"id": pid, "title": title, "text": title.lower(), "licence": "CC0 (Smithsonian Open Access 3D)", "url": "https://3d.si.edu/object/3d/" + pid,
               "files": [(uri, os.path.basename(urllib.parse.urlsplit(uri).path), 0)]}

# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogue", required=True)
    ap.add_argument("--bucket", required=True)          # gs://.../asset-catalogue
    ap.add_argument("--out", default="picks")
    ap.add_argument("--work", default="/tmp/assets")
    ap.add_argument("--sources", default="ACG,PH,SI,QK")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = json.load(open(a.catalogue, encoding="utf-8"))["rows"]
    srcname = {"ACG": "ambientcg", "PH": "polyhaven", "SI": "smithsonian", "QK": "quaternius"}
    hdr = ["source", "row", "parvas", "id", "title", "type", "licence", "url", "bytes", "gcs_path", "search_term"]
    for src in a.sources.split(","):
        path = os.path.join(a.out, srcname[src] + "_picks.csv")
        done = {}
        if os.path.exists(path):
            for r in csv.DictReader(open(path, encoding="utf-8")): done[r["id"]] = r
        new = not os.path.exists(path)
        f = open(path, "a", encoding="utf-8", newline=""); w = csv.writer(f)
        if new: w.writerow(hdr); f.flush()
        taken = set(done)
        for i, r in enumerate(rows, 1):
            if r.get("src") != src: continue
            want = int(r.get("count") or 0)
            have = sum(1 for x in done.values() if x["row"] == str(i))
            terms = ROW_TERMS.get(i) or [t.strip() for t in (r.get("search") or "").split(",") if t.strip()]
            if src == "PH" and r["type"] == "hdri": terms = [t.lower().replace("hdri", "").strip() or "sky" for t in terms] + FALLBACK["PH_hdri"]
            else: terms = terms + ROW_FALLBACK.get(i, FALLBACK.get(src, []))
            print(f"[{src}] row {i} {r['type']} '{r['item'][:50]}': want {want}, have {have}", flush=True)
            if src == "QK":
                if have: continue
                for pack, page in QK_PACKS.items():
                    if pack in done: print("  pack", pack, "already copied (shared with an earlier row)"); continue
                    html = get(page).decode("utf-8", "replace"); time.sleep(3)
                    m = re.search(r"https://drive\.google\.com/drive/folders/[\w-]+", html)
                    if not m: print("  no Drive link on", page); continue
                    d = os.path.join(a.work, pack); shutil.rmtree(d, ignore_errors=True)
                    g = sh("gdown", "--folder", "--quiet", m.group(0), "-O", d)
                    if not os.path.isdir(d) or not local_bytes(d): print("  gdown failed:", g.stderr[-400:]); continue
                    if g.returncode: print("  gdown warning (kept what downloaded):", g.stderr[-200:])
                    lb = local_bytes(d); dest = f"{a.bucket}/{srcname[src]}/pack/{pack}"
                    gb = upload(d, dest)
                    if gb != lb: print(f"  upload check failed {pack}: {lb} vs {gb}"); continue
                    nfiles = sum(len(fs) for _, _, fs in os.walk(d))
                    w.writerow([src, i, r.get("parvas", ""), pack, f"{pack} ({nfiles} files)", "pack", "CC0", page, lb, dest, "pack"]); f.flush()
                    done[pack] = {"row": str(i)}; shutil.rmtree(d, ignore_errors=True)
                    print(f"  pack {pack}: {nfiles} files, {lb/1e6:.1f} MB", flush=True)
                continue
            kind = "hdris" if r["type"] == "hdri" else "models"
            for t in terms:
                if have >= want: break
                try:
                    gen = acg_candidates(t) if src == "ACG" else ph_candidates(t, kind) if src == "PH" else si_candidates(t)
                    for c in gen:
                        if have >= want: break
                        if c["id"] in taken or MODERN.search(c["title"] + " " + c["text"]): continue
                        if src == "SI" and not words_match(t, c["title"].lower()): continue
                        taken.add(c["id"])
                        d = os.path.join(a.work, c["id"]); shutil.rmtree(d, ignore_errors=True)
                        try:
                            for url, rel, _ in c["files"]: download(url, os.path.join(d, rel))
                        except Exception as e:
                            print(f"  download failed {c['id']}: {e}", flush=True); shutil.rmtree(d, ignore_errors=True); continue
                        lb = local_bytes(d); dest = f"{a.bucket}/{srcname[src]}/{r['type']}/{c['id']}"
                        gb = upload(d, dest)
                        shutil.rmtree(d, ignore_errors=True)
                        if gb != lb: print(f"  upload check failed {c['id']}: {lb} vs {gb}", flush=True); continue
                        w.writerow([src, i, r.get("parvas", ""), c["id"], c["title"], r["type"], c["licence"], c["url"], lb, dest, t]); f.flush()
                        done[c["id"]] = {"row": str(i)}; have += 1
                        print(f"  {have}/{want} {c['id']} {lb/1e6:.1f} MB ({t})", flush=True)
                except Exception as e:
                    print(f"  term '{t}' failed: {e}", flush=True)
            print(f"  row {i}: {have}/{want}", flush=True)
        f.close()

if __name__ == "__main__":
    main()
