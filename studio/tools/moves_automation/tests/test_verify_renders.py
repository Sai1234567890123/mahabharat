"""Tests for verify_renders.py with tiny synthetic PNG sequences (written with zlib, no Pillow needed to make them) and,
when ffmpeg is installed, a tiny mp4.  Run:  python3 -m pytest studio/tools/moves_automation/tests/test_verify_renders.py -q
"""
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import zlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent
TOOL_DIR = HERE.parent
if str(TOOL_DIR) not in sys.path:           # no conftest here on purpose: another worker owns this folder's conftest
    sys.path.insert(0, str(TOOL_DIR))

import render_queue_dispatcher as rq  # noqa: E402
import verify_renders as vr  # noqa: E402

W, H = 32, 18                       # a tiny 16:9 frame; the job asks for the same size through its settings


def png(path, w=W, h=H, color=None, noise=True, cut=False):
    """an 8-bit RGB PNG: a gradient (a normal frame), or one flat colour"""
    rows = b""
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            if color is not None:
                row += bytes(color)
            else:
                row += bytes(((x * 7 + y * 3) % 256, (x * 3 + 40) % 256, (y * 11 + 90) % 256))
        rows += bytes(row)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data[:20] if cut else data)
    return path


def render_job(jid, frames=6, aspect="16:9", bench=False, **kw):
    j = {"id": jid, "shot": jid[:3], "kind": "blender", "route": "3d", "grade": "S", "teaser_order": 1,
         "dur_s": frames / 24, "fps": 24, "frames": frames, "frame_start": 0, "frame_end": frames - 1,
         "aspect": aspect, "out": "{out_root}/jobs/" + jid, "depends_on": [], "inputs": [], "needs_moves": [],
         "blocked_reason": "", "benchmark": bench, "engine": "EEVEE",
         "steps": [{"name": "render_eevee", "gpu": True,
                    "argv": ["{blender}", "-b", "x.blend", "-o", "{out}/frames/####", "-F", "PNG", "-x", "1",
                             "-s", "0", "-e", str(frames - 1), "-a"]}]}
    j.update(kw)
    return j


@pytest.fixture
def env(tmp_path):
    out = tmp_path / "out"
    q = {"title": "t", "jobs": [], "settings": {"width": W, "height": H, "vertical": {"width": H, "height": W}}}
    settings = tmp_path / "s.json"
    settings.write_text("{}")
    return {"tmp": tmp_path, "out": out, "q": q, "settings": settings}


def go(env, jobs, done=(), only=""):
    env["q"]["jobs"] = jobs
    qp = env["tmp"] / "queue.json"
    qp.write_text(json.dumps(env["q"]))
    env["out"].mkdir(parents=True, exist_ok=True)
    (env["out"] / "state.json").write_text(json.dumps({"jobs": {j: {"status": "done"} for j in done}}))
    s = rq.load_settings(env["q"], str(env["settings"]), {"out_root": str(env["out"])})
    state = json.loads((env["out"] / "state.json").read_text())
    v = vr.run_verify(env["q"], state, s, only=only)
    return {r["id"]: r for r in v["jobs"]}, v


def frames_dir(env, jid):
    return env["out"] / "jobs" / jid / "frames"


def test_helpers():
    assert vr.ranges([1, 2, 3, 7, 9, 10]) == "1-3, 7, 9-10"
    assert vr.frame_path("/x/frames/####", 7) == "/x/frames/0007.png"
    assert vr.frame_path("/x/f_##", 120) == "/x/f_120.png"
    assert vr.shape_problem(1920, 1080, "16:9", 0.01) == ""
    assert "not 9:16" in vr.shape_problem(1920, 1080, "9:16", 0.01)


def test_good_sequence_is_ok(env, tmp_path):
    for f in range(6):
        png(frames_dir(env, "A06_eevee") / f"{f:04d}.png")
    res, v = go(env, [render_job("A06_eevee")], done=["A06_eevee"])
    r = res["A06_eevee"]
    assert r["verdict"] == "OK", r
    assert "6/6 frames" in " ".join(r["facts"]) and f"{W}x{H}" in " ".join(r["facts"])
    md = (env["out"] / "verify.md").read_text()
    assert "A06_eevee" in md and "| OK |" in md and (env["out"] / "verify.json").exists()
    assert vr.main(["--queue", str(env["tmp"] / "queue.json"), "--settings", str(env["settings"]),
                    "--out-root", str(env["out"])]) == 0


