#!/usr/bin/env python3
"""Sketchfab heritage-scan picks for the catalogue (runs on the small cloud VM).

Token comes from the SKETCHFAB_TOKEN environment variable (never argv, never logged).
Search API v3: downloadable models, licence CC0 or CC-BY only (no NC, no ND, no SA).
For each pick: GET /v3/models/<uid>/download (official download API) -> glTF archive
(zip) -> uploaded as Nearline to <bucket>/sketchfab/scan/<uid>/. Archives over 400 MB skipped.
Writes picks/sketchfab_picks.csv and picks/sketchfab_credits_ccby.csv. 3 s between API calls.
"""
import argparse, csv, json, os, re, shutil, subprocess, time, urllib.parse, urllib.request
GCLOUD = shutil.which("gcloud") or "gcloud"

TERMS = ["Hampi", "Konark", "stepwell", "Indian temple", "Hindu temple", "Ellora", "Ajanta", "Khajuraho", "Mahabalipuram",
         "Mamallapuram", "Pattadakal", "Badami", "Sanchi", "Indian sculpture", "Shiva", "Vishnu", "Ganesha", "Nandi", "Durga",
         "Hanuman", "Krishna", "Buddha statue", "Indian chariot", "temple pillar", "gopuram", "stone carving India",
         "ancient India", "Rajasthan", "Indian fort", "Chola bronze", "Indian bronze", "Indian artifact"]
MODERN = re.compile(r"\b(car|truck|gun|rifle|phone|computer|robot|sci-?fi|city|street|office|modern|lowpoly|low poly|anime|cartoon|chibi|minecraft|fortnite|game ready weapon|vehicle|bike|plane|tank|mosque|church|cathedral)\b", re.I)
LIC_OK = {"cc0": "CC0", "by": "CC-BY"}
UA = "asset-catalogue/1.0 (Sketchfab API client; polite)"

