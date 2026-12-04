#!/usr/bin/env python3
"""Freesound sound picks for the catalogue (runs on the small cloud VM).

Reads the API key from the FREESOUND_KEY environment variable (never from argv, never logged).
Searches the Freesound API v2 for each term below, CC0 and CC-BY only (no NC, no Sampling+),
skips modern sounds, downloads the HQ MP3 preview of each pick (public preview URL), and
uploads the files as Nearline to <bucket>/freesound/<term folder>/<sound id>.mp3.
Writes picks/freesound_picks.csv and picks/freesound_credits_ccby.csv (author, title, url, licence).
Pace: one API call every 3 s (Freesound allows 60/min, 2,000/day); preview downloads 1 s apart.
Re-running resumes: ids already in the picks csv are skipped.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse, csv, json, os, re, subprocess, time, urllib.parse, urllib.request

TERMS = [  # (search query, how many) -> 1,500 in all
    ("battle", 120), ("sword clash", 100), ("sword", 50), ("arrow", 60), ("bow string", 30), ("shield hit", 40),
    ("war cry", 50), ("army march", 40), ("crowd cheer", 40), ("crowd", 50), ("chariot", 20), ("wooden wheel", 30),
    ("horse gallop", 60), ("horse", 60), ("horse neigh", 30), ("elephant", 60), ("elephant trumpet", 20),
    ("conch", 30), ("shell horn", 15), ("drum", 70), ("war drum", 30), ("tabla", 30), ("bell", 30), ("temple bell", 20),
    ("forest ambience", 60), ("forest birds", 40), ("jungle", 40), ("river", 50), ("stream water", 30), ("waterfall", 20),
    ("ocean waves", 30), ("rain", 40), ("thunder", 30), ("wind", 40), ("storm", 20), ("fire", 50), ("fire crackling", 30),
    ("torch", 15), ("footsteps dirt", 30), ("cattle cow", 25), ("bird song", 30), ("peacock", 10), ("crow", 10), ("chanting", 20),
]
MODERN = re.compile(r"\b(car|cars|truck|traffic|engine|motor|gun|guns|gunshot|rifle|pistol|shotgun|machine ?gun|bomb|jet|plane|airplane|helicopter|train|subway|metro|phone|cellphone|siren|alarm|computer|keyboard|electric|electronic|synth|synthesizer|techno|edm|dubstep|robot|sci-?fi|laser|radio|tv|television|city|urban|street|office|microwave|fridge|vacuum|motorcycle|bike|bicycle|tram|bus|airport|hospital|elevator|beep|glitch|ui|notification|game ?over|8-?bit|cartoon|zombie|fireworks|firework|stadium|football|soccer|basketball)\b", re.I)
LIC = {"http://creativecommons.org/publicdomain/zero/1.0/": "CC0", "https://creativecommons.org/publicdomain/zero/1.0/": "CC0",
       "http://creativecommons.org/licenses/by/4.0/": "CC-BY 4.0", "https://creativecommons.org/licenses/by/4.0/": "CC-BY 4.0",
       "http://creativecommons.org/licenses/by/3.0/": "CC-BY 3.0", "https://creativecommons.org/licenses/by/3.0/": "CC-BY 3.0"}
UA = "asset-catalogue/1.0 (Freesound API client; polite)"

def api(path, params, key):
    params = dict(params, token=key)
    url = "https://freesound.org/apiv2/" + path + "?" + urllib.parse.urlencode(params)
    for t in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            time.sleep(3); return data
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(120); continue
            if t == 3: raise
            time.sleep(15)
        except Exception:
            if t == 3: raise
            time.sleep(15)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bucket", required=True)      # gs://.../asset-catalogue
    ap.add_argument("--out", default="picks")
    ap.add_argument("--work", default="/tmp/freesound")
    ap.add_argument("--max-api-calls", type=int, default=1800)
    a = ap.parse_args()
    key = os.environ.get("FREESOUND_KEY", "").strip()
    if not key: raise SystemExit("FREESOUND_KEY not set")
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    pp = os.path.join(a.out, "freesound_picks.csv"); cp = os.path.join(a.out, "freesound_credits_ccby.csv")
    done = {}
    if os.path.exists(pp):
        for r in csv.DictReader(open(pp, encoding="utf-8")): done[r["id"]] = r
    newp, newc = not os.path.exists(pp), not os.path.exists(cp)
    pf = open(pp, "a", encoding="utf-8", newline=""); pw = csv.writer(pf)
    cf = open(cp, "a", encoding="utf-8", newline=""); cw = csv.writer(cf)
    if newp: pw.writerow(["source", "row", "id", "title", "author", "licence", "url", "duration_s", "bytes", "gcs_path", "search_term"])
    if newc: cw.writerow(["id", "title", "author", "licence", "url"])
    calls = 0
    flt = 'license:("Creative Commons 0" OR "Attribution") duration:[1 TO 600]'
    fields = "id,name,username,license,url,duration,tags,previews"
    for term, want in TERMS:
        folder = re.sub(r"\W+", "_", term).strip("_")
        have = sum(1 for r in done.values() if r["search_term"] == term)
        page = 1; batch = []
        print(f"[{term}] want {want}, have {have}", flush=True)
        while have + len(batch) < want and calls < a.max_api_calls:
            try:
                res = api("search/text/", {"query": term, "filter": flt, "fields": fields, "page_size": 150, "page": page, "sort": "rating_desc"}, key)
            except Exception as e:
                print("  search failed:", type(e).__name__, flush=True); break
            calls += 1
            for s in res.get("results", []):
                if have + len(batch) >= want: break
                sid = str(s["id"])
                if sid in done or any(b[0]["id"] == s["id"] for b in batch): continue
                lic = LIC.get(s.get("license", ""))
                if not lic: continue
                if MODERN.search(s.get("name", "") + " " + " ".join(s.get("tags", []))): continue
                prev = (s.get("previews") or {}).get("preview-hq-mp3")
                if not prev: continue
                batch.append((s, lic, prev))
            if not res.get("next"): break
            page += 1
        # download previews for this term, then one upload for the whole folder
        d = os.path.join(a.work, folder); os.makedirs(d, exist_ok=True)
        got = []
        def fetch(item):
            s, lic, prev = item
            fn = os.path.join(d, f"{s['id']}.mp3")
            if os.path.exists(fn) and os.path.getsize(fn) > 0: return (s, lic, os.path.getsize(fn))
            for t in range(3):
                try:
                    req = urllib.request.Request(prev, headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=120) as r, open(fn, "wb") as f: f.write(r.read())
                    time.sleep(0.5); return (s, lic, os.path.getsize(fn))
                except Exception:
                    time.sleep(5)
            print(f"  preview failed {s['id']}", flush=True); return None
        with ThreadPoolExecutor(4) as ex:   # 4 preview downloads at a time from the preview CDN (API calls stay 1 per 3 s)
            got = [g for g in ex.map(fetch, batch) if g]
        if not got: continue
        dest = f"{a.bucket}/freesound/{folder}"
        up = subprocess.run(["gcloud", "storage", "cp", "--storage-class=NEARLINE", "--no-user-output-enabled"] + [os.path.join(d, f"{s['id']}.mp3") for s, _, _ in got] + [dest + "/"], capture_output=True, text=True)
        if up.returncode:
            print("  upload failed:", up.stderr[-300:], flush=True); continue
        for s, lic, b in got:
            pw.writerow(["FS", 33, s["id"], s["name"], s["username"], lic, s["url"], round(s.get("duration") or 0, 1), b, f"{dest}/{s['id']}.mp3", term])
            if lic.startswith("CC-BY"): cw.writerow([s["id"], s["name"], s["username"], lic, s["url"]])
            done[str(s["id"])] = {"search_term": term}
            os.remove(os.path.join(d, f"{s['id']}.mp3"))
        pf.flush(); cf.flush()
        print(f"  {term}: +{len(got)} ({sum(b for _, _, b in got)/1e6:.1f} MB), api calls so far {calls}", flush=True)
    print("DONE picks", len(done), "api calls", calls, flush=True)

if __name__ == "__main__":
    main()