def test_missing_empty_cut_and_wrong_size_frames_fail(env):
    d = frames_dir(env, "A06_eevee")
    for f in (0, 1, 2, 5, 6, 9):
        png(d / f"{f:04d}.png")
    (d / "0005.png").write_bytes(b"")                       # empty
    png(d / "0006.png", cut=True)                            # cut off while writing
    png(d / "0009.png", w=64, h=36)                          # right shape, wrong size
    res, v = go(env, [render_job("A06_eevee", frames=10)], done=["A06_eevee"])
    r = res["A06_eevee"]
    probs = " ".join(r["problems"])
    assert r["verdict"] == "FAIL"
    assert "missing frames 3-4, 7-8" in probs and "empty (0 byte) frames 5" in probs
    assert "not a whole PNG" in probs and "6" in probs
    assert "frames 9 are 64x36, the job asked for 32x18" in probs
    assert v["counts"]["FAIL"] == 1
    assert vr.main(["--queue", str(env["tmp"] / "queue.json"), "--settings", str(env["settings"]),
                    "--out-root", str(env["out"])]) == 1


def test_black_white_flat_and_magenta_frames(env):
    pytest.importorskip("PIL")
    d = frames_dir(env, "A06_eevee")
    for f in range(8):
        png(d / f"{f:04d}.png")
    png(d / "0002.png", color=(0, 0, 0))
    png(d / "0003.png", color=(255, 255, 255))
    png(d / "0004.png", color=(90, 120, 30))
    png(d / "0006.png", color=(255, 0, 255))
    res, _ = go(env, [render_job("A06_eevee", frames=8)], done=["A06_eevee"])
    probs = " ".join(res["A06_eevee"]["problems"])
    assert res["A06_eevee"]["verdict"] == "FAIL"
    assert "fully black frames 2" in probs and "fully white frames 3" in probs and "one flat colour frames 4" in probs
    assert "mostly magenta frames 6" in probs
    # magenta alone is a warning, not a failure
    for f in (2, 3, 4):
        png(d / f"{f:04d}.png")
    res, _ = go(env, [render_job("A06_eevee", frames=8)], done=["A06_eevee"])
    assert res["A06_eevee"]["verdict"] == "WARN"


def test_without_pillow_pixels_are_skipped_with_a_note(env, monkeypatch):
    monkeypatch.setattr(vr, "HAVE_PIL", False)
    d = frames_dir(env, "A06_eevee")
    for f in range(4):
        png(d / f"{f:04d}.png", color=(0, 0, 0))             # black, but nobody can tell without Pillow
    res, v = go(env, [render_job("A06_eevee", frames=4)], done=["A06_eevee"])
    assert res["A06_eevee"]["verdict"] == "OK"
    assert any("Pillow is not installed" in n for n in v["notes"])
    assert "Pillow is not installed" in (env["out"] / "verify.md").read_text()


def test_vertical_916_and_wrong_shape(env):
    d = frames_dir(env, "A06_eevee_916")
    for f in range(3):
        png(d / f"{f:04d}.png", w=H, h=W)                    # 18x32: 9:16
    res, _ = go(env, [render_job("A06_eevee_916", frames=3, aspect="9:16")], done=["A06_eevee_916"])
    assert res["A06_eevee_916"]["verdict"] == "OK", res["A06_eevee_916"]
    d = frames_dir(env, "A06_eevee")
    for f in range(3):
        png(d / f"{f:04d}.png", w=H, h=W)                    # vertical frames in a 16:9 job
    res, _ = go(env, [render_job("A06_eevee", frames=3)], done=["A06_eevee"])
    probs = " ".join(res["A06_eevee"]["problems"])
    assert res["A06_eevee"]["verdict"] == "FAIL" and "is not 16:9" in probs


