#!/usr/bin/env python3
"""Checks what an overnight render run wrote, job by job, and writes verify.md (and verify.json) next to state.json.

  python verify_renders.py [--queue render_queue.json] [--settings FILE] [--out-root DIR] [--only A06,A02]
                           [--every N] [--out verify.md]
  python render_queue_dispatcher.py verify ...        (the same; `report` runs it too and puts the result in report.md)

Per job, from the queue and the run's state.json:
  frames     Blender jobs: every frame of the render step's range is there (frame count = dur x fps, the benchmark
             is the first 24), none is empty or unreadable, all have the size the job asked for (1920x1080 for 16:9
             finals, 1080x1920 for --aspect 9:16) and the right shape.
  pixels     no frame is fully black, fully white or one flat colour, no float frame holds NaN, and a frame that is
             mostly magenta (Blender's "texture missing" pink) is flagged. Needs Pillow; without it this check is
             skipped and verify.md says so (the size check still runs: it reads the PNG header itself).
  videos     *.mp4/*.mov/*.webm in the job folder (the A06 web preview, image-to-video takes): length against dur x fps
             (an image-to-video take against its model's frame count), size and shape, with ffprobe when it is
             installed (else skipped, with a note).
  assemble   the shot .blend an assemble job made exists and is a Blender file.
Verdicts: OK, WARN (look at it), FAIL (re-render or tell sai), PARTIAL (job not finished; counts only), SKIP (nothing
to check yet). Exit code 1 when any job FAILs. Nothing is changed, moved or deleted.

Standard library only; Pillow and ffprobe are optional.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import render_queue_dispatcher as rq  # noqa: E402

try:
    from PIL import Image
    HAVE_PIL = True
except ImportError:                                    # Naveen's Python may not have Pillow: pixels are skipped
    Image = None
    HAVE_PIL = False

VIDEO_EXT = (".mp4", ".mov", ".webm", ".mkv")
ASPECT = {"16:9": 16 / 9, "9:16": 9 / 16}


# ----------------------------------------------------------------------------------------------------------- helpers
def ranges(nums: list) -> str:
    """[1,2,3,7,9,10] -> '1-3, 7, 9-10'"""
    out, nums = [], sorted(nums)
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ", ".join(out)


def png_size(path) -> tuple[int, int] | None:
    """(width, height) from a PNG's header, or None when the file is not a whole PNG header"""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def is_blend(path) -> bool:
    """a .blend file: plain (BLENDER), zstd-compressed (Blender 3+) or gzip-compressed (older)"""
    try:
        with open(path, "rb") as f:
            head = f.read(7)
    except OSError:
        return False
    return head.startswith(b"BLENDER") or head[:4] == b"\x28\xb5\x2f\xfd" or head[:2] == b"\x1f\x8b"


def frame_path(pattern: str, frame: int, ext: str = ".png") -> str:
    """Blender's -o pattern: the run of # becomes the zero-padded frame number, then the file type's extension"""
    m = re.search(r"#+", pattern)
    if not m:
        return f"{pattern}{frame:04d}{ext}"
    n = len(m.group(0))
    return pattern[:m.start()] + f"{frame:0{n}d}" + pattern[m.end():] + ext


