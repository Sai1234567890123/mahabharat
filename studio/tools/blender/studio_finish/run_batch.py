"""Run finish_asset.py over a batch list, sharing a fixed number of CPU slots with every other runner on the machine.

python3 run_batch.py --list batch_03.txt [--only ID,ID] [--override-file overrides.json] [--slots 4]
Each list line: <repo-relative glb path> <category>. Outputs go to $SF_OUT/assets/<category>/<ID>/.
"""
import argparse, fcntl, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
PY = os.environ.get("SF_PY", "/home/user/venvs/bpy/bin/python")
OUT = os.environ.get("SF_OUT", "/mnt/project-files/studio-finish")
LOCKDIR = "/tmp/sf_slots"

ap = argparse.ArgumentParser()
ap.add_argument("--list", required=True)
ap.add_argument("--only", default="")
ap.add_argument("--override-file", default="")
ap.add_argument("--slots", type=int, default=int(os.environ.get("SF_SLOTS", "4")))
ap.add_argument("--force", action="store_true", help="re-run even if a report exists")
a = ap.parse_args()
os.makedirs(LOCKDIR, exist_ok=True)
ov = json.load(open(a.override_file)) if a.override_file else {}
only = set(x for x in a.only.split(",") if x)


def asset_id(path):
    s = os.path.splitext(os.path.basename(path))[0]
    return s[3:] if s.startswith("SM_") else s


def slot():
    while True:
        for i in range(a.slots):
            f = open(os.path.join(LOCKDIR, f"{i}.lock"), "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(0.5)


done = fail = 0
for line in open(a.list):
    if not line.strip() or line.startswith("#"):
        continue
    path, cat = line.split()[:2]
    aid = asset_id(path)
    if only and aid not in only:
        continue
    out = os.path.join(OUT, "assets", cat, aid)
    rep = os.path.join(out, f"{aid}_report.json")
    if os.path.exists(rep) and not a.force and aid not in ov:
        done += 1
        continue
    lk = slot()
    try:
        cmd = [PY, "-I", os.path.join(HERE, "finish_asset.py"), "--", "--in", os.path.join(REPO, path), "--out", out,
               "--id", aid, "--category", cat, "--override", json.dumps(ov.get(aid, {}))]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        ok = r.returncode == 0 and os.path.exists(rep)
        if not ok:
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, f"{aid}_error.txt"), "w").write(r.stdout[-4000:] + "\n---\n" + r.stderr[-4000:])
        print(("OK  " if ok else "ERR ") + aid, flush=True)
        done += ok; fail += (not ok)
    finally:
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()
print(f"BATCH DONE ok={done} err={fail}")
