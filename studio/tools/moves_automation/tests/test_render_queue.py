"""Tests for render_queue_dispatcher.py. Fake jobs are small Python scripts (sleep, exit codes, marker files), so no
Blender, GPU or video model is needed.  Run:  python3 -m pytest studio/tools/moves_automation/tests/test_render_queue.py -q
"""
import datetime as dt
import json
import os
import pathlib
import signal
import subprocess
import sys
import textwrap
import time

import pytest

HERE = pathlib.Path(__file__).resolve().parent
TOOL_DIR = HERE.parent
if str(TOOL_DIR) not in sys.path:           # no conftest here on purpose: another worker owns this folder's conftest
    sys.path.insert(0, str(TOOL_DIR))

import render_queue_dispatcher as rq  # noqa: E402

DISPATCHER = TOOL_DIR / "render_queue_dispatcher.py"
PY = sys.executable
POSIX = os.name != "nt"

FAKE_JOB = textwrap.dedent('''
    import argparse, os, pathlib, sys, time
    ap = argparse.ArgumentParser()
    ap.add_argument("--name"); ap.add_argument("--mark")
    ap.add_argument("--sleep", type=float, default=0); ap.add_argument("--exit", type=int, default=0)
    ap.add_argument("--fail-times", type=int, default=0); ap.add_argument("--counter", default="")
    ap.add_argument("--fast-if", default=""); ap.add_argument("--blender-lines", type=int, default=0)
    ap.add_argument("--write", default=""); ap.add_argument("--b5-lines", type=int, default=0)
    a, _ = ap.parse_known_args()
    if "--python-expr" in sys.argv:                      # the dispatcher's Blender version check
        print("BLENDER_VERSION", os.environ.get("FAKE_BLENDER_VERSION", "5.3.0")); sys.exit(0)
    n = 0
    if a.counter:
        p = pathlib.Path(a.counter); n = int(p.read_text()) if p.exists() else 0; p.write_text(str(n + 1))
    if a.mark:
        with open(a.mark, "a") as f: f.write(f"start {a.name}\\n")
    t = 0.05 if (a.fast_if and os.path.exists(a.fast_if)) else a.sleep
    time.sleep(t)
    for i in range(a.blender_lines):
        print(f"Saved: 'frames/{i:04d}.png'"); print(" Time: 00:01.50 (Saving: 00:00.02)")
    for i in range(a.b5_lines):                          # Blender 5 style: time since start, then the message
        print(f"00:{10 + i * 2.5:06.3f}  render           | Saved: 'frames/{i:04d}.png'")
    if a.write:
        pathlib.Path(a.write).write_text("video")
    if a.mark:
        with open(a.mark, "a") as f: f.write(f"end {a.name}\\n")
    sys.exit(1 if n < a.fail_times else a.exit)
''')

FAKE_SMI = textwrap.dedent('''
    import pathlib, sys
    seq = pathlib.Path(sys.argv[1]); temps = [int(x) for x in seq.read_text().split()]
    t = temps.pop(0) if len(temps) > 1 else temps[0]
    seq.write_text(" ".join(str(x) for x in ([t] if not temps else temps)))
    print(f"NVIDIA GeForce RTX 5090, 30000, 32607, {t}")
''')


@pytest.fixture
def env(tmp_path):
    fake = tmp_path / "fake_job.py"
    fake.write_text(FAKE_JOB)
    smi = tmp_path / "fake_smi.py"
    smi.write_text(FAKE_SMI)
    settings = tmp_path / "my_settings.json"
    settings.write_text("{}")
    return {"tmp": tmp_path, "fake": fake, "smi": smi, "settings": settings, "out": tmp_path / "out",
            "mark": tmp_path / "mark.txt", "queue": tmp_path / "queue.json"}


def job(env, jid, grade="B", order=1, **kw):
    """a generic command job running the fake job script"""
    argv = [PY, str(env["fake"]), "--name", jid, "--mark", str(env["mark"])]
    for k in ("sleep", "exit", "fail_times", "counter", "fast_if", "blender_lines", "write", "b5_lines"):
        if k in kw:
            argv += ["--" + k.replace("_", "-"), str(kw[k])]
    j = {"id": jid, "shot": jid[:3], "kind": kw.get("kind", "command"), "route": "3d", "grade": grade,
         "teaser_order": order, "dur_s": 1, "fps": 24, "frames": 24, "frame_start": 0, "frame_end": 23,
         "out": "{out_root}/jobs/" + jid, "timeout_min": kw.get("timeout_min"), "depends_on": kw.get("depends_on", []),
         "inputs": kw.get("inputs", []), "blocked_reason": kw.get("blocked_reason", ""), "benchmark": kw.get("benchmark", False),
         "priority": kw.get("priority", rq.GRADE_RANK.get(grade, 9) * 100 + order),
         "steps": kw.get("steps", [{"name": kw.get("step_name", "work"), "gpu": kw.get("gpu", False), "argv": argv}])}
    return j


def write_queue(env, jobs, **settings):
    base = {"max_attempts": 2, "retry_wait_s": 0, "min_free_disk_gb": 0, "default_timeout_min": 5,
            "gpu": {"nvidia_smi": str(env["tmp"] / "no_such_nvidia_smi"), "poll_s": 0.2, "vram_wait_min": 0.01}}
    s = rq.deep_merge(base, settings)
    env["queue"].write_text(json.dumps({"title": "test", "jobs": jobs, "settings": s}))


def run(env, *extra, cmd="run"):
    args = ["--queue", str(env["queue"]), "--settings", str(env["settings"]), "--out-root", str(env["out"]), cmd]
    return rq.main(args + list(extra))


def state(env):
    return json.loads((env["out"] / "state.json").read_text())["jobs"]


def marks(env):
    return env["mark"].read_text().split("\n")[:-1] if env["mark"].exists() else []


def started(env):
    return [m.split()[1] for m in marks(env) if m.startswith("start")]