def pixel_problems(path) -> list:
    """what is wrong with one frame's pixels ([] when fine); needs Pillow"""
    try:
        with Image.open(path) as im:
            im.load()
            if im.mode in ("F", "I", "I;16", "I;16B", "I;16L"):
                lo, hi = im.getextrema()
                if any(isinstance(v, float) and (math.isnan(v) or math.isinf(v)) for v in (lo, hi)):
                    return ["NaN or infinite pixels"]
                im = im.convert("F").point(lambda v: v / (65535.0 if hi > 255 else 255.0) * 255.0).convert("L")
            rgb = im.convert("RGB")
    except Exception as e:                                      # truncated, half-written, not an image
        return [f"unreadable ({e.__class__.__name__})"]
    small = rgb.reduce(max(1, min(rgb.size) // 64)) if min(rgb.size) >= 128 else rgb
    ext = small.getextrema()                                     # ((rmin, rmax), (gmin, gmax), (bmin, bmax))
    if all(hi <= 3 for _, hi in ext):
        return ["fully black"]
    if all(lo >= 252 for lo, _ in ext):
        return ["fully white"]
    raw = small.tobytes()
    n = max(len(raw) // 3, 1)
    pink = sum(1 for i in range(0, len(raw) - 2, 3) if raw[i] > 230 and raw[i + 1] < 30 and raw[i + 2] > 230) / n
    if pink >= 0.2:
        return [f"{pink:.0%} magenta (Blender's missing-texture pink)"]
    if all(hi - lo <= 2 for lo, hi in ext):
        return [f"one flat colour {tuple(lo for lo, _ in ext)}"]
    return []


def ffprobe(path: str, exe: str | None) -> dict | None:
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,nb_frames,avg_frame_rate:format=duration", "-of", "json", str(path)],
                           capture_output=True, text=True, timeout=60)
        d = json.loads(r.stdout or "{}")
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return {"error": "ffprobe failed"}
    st = (d.get("streams") or [{}])[0]
    try:
        dur = float((d.get("format") or {}).get("duration"))
    except (TypeError, ValueError):
        dur = None
    if not st and dur is None:
        return {"error": (r.stderr or "no video stream").strip()[:200]}
    return {"duration": dur, "width": st.get("width"), "height": st.get("height"),
            "nb_frames": int(st["nb_frames"]) if str(st.get("nb_frames", "")).isdigit() else None}


def shape_problem(w: int, h: int, aspect: str, tol: float) -> str:
    want = ASPECT.get(aspect or "16:9")
    if not (w and h) or want is None:
        return ""
    got = w / h
    if abs(got - want) / want > tol:
        return f"{w}x{h} is not {aspect} ({got:.3f}, want {want:.3f})"
    return ""


# --------------------------------------------------------------------------------------------------------- one job
def render_ranges(job: dict, ctx: dict) -> list:
    """[(step name, -o pattern, first frame, last frame)] of the job's Blender render steps"""
    out = []
    for st in job.get("steps", []):
        argv = st.get("argv")
        if not isinstance(argv, list) or "-o" not in argv or not st.get("name", "").startswith("render_"):
            continue
        try:
            pat = os.path.normpath(rq.fill(argv[argv.index("-o") + 1], ctx))
            f0 = int(argv[argv.index("-s") + 1]) if "-s" in argv else job.get("frame_start", 0)
            f1 = int(argv[argv.index("-e") + 1]) if "-e" in argv else job.get("frame_end", 0)
        except (ValueError, IndexError, rq.MissingSetting):
            continue
        out.append((st["name"], pat, f0, f1))
    return out


def verify_job(job: dict, st: dict, s: dict, every: int = 1, ffprobe_exe: str | None = None) -> dict:
    status = st.get("status") or rq.default_status(job)
    res = {"id": job["id"], "kind": job["kind"], "status": status, "verdict": "SKIP", "problems": [], "warnings": [],
           "facts": []}
    if job.get("route") == "prep":
        res["facts"].append("prep job (models or layout), nothing to look at")
        return res
    try:
        ctx = rq.job_context(job, s)
    except rq.MissingSetting as e:
        res["facts"].append(f"not checked: {e}")
        return res
    out = pathlib.Path(ctx["out"])
    done = status == "done"
    checked = False

    # Blender frames
    for name, pat, f0, f1 in render_ranges(job, ctx):
        want = list(range(f0, f1 + 1))
        paths = {f: frame_path(pat, f) for f in want}
        present = {f: p for f, p in paths.items() if os.path.exists(p)}
        if not present and not done:
            continue
        checked = True
        missing = [f for f in want if f not in present]
        res["facts"].append(f"{name}: {len(present)}/{len(want)} frames ({f0}-{f1}, {job.get('dur_s', 0):g} s x "
                            f"{job.get('fps', 24)} fps)" if not job.get("benchmark") else
                            f"{name}: {len(present)}/{len(want)} frames (benchmark, first second)")
        if missing:
            (res["problems"] if done else res["facts"]).append(f"missing frames {ranges(missing)}")
        empty = [f for f, p in present.items() if os.path.getsize(p) == 0]
        if empty:
            res["problems"].append(f"empty (0 byte) frames {ranges(empty)}")
        sizes = {}
        bad_head = []
        for f, p in present.items():
            if f in empty:
                continue
            wh = png_size(p)
            if wh is None:
                bad_head.append(f)
            else:
                sizes.setdefault(wh, []).append(f)
        if bad_head:
            res["problems"].append(f"not a whole PNG (cut off while writing?) frames {ranges(bad_head)}")
        W, H = int(ctx["width"]), int(ctx["height"])
        for (w, h), fs in sorted(sizes.items(), key=lambda kv: -len(kv[1])):
            if (w, h) != (W, H):
                res["problems"].append(f"frames {ranges(fs)} are {w}x{h}, the job asked for {W}x{H}")
            sp = shape_problem(w, h, ctx["aspect"], 0.01)
            if sp:
                res["problems"].append(f"frames {ranges(fs)}: {sp}")
        if sizes:
            res["facts"].append("size " + ", ".join(f"{w}x{h}" for w, h in sizes) + f" ({ctx['aspect']})")
        if HAVE_PIL:
            bad = {}
            sample = sorted(f for f in present if f not in empty and f not in bad_head)
            sample = sample[::max(1, every)] + ([sample[-1]] if sample and (len(sample) - 1) % max(1, every) else [])
            for f in sample:
                for prob in pixel_problems(present[f]):
                    bad.setdefault(prob.split(" (")[0] if "magenta" not in prob else "mostly magenta", []).append(f)
            for prob, fs in bad.items():
                target = res["warnings"] if "magenta" in prob else res["problems"]
                target.append(f"{prob} frames {ranges(fs)}")
            res["facts"].append(f"pixels checked on {len(sample)} frame(s)")

    # videos (the A06 web preview, image-to-video takes)
    vids = sorted(p for p in out.glob("*") if p.suffix.lower() in VIDEO_EXT) if out.is_dir() else []
    if job["kind"] == "ai_i2v":
        if done and not vids:
            res["problems"].append(f"no video file in {out}")
        fps = float(ctx.get("fps") or 24)
        want_s = float(ctx.get("num_frames") or job.get("frames") or 0) / fps
        tol = max(0.3, 0.1 * want_s)
        size_tol = 0.05
    else:
        fps = float(job.get("fps") or 24)
        want_s = float(job.get("frames") or 0) / fps
        tol = max(1.5 / fps, 0.03 * want_s)
        size_tol = 0.01
    for v in vids:
        checked = True
        info = ffprobe(str(v), ffprobe_exe)
        if info is None:
            res["facts"].append(f"{v.name}: {v.stat().st_size // 1024} KB (ffprobe not installed: length not checked)")
            continue
        if info.get("error"):
            res["problems"].append(f"{v.name}: unreadable video ({info['error']})")
            continue
        d = info.get("duration")
        res["facts"].append(f"{v.name}: {d:.2f} s, {info.get('width')}x{info.get('height')}" if d is not None
                            else f"{v.name}: length unknown")
        if d is not None and want_s and abs(d - want_s) > tol:
            (res["problems"] if job["kind"] == "ai_i2v" else res["warnings"]).append(
                f"{v.name} is {d:.2f} s, expected about {want_s:.2f} s")
        sp = shape_problem(info.get("width") or 0, info.get("height") or 0, ctx["aspect"], size_tol)
        if sp:
            res["problems"].append(f"{v.name}: {sp}")

    # assemble: the shot .blend
    if job["kind"] == "assemble" and ctx.get("scene_blend"):
        p = ctx["scene_blend"]
        if os.path.exists(p):
            checked = True
            if is_blend(p):
                res["facts"].append(f"{os.path.basename(p)}: {os.path.getsize(p) // 1024} KB Blender file")
            else:
                res["problems"].append(f"{os.path.basename(p)} is not a Blender file")
        elif done:
            checked = True
            res["problems"].append(f"{p} is missing")

    if not checked:
        res["verdict"] = "SKIP"
        if not res["facts"]:
            res["facts"].append({"waiting_on_capture": "waiting on a filmed move", "blocked": "blocked"}.get(
                status, f"{status}: nothing written yet"))
    elif res["problems"]:
        res["verdict"] = "FAIL" if done else "PARTIAL"
    elif not done:
        res["verdict"] = "PARTIAL"
    else:
        res["verdict"] = "WARN" if res["warnings"] else "OK"
    res["problems"] += res.pop("warnings")
    return res


# --------------------------------------------------------------------------------------------------------- all jobs
def verify_all(queue: dict, state: dict, s: dict, only: str = "", every: int = 1) -> dict:
    exe = shutil.which("ffprobe")
    want = {x.strip() for x in (only or "").split(",") if x.strip()}
    jobs = [j for j in rq.topo_order(queue["jobs"]) if not want or j["id"] in want or j.get("shot") in want]
    t0 = time.time()
    out = [verify_job(j, state.get("jobs", {}).get(j["id"], {}), s, every, exe) for j in jobs]
    count = {}
    for r in out:
        count[r["verdict"]] = count.get(r["verdict"], 0) + 1
    notes = []
    if not HAVE_PIL:
        notes.append("Pillow is not installed, so the pixel check (black, white, flat, NaN, magenta) was skipped. "
                     "Install it with: python -m pip install pillow")
    if not exe:
        notes.append("ffprobe is not installed, so video lengths were not checked (it comes with ffmpeg).")
    return {"written": rq.iso(time.time()), "seconds": round(time.time() - t0, 1), "pillow": HAVE_PIL,
            "ffprobe": exe or "", "every": every,
            "summary": ", ".join(f"{count[k]} {k}" for k in ("FAIL", "WARN", "OK", "PARTIAL", "SKIP") if count.get(k)),
            "counts": count, "notes": notes, "jobs": out}


def to_markdown(v: dict, title: str = "") -> str:
    L = [f"# Render checks{': ' + title if title else ''}", "",
         f"Written {v['written']} by verify_renders.py in {v['seconds']} s. **{v['summary']}.**", ""]
    L += [f"Note: {n}" for n in v["notes"]] + ([""] if v["notes"] else [])
    L += ["| job | status | verdict | what was found |", "|---|---|---|---|"]
    order = {"FAIL": 0, "WARN": 1, "PARTIAL": 2, "OK": 3, "SKIP": 4}
    for r in sorted(v["jobs"], key=lambda r: order.get(r["verdict"], 9)):
        what = "; ".join(r["problems"] + r["facts"]).replace("|", "/")
        L.append(f"| {r['id']} | {r['status']} | {r['verdict']} | {what} |")
    L += ["", "FAIL: re-render that job (delete only its bad frames; the queue keeps the good ones) or send this file "
              "to sai. WARN: look at it. Nothing was changed or deleted by this check.", ""]
    return "\n".join(L)


def run_verify(queue: dict, state: dict, s: dict, only: str = "", every: int = 1, out: str | None = None) -> dict:
    v = verify_all(queue, state, s, only, every)
    md = pathlib.Path(out) if out else pathlib.Path(s["out_root"]) / "verify.md"
    md.parent.mkdir(parents=True, exist_ok=True)
    md.write_text(to_markdown(v, queue.get("title", "")), encoding="utf-8")
    v["md"] = str(md)
    md.with_suffix(".json").write_text(json.dumps(v, indent=1), encoding="utf-8")
    return v


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--queue", default=str(rq.DEFAULT_QUEUE))
    ap.add_argument("--settings", default=None)
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--captures-dir", default=None)
    ap.add_argument("--only", default="", help="comma list of job ids or shot ids")
    ap.add_argument("--every", type=int, default=1, help="pixel-check every Nth frame (1: all)")
    ap.add_argument("--out", default=None, help="where to write verify.md (default: the output folder)")
    a = ap.parse_args(argv)
    queue = rq.read_json(pathlib.Path(a.queue), None)
    if queue is None:
        raise SystemExit(f"queue not found: {a.queue}")
    s = rq.load_settings(queue, a.settings, {"out_root": a.out_root, "captures_dir": a.captures_dir})
    state = rq.read_json(pathlib.Path(s["out_root"]) / "state.json", {}) or {}
    v = run_verify(queue, state, s, a.only, a.every, a.out)
    print(f"{v['summary']}. Wrote {v['md']}")
    for r in v["jobs"]:
        if r["verdict"] in ("FAIL", "WARN"):
            print(f"  {r['verdict']} {r['id']}: {'; '.join(r['problems'])[:300]}")
    for n in v["notes"]:
        print("  note:", n)
    return 1 if v["counts"].get("FAIL") else 0


if __name__ == "__main__":
    sys.exit(main())
