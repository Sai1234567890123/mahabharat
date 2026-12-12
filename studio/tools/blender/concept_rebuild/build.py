"""Build and render concept rebuilds, then score their checklists.

    python3 build.py CON-0001 CON-0007 ...        # or --all, or --range 1 78
    python3 build.py CON-0001 --samples 8 --scale 50   # quick look

Output (not in git, big): $CONCEPT_OUT (default /mnt/project-files/concept-rebuild/renders)
  CON-xxxx.png            the frame (960x540)
  CON-xxxx.json           checklist result: tag coverage in frame, pass/fail per item, render seconds
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import bpy  # noqa: E402
import kit  # noqa: E402
import check  # noqa: E402
import similarity  # noqa: E402
import targets  # noqa: E402
import fcntl  # noqa: E402

SLOTS = int(os.environ.get("RENDER_SLOTS", "2"))     # renders allowed at once on this box (RAM: heroes ~3 GB each)


MIN_FREE_GB = float(os.environ.get("RENDER_MIN_FREE_GB", "7"))


def _mem_free_gb():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1e6
    except OSError:
        pass
    return 99.0


class render_slot:
    """file-lock semaphore so several agents can share the 4-core / 15 GB cloud box"""
    def __enter__(self):
        while True:
            if _mem_free_gb() < MIN_FREE_GB:       # another agent's two-hero scene is using the RAM
                time.sleep(5)
                continue
            for i in range(SLOTS):
                f = open(f"/tmp/concept_render_slot_{i}.lock", "w")
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.f = f
                    return self
                except BlockingIOError:
                    f.close()
            time.sleep(2)

    def __exit__(self, *a):
        fcntl.flock(self.f, fcntl.LOCK_UN)
        self.f.close()

OUT = pathlib.Path(os.environ.get("CONCEPT_OUT", "/mnt/project-files/concept-rebuild/renders"))
SPECS = HERE / "specs"


def load_spec(cid):
    p = SPECS / f"{cid}.py"
    spec = importlib.util.spec_from_file_location(cid.replace("-", "_"), p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(cid, samples=None, scale=100, out=OUT, skip_check=False, check_only=False):
    out.mkdir(parents=True, exist_ok=True)
    mod = load_spec(cid)
    kit.reset()
    if cid.startswith("REF"):                 # reels are vertical: the spec may still override in render_setup
        kit.DEFAULT_RES = (540, 960)
    else:
        kit.DEFAULT_RES = (960, 540)
    t0 = time.time()
    mod.build(kit)
    sc = bpy.context.scene
    if samples:
        sc.cycles.samples = samples
    sc.render.resolution_percentage = scale
    t_build = time.time() - t0
    result = {"concept_id": cid, "title": getattr(mod, "TITLE", ""), "build_s": round(t_build, 1)}
    if not skip_check:
        t1 = time.time()
        result["coverage"] = check.coverage()
        result["check_s"] = round(time.time() - t1, 1)
    sc.render.filepath = str(out / f"{cid}.png")
    sc.render.image_settings.file_format = "PNG"
    t2 = time.time()
    if check_only and (out / f"{cid}.png").exists():     # re-score an existing render (checker changed), no beauty pass
        prev = out / f"{cid}.json"
        result["render_s"] = json.loads(prev.read_text()).get("render_s") if prev.exists() else None
    else:
        bpy.ops.render.render(write_still=True)
        result["render_s"] = round(time.time() - t2, 1)
    result["samples"], result["scale"] = sc.cycles.samples, scale
    t = targets.load().get(cid, {})
    png = out / f"{cid}.png"
    if t.get("ref_sheet"):
        result["vs_reel"] = similarity.score(png, t["ref_sheet"], 10)
        if t.get("old_frame") and os.path.exists(t["old_frame"]):
            result["old_vs_reel"] = similarity.score(t["old_frame"], t["ref_sheet"], 10)
            result["vs_old_frame"] = similarity.score(png, t["old_frame"])
    result["target_cell"] = getattr(mod, "TARGET_CELL", None)
    if result["target_cell"] and t.get("ref_sheet"):
        try:
            result["vs_target_cell"] = similarity.score_cell(png, t["ref_sheet"], tuple(result["target_cell"]))
        except ValueError as e:                 # TARGET_CELL off the grid: say so instead of scoring 0
            result["vs_target_cell"] = dict(score=None, note=str(e))
    if not skip_check:
        result["checklist"] = check.score(getattr(mod, "CHECKLIST", []), result["coverage"])
        result["auto_pass"] = sum(1 for c in result["checklist"] if c["auto"] == "pass")
        result["auto_total"] = sum(1 for c in result["checklist"] if c["auto"] in ("pass", "fail"))
    if not skip_check:
        result["sanity"] = check.frame_sanity(png, result["coverage"])
        result["gate"] = ("pass" if result["sanity"]["ok"] and result["auto_pass"] == result["auto_total"]
                          and (result.get("vs_target_cell") is None or result["vs_target_cell"]["score"] >= 45) else "fail")
    result["visual"] = getattr(mod, "VISUAL", getattr(mod, "VISUAL_NOTES", ""))
    (out / f"{cid}.json").write_text(json.dumps(result, indent=1))
    print(f"[{cid}] build {result['build_s']}s render {result['render_s']}s "
          f"auto {result.get('auto_pass')}/{result.get('auto_total')} "
          f"vs_reel {result.get('vs_reel', {}).get('score')} (old frame {result.get('old_vs_reel', {}).get('score')}) "
          f"vs_target_cell {result.get('vs_target_cell', {}).get('score')} "
          f"sanity {'ok' if result.get('sanity', {}).get('ok') else result.get('sanity', {}).get('flags')} gate {result.get('gate')}",
          flush=True)
    return result


def main():
    argv = sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--range", nargs=2, type=int)
    ap.add_argument("--samples", type=int)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--preview", action="store_true", help="half size, 8 samples, written to OUT/preview")
    ap.add_argument("--check-only", action="store_true", help="rebuild the scene and re-score the existing PNG, no render")
    a = ap.parse_args(argv)
    ids = list(a.ids)
    if a.all or a.range:
        ids = sorted(p.stem for p in SPECS.glob("*-*.py"))
        if a.range:
            ids = [i for i in ids if a.range[0] <= int(i[4:]) <= a.range[1]]
    out = pathlib.Path(a.out)
    if a.preview:
        a.scale, a.samples, out = 50, 8, out / "preview"
    for cid in ids:
        if a.skip_existing and (out / f"{cid}.png").exists():
            continue
        try:
            with render_slot():
                run(cid, a.samples, a.scale, out, check_only=a.check_only)
        except Exception as e:  # keep the batch going; the failure is recorded
            import traceback
            traceback.print_exc()
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{cid}.error.txt").write_text(traceback.format_exc())
            print(f"[{cid}] FAILED: {e}", flush=True)


if __name__ == "__main__":
    main()