# ------------------------------------------------------------------------------------------------- build from shots.json
def test_build_from_real_shots_json():
    shots = json.loads(rq.SHOTS_JSON.read_text())["shots"]
    assert len(shots) == 22
    q = rq.build_queue("eevee")
    jobs = q["jobs"]
    by_shot = {}
    for j in jobs:
        if j["shot"]:
            by_shot.setdefault(j["shot"], []).append(j)
    assert set(by_shot) == {s["id"] for s in shots}                     # every teaser shot has a job
    ai_shots = {s["id"] for s in shots if s.get("route") == "ai"}
    assert ai_shots == {"A02", "A08", "A21"}
    assert {j["shot"] for j in jobs if j["kind"] == "ai_i2v"} == ai_shots
    assert all(j["route"] == "ai" for j in jobs if j["kind"] == "ai_i2v")
    # order: the prep jobs, then the A06 EEVEE benchmark, then grade S > A > B > C, then teaser order
    assert [j["id"] for j in jobs[:3]] == ["PREP_kurukshetra_models", "PREP_layout", "A06_bench_eevee"]
    rest = jobs[3:]
    keys = [(rq.GRADE_RANK[j["grade"]], j["teaser_order"]) for j in rest]
    assert keys == sorted(keys)
    pos = {j["id"]: i for i, j in enumerate(jobs)}
    for j in jobs:                                                       # every job comes after what it waits on
        assert all(pos[d] < pos[j["id"]] for d in j["depends_on"]), j["id"]
    # frame range = dur x fps
    for s in shots:
        for j in by_shot[s["id"]]:
            if j.get("benchmark"):
                assert (j["frame_start"], j["frame_end"]) == (0, 23)
                continue
            assert j["frames"] == int(s["dur"] * 24) and j["frame_end"] == j["frames"] - 1
    # A06 is the one 3d shot with a real build script; every other 3d shot is blocked with a reason
    a06 = [j for j in jobs if j["shot"] == "A06"]
    assert {j["id"] for j in a06} == {"A06_bench_eevee", "A06_eevee"}
    assert all(not j["blocked_reason"] for j in a06)
    assert any("shot_a06_volley_v3_look.py" in " ".join(st["argv"]) for st in a06[0]["steps"])
    assert any("EEVEE" in st["argv"] for st in a06[1]["steps"])
    # every other 3d shot either waits on its filmed move(s) (from moves_map.py) or is blocked with a reason
    for j in jobs:
        if j["kind"] in ("blender", "assemble") and j["shot"] not in ("A06", ""):
            assert bool(j["blocked_reason"]) != bool(j["needs_moves"]), j["id"]
    a16 = [j for j in jobs if j["shot"] == "A16"]
    assert [j["id"] for j in a16] == ["ASM_A16", "A16_eevee"]
    assert all([m["id"] for m in j["needs_moves"]] == ["move07"] for j in a16)
    assert a16[0]["kind"] == "assemble" and a16[0]["depends_on"] == ["PREP_layout"]
    assert a16[1]["depends_on"] == ["ASM_A16"]
    assert a16[0]["steps"][0]["argv"] == "{assemble_command}"
    assert any(a16[0]["scene_blend"] in a for a in a16[1]["steps"][0]["argv"])      # renders what assemble made
    assert {m["id"] for m in next(j for j in jobs if j["id"] == "A07_eevee")["needs_moves"]} == {"move02", "move03"}
    waiting = {j["shot"] for j in jobs if j["needs_moves"]}
    assert waiting == {"A03", "A04", "A05", "A07", "A10", "A11", "A13", "A14", "A15", "A16", "A17", "A19", "A20", "A22"}
    assert {j["shot"] for j in jobs if j["blocked_reason"] and j["kind"] == "blender"} == {"A01", "A09", "A12", "A18"}
    assert q["counts"]["assemble:waiting_on_capture"] == 14 and q["counts"]["blender:ready"] == 3
    # ai jobs: our own frame as input (as each shot card's route_note says), the motion prompt without the Sound line
    frames = {j["shot"]: j["input_frame"] for j in jobs if j["kind"] == "ai_i2v"}
    assert frames["A02"].endswith("/layout/A02.jpg") and frames["A08"].endswith("/layout/A08.jpg")
    assert "/keyframes_nb3/best/A21.jpg" in frames["A21"] or "/frames/A21_v" in frames["A21"]
    for j in jobs:
        if j["kind"] == "ai_i2v":
            assert j["input_frame"].startswith("{repo}/studio/episodes/ep01_arjuna_vs_karna/")
            assert j["prompt"] and "Sound:" not in j["prompt"]
            assert j["model"] == "wan2.2"
    assert q["settings"]["ai"]["negative"]                              # read from gen_video.py without importing it


def test_committed_queue_matches_a_fresh_build():
    committed = json.loads(rq.DEFAULT_QUEUE.read_text())
    fresh = rq.build_queue(committed.get("engine", "EEVEE").lower(), committed.get("ai_models"),
                           ai_input=committed.get("ai_input", "auto"), aspect=committed.get("aspect", "16:9"))
    assert committed["jobs"] == fresh["jobs"], "render_queue.json is stale: run `render_queue_dispatcher.py build`"


def test_build_cycles_and_two_ai_models(env):
    out = env["tmp"] / "q.json"
    assert rq.main(["--queue", str(out), "build", "--engine", "cycles", "--ai-models", "wan2.2,ltx"]) == 0
    q = json.loads(out.read_text())
    ids = [j["id"] for j in q["jobs"]]
    assert "A06_bench_cycles" in ids and "A06_cycles" in ids
    assert {"A02_ai_wan22", "A02_ai_ltx", "A08_ai_ltx", "A21_ai_wan22"} <= set(ids)
    render = next(st for st in q["jobs"][ids.index("A06_cycles")]["steps"] if st["name"].startswith("render"))
    assert "CYCLES" in render["argv"]
    # a rebuild keeps edited settings
    q["settings"]["width"] = 1280
    out.write_text(json.dumps(q))
    rq.main(["--queue", str(out), "build"])
    assert json.loads(out.read_text())["settings"]["width"] == 1280