def call(url, token=None):
    h = {"User-Agent": UA}
    if token: h["Authorization"] = "Token " + token
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
                d = json.loads(r.read())
            time.sleep(3); return d
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(120); continue
            if e.code in (401, 403, 404): raise
            time.sleep(15)
        except Exception:
            if t == 3: raise
            time.sleep(15)
    raise RuntimeError("too many retries")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bucket", required=True)
    ap.add_argument("--out", default="picks")
    ap.add_argument("--work", default="/tmp/sketchfab")
    ap.add_argument("--want", type=int, default=80, help="picks wanted for this row, counting ones already taken for it")
    ap.add_argument("--row", type=int, default=14, help="catalogue row these picks fill")
    ap.add_argument("--folder", default="scan", help="bucket sub-folder under sketchfab/")
    ap.add_argument("--terms", default="", help="comma-separated search terms (default: heritage list)")
    ap.add_argument("--skip", default="", help="file of ids never to take (e.g. prune_ids.txt)")
    ap.add_argument("--name-words", default="", help="comma-separated words; the model NAME must contain one (search alone matches tags too loosely)")
    ap.add_argument("--exclude", default="", help="extra regex; a name or tag matching it is skipped")
    ap.add_argument("--category", default="", help="Sketchfab category slug to search within, e.g. animals-pets, furniture-home")
    a = ap.parse_args()
    need_words = [w.strip().lower() for w in a.name_words.split(",") if w.strip()]
    extra_ex = re.compile(a.exclude, re.I) if a.exclude else None
    terms = [t.strip() for t in a.terms.split(",") if t.strip()] or TERMS
    tok = os.environ.get("SKETCHFAB_TOKEN", "").strip()
    if not tok: raise SystemExit("SKETCHFAB_TOKEN not set")
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    pp = os.path.join(a.out, "sketchfab_picks.csv"); cp = os.path.join(a.out, "sketchfab_credits_ccby.csv")
    done = set()
    have = 0
    if os.path.exists(pp):
        for r in csv.DictReader(open(pp, encoding="utf-8")):
            done.add(r["id"])
            if str(r.get("row")) == str(a.row): have += 1
    pruned = set()
    if a.skip and os.path.exists(a.skip):
        for l in open(a.skip, encoding="utf-8"):
            q = l.rstrip("\n").split("\t")
            if len(q) >= 2 and q[0] == "sketchfab": pruned.add(q[1])
    have -= len(pruned & {r["id"] for r in csv.DictReader(open(pp, encoding="utf-8")) if str(r.get("row")) == str(a.row)}) if os.path.exists(pp) else 0
    done |= pruned
    newp, newc = not os.path.exists(pp), not os.path.exists(cp)
    pf = open(pp, "a", encoding="utf-8", newline=""); pw = csv.writer(pf)
    cf = open(cp, "a", encoding="utf-8", newline=""); cw = csv.writer(cf)
    if newp: pw.writerow(["source", "row", "id", "title", "author", "licence", "url", "bytes", "gcs_path", "search_term"])
    if newc: cw.writerow(["id", "title", "author", "licence", "url"])
    print(f"row {a.row}: have {have}, want {a.want}", flush=True)
    per = max(3, (a.want - have) // len(terms) + 2)
    for rnd in range(2):
        for term in terms:
            if have >= a.want: break
            took = 0
            for lic in ("cc0", "by"):
                if have >= a.want or took >= per: break
                params = {"type": "models", "q": term, "downloadable": "true", "license": lic, "count": 24, "sort_by": "-likeCount"}
                if a.category: params["categories"] = a.category
                q = urllib.parse.urlencode(params)
                try: res = call("https://api.sketchfab.com/v3/search?" + q)
                except Exception as e: print(f"  search failed '{term}': {type(e).__name__}", flush=True); continue
                for m in res.get("results", []):
                    if have >= a.want or took >= per: break
                    uid = m["uid"]
                    if uid in done: continue
                    text = m.get("name", "") + " " + " ".join(t.get("name", "") for t in m.get("tags", []))
                    if MODERN.search(text): continue
                    if extra_ex and extra_ex.search(text): continue
                    if need_words and not any(re.search(r"\b" + re.escape(w) + r"(s|es)?\b", m.get("name", "").lower()) for w in need_words): continue
                    size = ((m.get("archives") or {}).get("gltf") or {}).get("size") or 0
                    if size > 400e6: continue
                    try: dl = call(f"https://api.sketchfab.com/v3/models/{uid}/download", tok)
                    except Exception as e: print(f"  download api failed {uid}: {type(e).__name__}", flush=True); done.add(uid); continue
                    g = dl.get("gltf") or dl.get("glb")
                    if not g: done.add(uid); continue
                    d = os.path.join(a.work, uid); os.makedirs(d, exist_ok=True); fn = os.path.join(d, uid + ("_gltf.zip" if "gltf" in dl else ".glb"))
                    try:
                        with urllib.request.urlopen(urllib.request.Request(g["url"], headers={"User-Agent": UA}), timeout=600) as r, open(fn, "wb") as f:
                            while True:
                                b = r.read(1 << 20)
                                if not b: break
                                f.write(b)
                    except Exception as e:
                        print(f"  file download failed {uid}: {type(e).__name__}", flush=True); done.add(uid); continue
                    b = os.path.getsize(fn); dest = f"{a.bucket}/sketchfab/{a.folder}/{uid}"
                    up = subprocess.run([GCLOUD, "storage", "cp", "--storage-class=NEARLINE", "--no-user-output-enabled", fn, dest + "/"], capture_output=True, text=True)
                    os.remove(fn)
                    if up.returncode: print(f"  upload failed {uid}", flush=True); continue
                    url = m.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}"
                    author = (m.get("user") or {}).get("username", "")
                    pw.writerow(["SK", a.row, uid, m.get("name", ""), author, LIC_OK[lic], url, b, dest, term]); pf.flush()
                    if lic == "by": cw.writerow([uid, m.get("name", ""), author, "CC-BY", url]); cf.flush()
                    done.add(uid); have += 1; took += 1
                    print(f"  {have}/{a.want} {m.get('name','')[:50]} {b/1e6:.1f} MB [{LIC_OK[lic]}] ({term})", flush=True)
                    time.sleep(2)
    print("DONE", have, flush=True)

if __name__ == "__main__":
    main()
