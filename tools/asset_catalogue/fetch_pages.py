#!/usr/bin/env python3
"""Polite page saver for the free-asset catalogue research link lists.

Reads research/P*_links.csv / P01_adi_sources.csv (column `url`), and saves each
page once, as-is, for later offline reading. Rules it keeps:
  * obeys robots.txt for every host (skips disallowed URLs, honours Crawl-delay)
  * one request at a time per host, at least --delay seconds apart (default 4 s)
  * at most --hosts hosts in parallel (default 6)
  * generic User-Agent, no cookies, no logins, no form posts, no retries on 4xx
  * only text/html, text/plain, application/pdf, epub, json; max 25 MB per file
  * skips Fab / Quixel / UE Marketplace (their terms bar scraping):
    the catalogue lists those, it never downloads assets
Output: <out>/<parva>/<sha1>.<ext> plus <out>/manifest.csv (url, status, type,
bytes, file, reason). Re-running resumes; finished URLs are skipped.
"""
import argparse, csv, glob, hashlib, os, sys, threading, time, queue
import urllib.parse, urllib.request, urllib.robotparser
from collections import defaultdict

UA = "asset-catalogue-research/1.0 (text archive; polite; robots.txt respected)"
OK_TYPES = ("text/html", "text/plain", "application/pdf", "application/epub+zip",
            "application/json", "application/xhtml+xml")
SKIP_HOSTS = ("fab.com", "quixel.com", "megascans", "unrealengine.com/marketplace")
MAX_BYTES = 25 * 1024 * 1024

def host_of(u): return urllib.parse.urlsplit(u).netloc.lower()

class Host:
    def __init__(self, h, delay):
        self.h, self.delay, self.last, self.rp = h, delay, 0.0, None
    def robots(self, scheme):
        if self.rp is False: return None
        if self.rp is None:
            rp = urllib.robotparser.RobotFileParser()
            try:
                req = urllib.request.Request(f"{scheme}://{self.h}/robots.txt", headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=20) as r:
                    rp.parse(r.read().decode("utf-8", "replace").splitlines())
            except urllib.error.HTTPError as e:
                rp.parse([] if e.code in (404, 410) else ["User-agent: *", "Disallow: /"])
            except Exception:
                rp = None  # robots.txt unreachable: skip this host for now, retry on a later run
                self.rp = False
                return None
            cd = rp.crawl_delay(UA) or rp.crawl_delay("*")
            if cd: self.delay = max(self.delay, float(cd))
            self.rp = rp
        return self.rp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lists", required=True, help="folder with P*_links.csv")
    ap.add_argument("--out", required=True)
    ap.add_argument("--delay", type=float, default=4.0)
    ap.add_argument("--hosts", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    man_path = os.path.join(a.out, "manifest.csv")
    done = set()
    if os.path.exists(man_path):
        # finished = saved, or a final answer (robots no, 4xx, skipped); network errors get retried
        done = {r["url"] for r in csv.DictReader(open(man_path, encoding="utf-8"))
                if r["status"] == "200" or r["reason"] in ("robots.txt disallows", "store/asset host: listed only", "type skipped", "too large")
                or (r["status"].isdigit() and 400 <= int(r["status"]) < 500 and r["status"] != "429")}
    jobs = defaultdict(list)
    files = sorted(glob.glob(os.path.join(a.lists, "P*_links.csv")) + glob.glob(os.path.join(a.lists, "P01_*sources.csv")))
    seen = set()
    for f in files:
        parva = os.path.basename(f).split("_")[0]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            u = (r.get("url") or "").strip()
            if not u.startswith("http") or u in done or u in seen: continue
            seen.add(u); jobs[host_of(u)].append((parva, u))
    print(f"{sum(map(len, jobs.values()))} URLs on {len(jobs)} hosts to fetch", flush=True)
    lock = threading.Lock()
    man_new = not os.path.exists(man_path)
    mf = open(man_path, "a", encoding="utf-8", newline=""); mw = csv.writer(mf)
    if man_new: mw.writerow(["url", "parva", "status", "type", "bytes", "file", "reason"])
    hq = queue.Queue()
    for h in sorted(jobs, key=lambda h: -len(jobs[h])): hq.put(h)
    def log(*row):
        with lock: mw.writerow(row); mf.flush()
    def worker():
        while True:
            try: h = hq.get_nowait()
            except queue.Empty: return
            hs = Host(h, a.delay)
            for parva, u in jobs[h]:
                if any(s in u.lower() for s in SKIP_HOSTS):
                    log(u, parva, "", "", 0, "", "store/asset host: listed only"); continue
                sp = urllib.parse.urlsplit(u)
                rp = hs.robots(sp.scheme)
                if rp is None:
                    log(u, parva, "", "", 0, "", "robots.txt unreachable (retry later)"); continue
                try: allowed = rp.can_fetch(UA, u)
                except Exception: allowed = False
                if not allowed:
                    log(u, parva, "", "", 0, "", "robots.txt disallows"); continue
                wait = hs.last + hs.delay - time.time()
                if wait > 0: time.sleep(wait)
                hs.last = time.time()
                try:
                    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "text/html,application/pdf;q=0.9,*/*;q=0.5"})
                    with urllib.request.urlopen(req, timeout=40) as r:
                        ct = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                        if not ct.startswith(OK_TYPES):
                            log(u, parva, r.status, ct, 0, "", "type skipped"); continue
                        body = r.read(MAX_BYTES + 1)
                        if len(body) > MAX_BYTES:
                            log(u, parva, r.status, ct, len(body), "", "too large"); continue
                    ext = {"application/pdf": "pdf", "application/epub+zip": "epub", "application/json": "json", "text/plain": "txt"}.get(ct, "html")
                    d = os.path.join(a.out, parva); os.makedirs(d, exist_ok=True)
                    fn = os.path.join(parva, hashlib.sha1(u.encode()).hexdigest()[:16] + "." + ext)
                    open(os.path.join(a.out, fn), "wb").write(body)
                    log(u, parva, 200, ct, len(body), fn, "")
                except urllib.error.HTTPError as e:
                    log(u, parva, e.code, "", 0, "", "http error")
                    if e.code == 429: hs.delay *= 2
                except Exception as e:
                    log(u, parva, "", "", 0, "", type(e).__name__)
    ts = [threading.Thread(target=worker) for _ in range(a.hosts)]
    [t.start() for t in ts]; [t.join() for t in ts]
    mf.close(); print("done", flush=True)

if __name__ == "__main__":
    main()