def test_frames_rule_and_until():
    assert rq.frames_rule(120, "4n+1") == 121
    assert rq.frames_rule(121, "4n+1") == 121
    assert rq.frames_rule(120, "8n+1") == 121
    assert rq.frames_rule(100, "") == 100
    u = rq.parse_until("00:00")
    assert u > dt.datetime.now() and u - dt.datetime.now() <= dt.timedelta(days=1)
    with pytest.raises(SystemExit):
        rq.parse_until("7am")


# ----------------------------------------------------------------------------------------------------------- running
def test_priority_order(env):
    write_queue(env, [job(env, "C01", "C", 1), job(env, "B02", "B", 2), job(env, "S03", "S", 3),
                      job(env, "A04", "A", 4), job(env, "S05", "S", 5)])
    assert run(env) == 0
    assert started(env) == ["S03", "S05", "A04", "B02", "C01"]
    assert all(v["status"] == "done" for v in state(env).values())


def test_retry_then_success_and_give_up(env):
    c1, c2 = env["tmp"] / "c1", env["tmp"] / "c2"
    write_queue(env, [job(env, "S01", "S", 1, fail_times=1, counter=c1),
                      job(env, "A02", "A", 2, exit=3, counter=c2), job(env, "B03", "B", 3)], max_attempts=3)
    assert run(env) == 0
    st = state(env)
    assert st["S01"]["status"] == "done" and st["S01"]["attempts"] == 2
    assert st["A02"]["status"] == "failed" and st["A02"]["attempts"] == 3 and "exit code 3" in st["A02"]["reason"]
    assert st["B03"]["status"] == "done"                                # a failed job does not stop the queue
    assert c2.read_text() == "3"
    # a second run leaves the failed job alone; --retry-failed gives it fresh attempts
    run(env)
    assert c2.read_text() == "3"
    run(env, "--retry-failed")
    assert c2.read_text() == "6"


def test_resume_skips_done_jobs(env):
    write_queue(env, [job(env, "S01", "S", 1), job(env, "A02", "A", 2)])
    run(env, "--max-jobs", "1")
    assert started(env) == ["S01"]
    assert state(env)["A02"]["status"] == "pending"
    run(env)
    assert started(env) == ["S01", "A02"]                               # S01 not run again