def test_partial_skip_benchmark_and_assemble(env, tmp_path):
    d = frames_dir(env, "A06_eevee")
    for f in range(3):
        png(d / f"{f:04d}.png")
    bench = render_job("A06_bench_eevee", frames=24, bench=True, out="{out_root}/jobs/A06_eevee")
    bench["steps"][0]["argv"][-2] = "23"
    scene = env["out"] / "jobs" / "ASM_A16" / "A16_scene.blend"
    scene.parent.mkdir(parents=True)
    scene.write_bytes(b"BLENDER-v405" + b"\0" * 64)
    asm = {"id": "ASM_A16", "shot": "A16", "kind": "assemble", "route": "3d", "out": "{out_root}/jobs/ASM_A16",
           "scene_blend": str(scene), "steps": [], "needs_moves": [{"id": "move07", "folder": "m7", "name": "x"}],
           "dur_s": 5, "fps": 24, "frames": 120}
    asm_bad = dict(asm, id="ASM_A17", out="{out_root}/jobs/ASM_A17", scene_blend=str(scene.with_name("nope.blend")))
    waiting = render_job("A14_eevee", needs_moves=[{"id": "move05", "folder": "m5", "name": "y"}])
    res, _ = go(env, [render_job("A06_eevee", frames=120), bench, asm, asm_bad, waiting],
                done=["A06_bench_eevee", "ASM_A16", "ASM_A17"])
    assert res["A06_eevee"]["verdict"] == "PARTIAL" and "3/120" in " ".join(res["A06_eevee"]["facts"])
    assert res["A06_bench_eevee"]["verdict"] == "FAIL" and "missing frames 3-23" in " ".join(res["A06_bench_eevee"]["problems"])
    assert res["ASM_A16"]["verdict"] == "OK" and "Blender file" in " ".join(res["ASM_A16"]["facts"])
    assert res["ASM_A17"]["verdict"] == "FAIL"
    assert res["A14_eevee"]["verdict"] == "SKIP" and "waiting on a filmed move" in res["A14_eevee"]["facts"][0]
    res, v = go(env, [render_job("A06_eevee", frames=120), bench], done=[], only="A06_bench_eevee")
    assert list(res) == ["A06_bench_eevee"]


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg and ffprobe")
def test_videos_checked_with_ffprobe(env):
    out = env["out"] / "jobs" / "A02_ai_wan22"
    out.mkdir(parents=True)

    def mp4(path, secs, size="64x36"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size={size}:rate=24:duration={secs}",
                        "-pix_fmt", "yuv420p", str(path)], check=True)
    mp4(out / "take_00001.mp4", 5)
    ai = {"id": "A02_ai_wan22", "shot": "A02", "kind": "ai_i2v", "route": "ai", "model": "wan2.2", "aspect": "16:9",
          "dur_s": 5, "fps": 24, "frames": 120, "out": "{out_root}/jobs/A02_ai_wan22", "steps": [], "needs_moves": [],
          "input_frame": ""}
    env["q"]["settings"]["ai"] = {"models": {"wan2.2": {"width": 64, "height": 36, "frames_rule": "4n+1"}}}
    res, v = go(env, [ai], done=["A02_ai_wan22"])
    assert res["A02_ai_wan22"]["verdict"] == "OK", res["A02_ai_wan22"]
    assert "5.00 s" in " ".join(res["A02_ai_wan22"]["facts"])
    mp4(out / "take_00002.mp4", 2, size="36x64")             # too short, and vertical
    res, _ = go(env, [ai], done=["A02_ai_wan22"])
    probs = " ".join(res["A02_ai_wan22"]["problems"])
    assert res["A02_ai_wan22"]["verdict"] == "FAIL" and "take_00002.mp4 is 2.00 s" in probs and "not 16:9" in probs
    # a done ai job with no video at all
    empty = dict(ai, id="A08_ai_wan22", out="{out_root}/jobs/A08_ai_wan22")
    res, _ = go(env, [empty], done=["A08_ai_wan22"])
    assert "no video file" in " ".join(res["A08_ai_wan22"]["problems"])
    # the A06 web preview (16:9, length = dur): a wrong length is a warning
    d = frames_dir(env, "A06_eevee")
    for f in range(24):
        png(d / f"{f:04d}.png")
    mp4(env["out"] / "jobs" / "A06_eevee" / "A06_eevee_post_web.mp4", 3)
    res, _ = go(env, [render_job("A06_eevee", frames=24)], done=["A06_eevee"])
    assert res["A06_eevee"]["verdict"] == "WARN" and "expected about 1.00 s" in " ".join(res["A06_eevee"]["problems"])


def test_dispatcher_verify_subcommand(env):
    for f in range(2):
        png(frames_dir(env, "A06_eevee") / f"{f:04d}.png")
    go(env, [render_job("A06_eevee", frames=2)], done=["A06_eevee"])
    args = ["--queue", str(env["tmp"] / "queue.json"), "--settings", str(env["settings"]), "--out-root", str(env["out"])]
    assert rq.main(args + ["verify"]) == 0
    assert rq.main(args + ["report"]) == 0
    rep = (env["out"] / "report.md").read_text()
    assert "## Render checks" in rep and "**OK** A06_eevee" in rep
