#!/usr/bin/env python3
"""Download the free mocap clips picked in clip_picks.csv (Python stdlib only).

Run on sai's PC (downloads are blocked in the build sandbox):

    python fetch_free_mocap.py --out D:/mocap_free            # download
    python fetch_free_mocap.py --out D:/mocap_free --dry-run  # only show the plan

What it does
- Reads clip_picks.csv (next to this script, or --csv).
- Takes only rows whose licence_status is OK and whose url_or_how_to_get is an
  https:// address. FLAG rows (licence not on the repo list, e.g. CMU's own
  terms) are skipped unless you pass --include-flag after sai has decided.
  EXCLUDED rows are never fetched. CAPTURE rows are listed as "record it".
- Rows that need an account sign-in (Mixamo, Rokoko, ActorCore, KIT...) are
  skipped with a message: signing in is sai's own step.
- Zenodo records (https://zenodo.org/records/<id>) are resolved through the
  public Zenodo API; the archive is downloaded once and only the picked
  clip files (e.g. Heavyset_FW.bvh) are extracted.
- Writes LICENCES.txt beside the files: source, licence, URL, clips, and the
  attribution line each licence asks for.

Keep the downloaded files OUT of the public repo (the folder you give --out
should be outside the clone).
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "mocap-fetch/1.0 (python urllib)"}
SIGN_IN_HINTS = ("sign-in", "sign in", "account", "adobe id", "login", "log in")

ATTRIBUTION = {
    "100STYLE": ("100STYLE dataset by Ian Mason, Sebastian Starke and Taku Komura, "
                 "CC BY 4.0, https://zenodo.org/records/8127870 "
                 "(Real-Time Style Modelling of Human Locomotion via Feature-Wise "
                 "Transformations and Local Motion Phases, 2022)."),
    "CMU": "The data used in this project was obtained from mocap.cs.cmu.edu.",
}


def log(msg):
    print(msg, flush=True)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def needs_sign_in(row):
    how = row["url_or_how_to_get"].lower()
    return any(h in how for h in SIGN_IN_HINTS)


def direct_url(row):
    m = re.match(r"\s*(https://\S+)", row["url_or_how_to_get"])
    return m.group(1).rstrip(".,;)") if m else None


def http_get(url, dest=None, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if dest is None:
            return r.read()
        tmp = dest + ".part"
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        with open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if total:
                    print(f"\r  {done >> 20} / {total >> 20} MB", end="", flush=True)
        print()
        os.replace(tmp, dest)
        return dest


def zenodo_files(record_url):
    """Return [(filename, download_url, size)] for a zenodo record URL."""
    m = re.search(r"zenodo\.org/records?/(\d+)", record_url)
    if not m:
        return None
    api = f"https://zenodo.org/api/records/{m.group(1)}"
    data = json.loads(http_get(api).decode("utf-8"))
    out = []
    for f in data.get("files", []):
        name = f.get("key") or f.get("filename")
        link = (f.get("links") or {}).get("self") or (f.get("links") or {}).get("download")
        out.append((name, link, f.get("size", 0)))
    return out


def clip_names(clip_id):
    """'Heavyset_FW' -> candidate file names inside an archive."""
    base = clip_id.strip()
    return {base.lower() + ext for ext in (".bvh", ".fbx", ".npz", ".csv")} | {base.lower()}


def extract_clips(archive, wanted, target):
    """Extract members whose base name matches a wanted clip; nested zips too."""
    found = set()

    def walk(zf):
        for info in zf.infolist():
            base = os.path.basename(info.filename)
            if not base:
                continue
            low = base.lower()
            if low.endswith(".zip"):
                with zf.open(info) as inner:
                    data = inner.read()
                import io
                with zipfile.ZipFile(io.BytesIO(data)) as z2:
                    walk(z2)
                continue
            for clip, names in wanted.items():
                if low in names:
                    dest = os.path.join(target, base)
                    with zf.open(info) as src, open(dest, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    found.add(clip)
                    log(f"  extracted {base}")

    with zipfile.ZipFile(archive) as zf:
        walk(zf)
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--csv", default=os.path.join(HERE, "clip_picks.csv"))
    ap.add_argument("--out", default="mocap_free", help="target folder (outside the repo)")
    ap.add_argument("--dry-run", action="store_true", help="show the plan, download nothing")
    ap.add_argument("--include-flag", action="store_true",
                    help="also fetch FLAG rows (only after sai approved that licence)")
    ap.add_argument("--keep-archives", action="store_true")
    args = ap.parse_args()

    rows = read_rows(args.csv)
    allowed = {"OK"} | ({"FLAG"} if args.include_flag else set())
    jobs = {}       # url -> {"source", "licence", "clips": {clip_id: row}}
    skipped = []

    for row in rows:
        status = row["licence_status"].strip().upper()
        label = f"{row['sequence']} {row['beat']} {row['source']} {row['clip_id']}"
        if status == "EXCLUDED":
            skipped.append(f"EXCLUDED   {label}: licence not allowed, never fetched")
            continue
        if status == "CAPTURE":
            skipped.append(f"CAPTURE    {label}: record it with FreeMoCap ({row['url_or_how_to_get']})")
            continue
        if status not in allowed:
            skipped.append(f"FLAG       {label}: licence not on the repo list, sai decides "
                           f"(rerun with --include-flag once approved)")
            continue
        if needs_sign_in(row):
            skipped.append(f"SIGN-IN    {label}: needs an account sign-in, sai's step: "
                           f"{row['url_or_how_to_get']}")
            continue
        url = direct_url(row)
        if not url or "zenodo.org/record" not in url and not re.search(r"\.(zip|bvh|fbx|npz|csv)$", url, re.I):
            skipped.append(f"NO-URL     {label}: no direct download URL ({row['url_or_how_to_get']})")
            continue
        job = jobs.setdefault(url, {"source": row["source"], "licence": row["licence"], "clips": {}})
        job["clips"][row["clip_id"]] = row

    log(f"clip_picks: {len(rows)} rows, {sum(len(j['clips']) for j in jobs.values())} clips "
        f"to fetch from {len(jobs)} download(s)\n")
    for url, job in jobs.items():
        log(f"FETCH  {job['source']} [{job['licence']}] {url}")
        for clip in sorted(job["clips"]):
            log(f"       - {clip}")
    log("")
    for s in skipped:
        log("SKIP   " + s)

    if args.dry_run:
        log("\n--dry-run: nothing downloaded, nothing written.")
        return 0

    os.makedirs(args.out, exist_ok=True)
    arch_dir = os.path.join(args.out, "_archives")
    os.makedirs(arch_dir, exist_ok=True)
    got, missing = {}, []

    for url, job in jobs.items():
        target = os.path.join(args.out, re.sub(r"[^A-Za-z0-9_.-]", "_", job["source"]))
        os.makedirs(target, exist_ok=True)
        wanted = {c: clip_names(c) for c in job["clips"]}
        try:
            if "zenodo.org/record" in url:
                files = zenodo_files(url) or []
                archives = [f for f in files if f[0] and f[0].lower().endswith(".zip")]
                if not archives:
                    raise RuntimeError("no .zip file listed in the Zenodo record")
                found = set()
                for name, link, size in archives:
                    dest = os.path.join(arch_dir, name)
                    if not os.path.exists(dest):
                        log(f"downloading {name} ({size >> 20} MB) ...")
                        http_get(link, dest, timeout=600)
                    found |= extract_clips(dest, wanted, target)
                    if found >= set(wanted):
                        break
            else:
                name = os.path.basename(url.split("?")[0])
                dest = os.path.join(target if not name.lower().endswith(".zip") else arch_dir, name)
                log(f"downloading {name} ...")
                http_get(url, dest)
                found = extract_clips(dest, wanted, target) if name.lower().endswith(".zip") \
                    else set(wanted)
        except Exception as e:  # keep going with the other sources
            log(f"  FAILED {url}: {e}")
            found = set()
        got[url] = (job, found)
        missing += [f"{job['source']} {c}" for c in wanted if c not in found]

    lic_path = os.path.join(args.out, "LICENCES.txt")
    with open(lic_path, "w", encoding="utf-8") as f:
        f.write("Free mocap fetched by fetch_free_mocap.py from clip_picks.csv\n")
        f.write("Keep these files outside the public repo. Credit as below.\n\n")
        for url, (job, found) in got.items():
            f.write(f"Source:  {job['source']}\nLicence: {job['licence']}\nURL:     {url}\n")
            att = ATTRIBUTION.get(job["source"])
            if att:
                f.write(f"Credit:  {att}\n")
            f.write("Clips:\n")
            for clip, row in sorted(job["clips"].items()):
                mark = "ok" if clip in found else "MISSING"
                f.write(f"  [{mark}] {clip}  ({row['sequence']} {row['beat']}: {row['description']})\n")
            f.write("\n")
    if not args.keep_archives:
        shutil.rmtree(arch_dir, ignore_errors=True)
    log(f"\nwrote {lic_path}")
    if missing:
        log("not found (check the clip name in the archive): " + ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