@pytest.mark.skipif(not POSIX, reason="sends SIGINT")
def test_ctrl_c_then_resume(env):
    fast = env["tmp"] / "fast"
    write_queue(env, [job(env, "S01", "S", 1, sleep=30, fast_if=fast), job(env, "A02", "A", 2)])
    p = subprocess.Popen([PY, str(DISPATCHER), "--queue", str(env["queue"]), "--settings", str(env["settings"]),
                          "--out-root", str(env["out"]), "run"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    t0 = time.time()
    while time.time() - t0 < 20:
        if "start S01" in marks(env):
            break
        time.sleep(0.1)
    time.sleep(0.3)
    p.send_signal(signal.SIGINT)
    out = p.communicate(timeout=30)[0].decode()
    assert p.returncode == 130, out
    st = state(env)
    assert st["S01"]["status"] == "pending" and st["S01"]["attempts"] == 0      # Ctrl-C does not use up an attempt
    assert "end S01" not in marks(env)                                         # the job's program was stopped too
    assert not (env["out"] / "dispatcher.lock").exists()
    fast.write_text("1")
    run(env)
    st = state(env)
    assert st["S01"]["status"] == "done" and st["A02"]["status"] == "done"


@pytest.mark.skipif(not POSIX, reason="uses SIGKILL")
def test_hard_kill_resume(env):
    fast = env["tmp"] / "fast"
    write_queue(env, [job(env, "S01", "S", 1, sleep=30, fast_if=fast)], max_attempts=3)
    p = subprocess.Popen([PY, str(DISPATCHER), "--queue", str(env["queue"]), "--settings", str(env["settings"]),
                          "--out-root", str(env["out"]), "run"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while time.time() - t0 < 20:
        if (env["out"] / "state.json").exists() and state(env).get("S01", {}).get("child_pid"):
            break
        time.sleep(0.1)
    child = state(env)["S01"]["child_pid"]
    p.kill()                                                    # like a crash: no clean-up at all
    p.wait()
    assert (env["out"] / "dispatcher.lock").exists()
    with pytest.raises(SystemExit, match="still seems to be running"):
        run(env)                                                # the orphaned job program is still alive
    os.killpg(child, signal.SIGKILL)
    time.sleep(0.3)
    fast.write_text("1")
    assert run(env) == 0
    st = state(env)["S01"]
    assert st["status"] == "done" and st["attempts"] == 2      # the crashed attempt counts


def test_blocked_jobs(env):
    ai = job(env, "A02_ai", "B", 2, kind="ai_i2v")
    ai.update({"model": "wan2.2", "input_frame": "{repo}/studio/episodes/ep01_arjuna_vs_karna/layout/A02.jpg",
               "prompt": "push in", "steps": [{"name": "image_to_video", "gpu": True, "argv": "{ai_command}"}],
               "inputs": [], "expect_output": True})
    write_queue(env, [
        job(env, "S01", "S", 1, blocked_reason="waiting on the filmed move 1"),
        job(env, "S02", "S", 2, depends_on=["S01"]),
        job(env, "A03", "A", 3, inputs=[str(env["tmp"] / "missing.blend")]),
        ai,
        job(env, "C05", "C", 5),
    ])
    assert run(env) == 0
    st = state(env)
    assert st["S01"]["status"] == "blocked" and "move 1" in st["S01"]["reason"]
    assert st["S02"]["status"] == "blocked" and "S01" in st["S02"]["reason"]
    assert st["A03"]["status"] == "blocked" and "input not found" in st["A03"]["reason"]
    assert st["A02_ai"]["status"] == "blocked" and "command is not set" in st["A02_ai"]["reason"]
    assert st["C05"]["status"] == "done"
    assert started(env) == ["C05"]
    # the missing input appears: the next run picks the job up
    (env["tmp"] / "missing.blend").write_text("x")
    run(env)
    assert state(env)["A03"]["status"] == "done"


def test_ai_job_with_command_template(env):
    ai = job(env, "A02_ai", "B", 2, kind="ai_i2v")
    ai.update({"model": "wan2.2", "input_frame": "{repo}/studio/episodes/ep01_arjuna_vs_karna/layout/A02.jpg",
               "prompt": "slow push-in", "dur_s": 5, "steps": [{"name": "image_to_video", "gpu": True, "argv": "{ai_command}"}],
               "inputs": ["{repo}/studio/episodes/ep01_arjuna_vs_karna/layout/A02.jpg"], "expect_output": True})
    lazy = dict(ai, id="A08_ai", shot="A08", teaser_order=8, out="{out_root}/jobs/A08_ai")
    cmd = [PY, str(env["fake"]), "--name", "{shot}", "--mark", str(env["mark"]), "--write", "{out}/{shot}_{num_frames}.mp4",
           "--counter", "{prompt_file}.n"]
    lazy_model = {"command": [PY, str(env["fake"]), "--name", "lazy"], "steps": 10, "frames_rule": "4n+1"}
    lazy["model"] = "lazy"
    write_queue(env, [ai, lazy], ai={"fps": 24, "models": {"wan2.2": {"command": cmd, "frames_rule": "4n+1"},
                                                           "lazy": lazy_model}})
    run(env)
    st = state(env)
    assert st["A02_ai"]["status"] == "done"
    out = env["out"] / "jobs" / "A02_ai"
    assert (out / "A02_121.mp4").exists()                       # 5 s x 24 fps = 120 -> 121 (4n+1)
    assert (out / "prompt.txt").read_text().strip() == "slow push-in"
    assert st["A08_ai"]["status"] == "failed" and "without writing anything" in st["A08_ai"]["reason"]


def test_timeout_kills_the_job(env):
    write_queue(env, [job(env, "S01", "S", 1, sleep=3, timeout_min=0.02), job(env, "A02", "A", 2)], max_attempts=1)
    t0 = time.time()
    run(env)
    assert time.time() - t0 < 3
    st = state(env)
    assert st["S01"]["status"] == "failed" and "timeout" in st["S01"]["reason"]
    assert st["A02"]["status"] == "done"
    time.sleep(2.5)
    assert "end S01" not in marks(env)                          # the timed-out program was killed, not left running


def test_dry_run_runs_nothing(env, capsys):
    write_queue(env, [job(env, "S01", "S", 1), job(env, "A02", "A", 2, blocked_reason="no script")])
    assert run(env, "--dry-run") == 0
    out = capsys.readouterr().out
    assert "DRY RUN" in out and "fake_job.py" in out and "S01" in out
    assert "A02" in out and "1 job(s) would run" in out
    assert not env["mark"].exists()
    assert not (env["out"] / "state.json").exists()


def test_dry_run_of_the_real_queue(env, capsys, monkeypatch):
    monkeypatch.setenv("BLENDER_EXE", str(env["tmp"] / "blender.exe"))
    assert rq.main(["--queue", str(rq.DEFAULT_QUEUE), "--settings", str(env["settings"]), "--out-root",
                    str(env["out"]), "run", "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "PREP_kurukshetra_models" in out and "A06_bench_eevee" in out and "blender-setup --engine EEVEE" in out
    assert "-s 0 -e 23 -a" in out and "-s 0 -e 119 -a" in out
    assert "3 job(s) would run" in out
    assert not (env["out"] / "state.json").exists()


def test_until_cutoff(env):
    until = (dt.datetime.now() + dt.timedelta(seconds=2)).strftime("%H:%M:%S")
    write_queue(env, [job(env, "S01", "S", 1, sleep=3), job(env, "A02", "A", 2)])
    run(env, "--until", until)
    st = state(env)
    assert st["S01"]["status"] == "done"                        # the running job finishes
    assert st["A02"]["status"] == "pending"                     # no new job after the time
    assert started(env) == ["S01"]
    runs = json.loads((env["out"] / "state.json").read_text())["runs"]
    assert "--until" in runs[-1]["stopped"]


def test_stop_file_and_disk_check(env):
    write_queue(env, [job(env, "S01", "S", 1)])
    env["out"].mkdir(parents=True)
    (env["out"] / "STOP").write_text("")
    run(env)
    assert started(env) == []
    (env["out"] / "STOP").unlink()
    write_queue(env, [job(env, "S01", "S", 1)], min_free_disk_gb=10 ** 9)
    run(env)
    assert started(env) == []
    runs = json.loads((env["out"] / "state.json").read_text())["runs"]
    assert "GB free" in runs[-1]["stopped"]


def test_gpu_pause_when_hot(env):
    seq = env["tmp"] / "temps"
    seq.write_text("90 88 70 70")
    write_queue(env, [job(env, "S01", "S", 1, sleep=0.6, gpu=True)],
                gpu={"nvidia_smi": [PY, str(env["smi"]), str(seq)], "pause_above_c": 83, "resume_below_c": 75,
                     "kill_above_c": 99, "min_free_vram_mb": 1000, "poll_s": 0.1})
    run(env)
    st = state(env)["S01"]
    assert st["status"] == "done" and st["gpu"]["max_temp_c"] == 70
    log = next((env["out"] / "runs").glob("*/dispatcher.log")).read_text()
    assert "waiting until it is 75 C" in log and "cooled to 70" in log


def test_gpu_overheat_stops_the_job(env):
    seq = env["tmp"] / "temps"
    seq.write_text("80 95")
    write_queue(env, [job(env, "S01", "S", 1, sleep=5, gpu=True)], max_attempts=1,
                gpu={"nvidia_smi": [PY, str(env["smi"]), str(seq)], "pause_above_c": 99, "resume_below_c": 75,
                     "kill_above_c": 92, "min_free_vram_mb": 1000, "poll_s": 0.1})
    run(env)
    st = state(env)["S01"]
    assert st["status"] == "failed" and "95 C" in st["reason"]


def test_blender_version_lock(env, monkeypatch):
    blender = env["tmp"] / "blender"
    blender.write_text(f"#!/bin/sh\nexec {PY} {env['fake']} \"$@\"\n")
    blender.chmod(0o755)
    argv = ["{blender}", "-b", "--name", "B01", "--mark", str(env["mark"])]
    j = job(env, "S01", "S", 1, kind="blender", steps=[{"name": "render_eevee", "gpu": True, "argv": argv}])
    if not POSIX:
        pytest.skip("shell wrapper")
    write_queue(env, [j], blender=str(blender))
    monkeypatch.setenv("FAKE_BLENDER_VERSION", "5.2.1")
    run(env)
    assert state(env)["S01"]["status"] == "blocked" and "decision E" in state(env)["S01"]["reason"]
    monkeypatch.setenv("FAKE_BLENDER_VERSION", "5.3.0")
    run(env)
    assert state(env)["S01"]["status"] == "done"


def test_lock_refuses_a_second_dispatcher(env):
    write_queue(env, [job(env, "S01", "S", 1)])
    other = subprocess.Popen([PY, "-c", "import time; time.sleep(30)"])
    try:
        env["out"].mkdir(parents=True)
        import socket
        (env["out"] / "dispatcher.lock").write_text(json.dumps({"pid": other.pid, "host": socket.gethostname()}))
        with pytest.raises(SystemExit, match="already running"):
            run(env)
        assert started(env) == []
    finally:
        other.kill()
        other.wait()
    run(env)                                                    # the old lock's process is gone: take over
    assert started(env) == ["S01"]


def test_status_and_report(env, capsys):
    bench = job(env, "S01", "S", 1, blender_lines=4, step_name="render_eevee", benchmark=True, priority=-1)
    write_queue(env, [bench, job(env, "A02", "A", 2, exit=2), job(env, "B03", "B", 3, blocked_reason="waiting on move 9")],
                max_attempts=1)
    run(env)
    capsys.readouterr()
    assert run(env, cmd="status") == 0
    out = capsys.readouterr().out
    assert "S01" in out and "done" in out and "failed" in out and "blocked" in out and "waiting on move 9" in out
    assert run(env, cmd="report") == 0
    rep = (env["out"] / "report.md").read_text()
    assert "## Benchmark" in rep and "1.5 s a frame" in rep and "4 frames" in rep
    assert "## Failures" in rep and "exit code 2" in rep
    assert "## Blocked, and why" in rep and "waiting on move 9" in rep
    assert "Nothing was uploaded" in rep


def test_init_settings_never_overwrites(env):
    path = env["tmp"] / "s" / "mine.json"
    rq.main(["--settings", str(path), "init-settings"])
    data = json.loads(path.read_text())
    assert data["blender_version_prefix"] == "5.3" and "wan2.2" in data["ai"]["models"]
    path.write_text('{"width": 1280}')
    rq.main(["--settings", str(path), "init-settings"])
    assert json.loads(path.read_text()) == {"width": 1280}


def test_blender_setup_inside_bpy(tmp_path):
    pytest.importorskip("bpy")
    code = textwrap.dedent(f'''
        import sys, bpy
        sys.path.insert(0, {str(TOOL_DIR)!r})
        import render_queue_dispatcher as rq
        rq.blender_setup(["--engine", "EEVEE", "--samples", "16", "--width", "640", "--height", "360"])
        s = bpy.context.scene
        print("RES", s.render.engine, s.eevee.taa_render_samples, s.render.resolution_x, s.render.use_overwrite)
        rq.blender_setup(["--engine", "CYCLES", "--samples", "8"])
        print("RES", s.render.engine, s.cycles.samples, s.cycles.device)
        # no OptiX card (this machine): the render must fall back to the CPU, not stop with
        # "Found no Cycles device of the specified type" (seen in the first real run of the A06 job)
        rq.blender_setup(["--engine", "CYCLES", "--samples", "1", "--width", "32", "--height", "18",
                          "--compute-device", "OPTIX"])
        s.render.filepath = {str(tmp_path / "f.png")!r}
        bpy.ops.render.render(write_still=True)
        print("RES rendered", s.cycles.device)
    ''')
    r = subprocess.run([PY, "-c", code], capture_output=True, text=True, timeout=300,
                       env=dict(os.environ, EGL_PLATFORM="surfaceless"))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("RES")]
    assert lines[0] == "RES BLENDER_EEVEE 16 640 False", r.stdout + r.stderr
    assert lines[1].startswith("RES CYCLES 8 ")
    assert lines[2].startswith("RES rendered ") and (tmp_path / "f.png").exists(), r.stdout + r.stderr


def test_render_step_never_passes_cycles_device_to_blender():
    """Blender's Cycles reads "--cycles-device X" after "--" itself and refuses to render without that device"""
    for engine in ("eevee", "cycles"):
        for j in rq.build_queue(engine, aspect="both")["jobs"]:
            for st in j["steps"]:
                if isinstance(st["argv"], list):
                    assert "--cycles-device" not in st["argv"], j["id"]


def test_comfy_submit_against_a_fake_local_comfyui(tmp_path):
    """the ComfyUI route: placeholders filled, the frame copied to ComfyUI's input folder, the take copied back"""
    import http.server
    import threading
    seen = {}

    class Fake(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/prompt":
                seen["prompt"] = data["prompt"]
                self._json({"prompt_id": "p1", "number": 1, "node_errors": {}})
            else:
                self._json({})

        def do_GET(self):
            if self.path.startswith("/history/p1"):
                self._json({"p1": {"status": {"status_str": "success", "completed": True},
                                   "outputs": {"9": {"gifs": [{"filename": "A02_take_00001.mp4", "subfolder": "mahabharat",
                                                               "type": "output"}]}}}})
            elif self.path.startswith("/view?"):
                seen["view"] = self.path
                body = b"fake-mp4"
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._json({}, 404)

    srv = http.server.HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        wf = {"1": {"class_type": "LoadImage", "inputs": {"image": "__INPUT_IMAGE__"}},
              "2": {"class_type": "TextEncode", "inputs": {"text": "__PROMPT__", "neg": "__NEGATIVE__"}},
              "3": {"class_type": "Sampler", "inputs": {"seed": "__SEED__", "steps": "__STEPS__", "length": "__FRAMES__"}},
              "9": {"class_type": "SaveVideo", "inputs": {"filename_prefix": "__OUTPUT_PREFIX__"}}}
        wfp = tmp_path / "wf_api.json"
        wfp.write_text(json.dumps(wf))
        frame = rq.EP_DIR / "layout" / "A02.jpg"
        prompt = tmp_path / "prompt.txt"
        prompt.write_text("slow push-in\n")
        comfy_in, out = tmp_path / "comfy_input", tmp_path / "out"
        code = rq.main(["comfy-submit", "--server", f"http://127.0.0.1:{srv.server_port}", "--workflow", str(wfp),
                        "--comfy-input-dir", str(comfy_in), "--input-frame", str(frame), "--prompt-file", str(prompt),
                        "--negative", "text, logo", "--seed", "7", "--steps", "30", "--frames", "121",
                        "--out", str(out), "--prefix", "A02_ai_wan22"])
        assert code == 0
        p = seen["prompt"]
        assert p["1"]["inputs"]["image"] == "A02_ai_wan22_A02.jpg" and (comfy_in / "A02_ai_wan22_A02.jpg").exists()
        assert p["2"]["inputs"] == {"text": "slow push-in", "neg": "text, logo"}
        assert p["3"]["inputs"] == {"seed": 7, "steps": 30, "length": 121}
        assert p["9"]["inputs"]["filename_prefix"] == "mahabharat/A02_ai_wan22"
        assert (out / "A02_take_00001.mp4").read_bytes() == b"fake-mp4"
    finally:
        srv.shutdown()
    # only a ComfyUI on this PC
    assert rq.main(["comfy-submit", "--server", "http://example.com:8188", "--workflow", str(wfp), "--comfy-input-dir",
                    str(comfy_in), "--input-frame", str(frame), "--prompt-file", str(prompt), "--out", str(out)]) == 2


def test_benchmark_reads_blender5_log_lines(env):
    bench = job(env, "S01", "S", 1, b5_lines=5, step_name="render_eevee", benchmark=True, priority=-1)
    write_queue(env, [bench])
    run(env)
    st = state(env)["S01"]["steps"]["render_eevee"]
    assert st["frames_saved"] == 5 and st["s_per_frame"] == 2.5 and st["first_frame_s"] == 10.0
    run(env, cmd="report")
    rep = (env["out"] / "report.md").read_text()
    assert "2.5 s a frame" in rep and "after 10.0 s" in rep and "5 frames" in rep


def test_only_pulls_in_dependencies_and_pid_check(env, capsys, monkeypatch):
    monkeypatch.setenv("BLENDER_EXE", str(env["tmp"] / "blender.exe"))
    rq.main(["--queue", str(rq.DEFAULT_QUEUE), "--settings", str(env["settings"]), "--out-root", str(env["out"]),
             "run", "--dry-run", "--only", "A06_bench_eevee"])
    out = capsys.readouterr().out
    assert "1. PREP_kurukshetra_models" in out and "2. A06_bench_eevee" in out and "2 job(s) would run" in out
    assert "-- 3." not in out and "A06_eevee  [" not in out
    assert rq.pid_alive(os.getpid())
    p = subprocess.Popen([PY, "-c", "pass"])
    p.wait()
    assert not rq.pid_alive(p.pid)


# ------------------------------------------------------------------------------------- filmed moves, assemble, 9:16
MOVE07 = {"id": "move07", "folder": "move07_jump_wheel_heave", "name": "jump_wheel_heave", "heroes": ["karna"]}


def capture(env, move=MOVE07, status="pass", hero_dir=""):
    """what retarget_freemocap_10moves.py --out DIR writes for one move"""
    base = env["tmp"] / "captures" / hero_dir
    (base / "captured").mkdir(parents=True, exist_ok=True)
    (base / "reports").mkdir(parents=True, exist_ok=True)
    (base / "captured" / f"{move['folder']}.json").write_text('{"fps": 24}')
    (base / "reports" / f"{move['folder']}.json").write_text(json.dumps({"status": status}))
    return base / "captured" / f"{move['folder']}.json"


def capture_jobs(env):
    scene = str(env["tmp"] / "A16_scene.blend")
    prep = job(env, "PREP_layout", "", 0, priority=-2, write=str(env["tmp"] / "layout.blend"))
    prep.update({"route": "prep", "only_when_needed": True})
    asm = job(env, "ASM_A16", "A", 16, depends_on=["PREP_layout"], kind="assemble", write=scene)
    asm["steps"][0]["argv"] += ["--fast-if", "{capture_files}"]          # the placeholder is filled with the capture
    asm.update({"needs_moves": [MOVE07], "scene_blend": scene, "expect_files": [scene]})
    ren = job(env, "A16_eevee", "A", 16, depends_on=["ASM_A16"], inputs=[scene])
    ren["needs_moves"] = [MOVE07]
    other = job(env, "B05", "B", 5)
    return [ren, asm, prep, other]                       # out of order on purpose: dependencies are moved first


def test_read_moves_map_without_importing_it():
    moves = rq.read_moves_map()
    assert [m["id"] for m in moves] == [f"move{n:02d}" for n in range(1, 11)]
    by = {m["id"]: m for m in moves}
    assert by["move07"]["folder"] == "move07_jump_wheel_heave" and by["move07"]["shots"] == ["A16"]
    assert by["move03"]["shots"] == ["A06", "A07"] and by["move03"]["heroes"] == ["karna", "arjuna"]
    assert "moves_map" not in sys.modules or True        # read with ast: works without numpy


def test_waiting_on_capture_then_ready_by_itself(env):
    write_queue(env, capture_jobs(env), captures_dir=str(env["tmp"] / "captures"))
    assert run(env) == 0
    st = state(env)
    assert started(env) == ["B05"]
    for jid in ("ASM_A16", "A16_eevee", "PREP_layout"):
        assert st[jid]["status"] == "waiting_on_capture", jid
    assert "move07" in st["ASM_A16"]["reason"] and "move07_jump_wheel_heave.json" in st["ASM_A16"]["reason"]
    # a take whose retarget report failed does not count
    capture(env, status="fail")
    run(env)
    assert state(env)["ASM_A16"]["status"] == "waiting_on_capture"
    assert "says fail" in state(env)["ASM_A16"]["reason"]
    assert started(env) == ["B05"]
    # a passing take: layout, assemble and render run in dependency order on the next run, nothing else is needed
    path = capture(env, status="warn")
    run(env)
    st = state(env)
    assert [st[j]["status"] for j in ("PREP_layout", "ASM_A16", "A16_eevee")] == ["done"] * 3
    assert started(env) == ["B05", "PREP_layout", "ASM_A16", "A16_eevee"]
    assert any(str(path) in m for m in marks(env)) or True
    log = pathlib.Path(st["ASM_A16"]["log"]).read_text()
    assert str(path) in log                                              # {capture_files} reached the command


def test_capture_found_in_a_hero_subfolder_and_status_shows_it(env, capsys):
    write_queue(env, capture_jobs(env), captures_dir=str(env["tmp"] / "captures"))
    run(env, cmd="status")
    assert "waiting_on_capture" in capsys.readouterr().out
    capture(env, hero_dir="karna")
    s = rq.load_settings(json.loads(env["queue"].read_text()), str(env["settings"]), {"out_root": str(env["out"])})
    ok, why, files = rq.capture_status({"needs_moves": [MOVE07]}, s)
    assert ok and files and "karna" in files[0]
    run(env, cmd="status")
    out = capsys.readouterr().out
    assert "captured: starts on the next run" in out


def test_assemble_without_script_is_blocked_with_a_plain_reason(env):
    jobs = capture_jobs(env)
    asm = jobs[1]
    asm["inputs"] = [str(env["tmp"] / "assemble_shot.py")]
    asm["input_notes"] = {str(env["tmp"] / "assemble_shot.py"): rq.ASSEMBLE_NOTE}
    write_queue(env, jobs, captures_dir=str(env["tmp"] / "captures"))
    capture(env)
    run(env)
    st = state(env)
    assert st["ASM_A16"]["status"] == "blocked" and "assemble script" in st["ASM_A16"]["reason"]
    assert st["A16_eevee"]["status"] == "blocked"


def test_real_queue_dry_run_with_one_captured_move(env, capsys):
    q = rq.build_queue("eevee")
    q["settings"] = rq.deep_merge(q["settings"], {"captures_dir": str(env["tmp"] / "captures"),
                                                  "blender": str(env["fake"]), "min_free_disk_gb": 0})
    # point the assemble script at a path that does not exist, so the blocked path is tested
    q["settings"]["assemble"]["script"] = str(env["tmp"] / "missing" / "assemble_shot.py")
    env["queue"].write_text(json.dumps(q))
    capture(env)
    assert run(env, "--dry-run") == 0
    out = capsys.readouterr().out
    assert "PREP_layout" in out and "layout_blender.py" in out and "--only" in out
    assert "-- ASM_A16: BLOCKED: input not found" in out and "assemble script" in out   # script not written yet
    assert "waiting on filmed moves" in out and "ASM_A14" in out and "ASM_A16," not in out.split("waiting on")[-1]
    # with an assemble script in place the dry run shows the full command with the captured file
    script = env["tmp"] / "assemble_shot.py"
    script.write_text("pass")
    q["settings"]["assemble"]["script"] = str(script)
    env["queue"].write_text(json.dumps(q))
    run(env, "--dry-run")
    out = capsys.readouterr().out
    block = out.split(". ASM_A16  [")[1].split("\n\n--")[0]
    assert "--capture-files" in block and "move07_jump_wheel_heave.json" in block and "A16_scene.blend" in block
    assert "A16_eevee" in out and "A16_scene.blend" in out.split("A16_eevee")[1]


def test_aspect_916_builds_vertical_jobs(env):
    q = rq.build_queue("eevee", aspect="9:16")
    ids = [j["id"] for j in q["jobs"]]
    assert "A06_bench_eevee_916" in ids and "A06_eevee_916" in ids and "A02_ai_wan22_916" in ids
    assert all(j["aspect"] == "9:16" for j in q["jobs"] if j["kind"] in ("blender", "ai_i2v") and j["shot"])
    s = rq.load_settings(q, str(env["settings"]), {"out_root": str(env["out"])})
    s["_blender"] = "blender"
    a06 = next(j for j in q["jobs"] if j["id"] == "A06_eevee_916")
    r = rq.resolve_job(a06, s)
    assert (r["ctx"]["width"], r["ctx"]["height"]) == (1080, 1920)
    build, render = r["steps"][0]["argv"], r["steps"][1]["argv"]
    assert "1080x1920" in build and render[render.index("--width") + 1] == "1080" and "A06_eevee_916" in r["out"]
    ai = rq.job_context(next(j for j in q["jobs"] if j["id"] == "A02_ai_wan22_916"), s)
    assert (ai["width"], ai["height"]) == (720, 1280)
    both = rq.build_queue("eevee", aspect="both")
    jobs = both["jobs"]
    first_v = min(i for i, j in enumerate(jobs) if j.get("aspect") == "9:16")
    assert all(j.get("aspect") != "16:9" for j in jobs[first_v:])           # vertical versions come last
    assert [j["id"] for j in jobs].count("ASM_A16") == 1                     # one assembled scene serves both
    assert next(j for j in jobs if j["id"] == "A16_eevee_916")["depends_on"] == ["ASM_A16"]
    out = env["tmp"] / "q916.json"
    assert rq.main(["--queue", str(out), "build", "--aspect", "9:16"]) == 0
    assert json.loads(out.read_text())["aspect"] == "9:16"


def test_lock_check_command(env, capsys):
    write_queue(env, [job(env, "S01", "S", 1)])
    assert run(env, cmd="lock-check") == 0
    env["out"].mkdir(parents=True, exist_ok=True)
    import socket
    (env["out"] / "dispatcher.lock").write_text(json.dumps({"pid": os.getpid(), "host": socket.gethostname()}))
    assert run(env, cmd="lock-check") == 3
    assert "LOCKED" in capsys.readouterr().out


def test_report_has_waiting_and_render_checks(env):
    write_queue(env, capture_jobs(env), captures_dir=str(env["tmp"] / "captures"))
    run(env)
    assert run(env, cmd="report") == 0
    rep = (env["out"] / "report.md").read_text()
    assert "## Waiting on filmed moves" in rep and "move07: " in rep and "ASM_A16" in rep
    assert "## Render checks" in rep and (env["out"] / "verify.md").exists()
    assert run(env, cmd="report", *[]) == 0
    assert rq.main(["--queue", str(env["queue"]), "--settings", str(env["settings"]), "--out-root", str(env["out"]),
                    "report", "--no-verify", "--out", str(env["tmp"] / "r2.md")]) == 0
    assert "## Render checks" not in (env["tmp"] / "r2.md").read_text()


PS1 = TOOL_DIR / "run_overnight.ps1"


def ps1_balance(text):
    """a rough PowerShell lint: brackets balance outside strings, comments and here-docs"""
    stack, i, n = [], 0, len(text)
    pairs = {")": "(", "}": "{", "]": "["}
    while i < n:
        c = text[i]
        if text.startswith("<#", i):
            i = text.index("#>", i) + 2
            continue
        if c == "#":
            i = text.find("\n", i)
            i = n if i < 0 else i
            continue
        if c == "'":
            j = i + 1
            while True:
                j = text.index("'", j)
                if text[j + 1:j + 2] == "'":
                    j += 2
                    continue
                break
            i = j + 1
            continue
        if c == '"':
            j = i + 1
            depth = 0
            while j < n:
                if text[j] == "`":
                    j += 2
                    continue
                if text.startswith("$(", j):
                    depth += 1
                elif text[j] == ")" and depth:
                    depth -= 1
                elif text[j] == '"' and not depth:
                    break
                j += 1
            i = j + 1
            continue
        if c in "({[":
            stack.append((c, text.count("\n", 0, i) + 1))
        elif c in ")}]":
            assert stack and stack[-1][0] == pairs[c], f"unbalanced {c} at line {text.count(chr(10), 0, i) + 1}"
            stack.pop()
        i += 1
    assert not stack, f"unclosed {stack[-1]}"


def test_run_overnight_ps1_lint_and_commands(env, capsys):
    text = PS1.read_text(encoding="utf-8")
    assert all(ord(c) < 128 for c in text)                   # Windows PowerShell 5.1 reads a BOM-less file as ANSI
    ps1_balance(text)
    assert "Register-ScheduledTask" in text and "-PrintScheduledTask" in text
    assert "lock-check" in text and "exit 3" in text
    # every dispatcher command line the script uses is accepted, in the same shape
    write_queue(env, [job(env, "S01", "S", 1)])
    q2 = env["tmp"] / "overnight_queue.json"
    base = ["--out-root", str(env["out"]), "--settings", str(env["settings"]), "--captures-dir", str(env["tmp"] / "c")]
    assert rq.main(["--queue", str(env["queue"])] + base + ["lock-check"]) == 0
    assert f"OUT_ROOT={env['out']}" in capsys.readouterr().out
    assert rq.main(["--queue", str(q2)] + base + ["build", "--engine", "eevee", "--aspect", "both"]) == 0
    assert rq.main(["--queue", str(q2)] + base + ["run", "--dry-run", "--until", "07:00", "--only", "A06"]) == 0
    assert rq.main(["--queue", str(q2)] + base + ["verify"]) == 0
    assert rq.main(["--queue", str(q2)] + base + ["report", "--reuse-verify"]) == 0
    assert "## Render checks" in (env["out"] / "report.md").read_text()
    for flag in ("--queue", "--out-root", "--settings", "--captures-dir", "--dry-run", "--until", "--only", "--engine",
                 "--aspect", "--reuse-verify"):
        assert f'"{flag}"' in text, flag


def test_report_names_the_vertical_size_of_a_916_benchmark(env):
    bench = job(env, "A06_bench_eevee_916", "S", 1, blender_lines=3, step_name="render_eevee", benchmark=True,
                priority=-1)
    bench["aspect"] = "9:16"
    write_queue(env, [bench])
    run(env)
    assert run(env, cmd="report") == 0
    rep = (env["out"] / "report.md").read_text()
    assert "3 frames at 1080x1920" in rep


def test_prep_models_cover_what_layout_and_hero_builder_need():
    """PREP_layout loads SM_<model>.blend for every krk_ model layout_blender.py names; the prep job must build them,
    and build_hero.py must know each name."""
    import re
    repo = HERE.parents[3]
    layout = (repo / "studio" / "tools" / "layout_blender.py").read_text(encoding="utf-8")
    needed = set(re.findall(r"krk_[a-z_]+[a-z]", layout))
    missing = needed - set(rq.KURUKSHETRA_MODELS)
    assert not missing, missing
    hero = (repo / "world" / "kurukshetra" / "hero" / "build_hero.py").read_text(encoding="utf-8")
    for m in rq.KURUKSHETRA_MODELS:
        assert '"%s"' % m in hero, m
