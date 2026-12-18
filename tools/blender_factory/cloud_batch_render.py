"""VM-side batch render runner for krk-trellis-l4.

Runs a list of target IDs (CON-* / REF-*) sequentially through headless Blender,
generates filmstrips & side-by-side comparison sheets, and syncs outputs to GCS.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", default=os.environ.get("BLENDER_BIN", "blender"))
    ap.add_argument("--targets", required=True, help="Comma-separated target IDs or path to file")
    ap.add_argument("--out", required=True, help="Output root directory")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--frames", type=int, default=48)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--gcs-out", default="", help="Optional gs://.../outputs/ prefix to upload each finished target")
    ap.add_argument("--skip-existing", action="store_true")
    return ap.parse_args()


def load_targets(arg: str) -> list[str]:
    p = pathlib.Path(arg)
    if p.exists():
        return [line.strip() for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [t.strip() for t in arg.split(",") if t.strip()]


def main() -> None:
    args = parse_args()
    out_root = pathlib.Path(args.out)
    out_root.mkdir(parents=True, exist_ok=True)
    targets = load_targets(args.targets)
    run_scene_py = THIS_DIR / "run_scene.py"
    compare_py = THIS_DIR / "compare_sheet.py"

    results = []
    for idx, tid in enumerate(targets, 1):
        tdir = out_root / tid
        done_flag = tdir / "done.json"
        if args.skip_existing and done_flag.exists():
            print(f"[{idx}/{len(targets)}] Skipping {tid} (already done)")
            continue

        t0 = time.time()
        print(f"[{idx}/{len(targets)}] Rendering {tid} ({args.engine}, {args.frames}f @ {args.samples} spp)...", flush=True)
        cmd = [
            args.blender, "-b", "--python-exit-code", "1",
            "--python", str(run_scene_py), "--",
            "--target", tid,
            "--out", str(out_root),
            "--manifest", str(args.manifest),
            "--engine", args.engine,
            "--frames", str(args.frames),
            "--samples", str(args.samples),
            "--width", str(args.width),
            "--height", str(args.height),
        ]
        proc = subprocess.run(cmd, check=False)
        elapsed = round(time.time() - t0, 1)
        if proc.returncode != 0:
            print(f"[{idx}/{len(targets)}] ERROR rendering {tid} (exit {proc.returncode}) in {elapsed}s", flush=True)
            results.append({"target_id": tid, "ok": False, "elapsed_s": elapsed, "code": proc.returncode})
            continue

        subprocess.run([sys.executable, str(compare_py), str(args.manifest), str(out_root), tid], check=False)
        rec = {"target_id": tid, "ok": True, "elapsed_s": elapsed}
        done_flag.write_text(json.dumps(rec), encoding="utf-8")
        results.append(rec)
        print(f"[{idx}/{len(targets)}] Finished {tid} in {elapsed}s", flush=True)

        if args.gcs_out:
            dst = args.gcs_out.rstrip("/") + f"/{tid}/"
            subprocess.run(["gsutil", "-m", "cp", "-r", str(tdir / "*"), dst], check=False)

    summary_path = out_root / "batch_summary.json"
    summary_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("[cloud_batch_render] Summary:", json.dumps(results))


if __name__ == "__main__":
    main()
