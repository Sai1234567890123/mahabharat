#!/usr/bin/env python3
"""Overnight render queue for the teaser "The Anjalika" on Naveen's RTX 5090 (decision B in docs/NEXT_TASKS.md).

Python 3.13, standard library only. Written for Windows first (the 5090 is an Alienware on Windows 11); also runs on
Linux, which is where the tests run. Plain-language guide for Naveen: docs/NAVEEN_5090_RUNBOOK.md.

  python render_queue_dispatcher.py build   [--engine eevee|cycles] [--aspect 16:9|9:16|both] [--ai-models wan2.2,ltx]
                                            [--out QUEUE.json]
  python render_queue_dispatcher.py init-settings          (writes your own settings file once; never overwrites)
  python render_queue_dispatcher.py run     [--dry-run] [--until 07:00] [--only A06,A02] [--max-jobs N] [--retry-failed]
  python render_queue_dispatcher.py status
  python render_queue_dispatcher.py verify  [--only A06] [--every N]       (verify_renders.py: checks the renders)
  python render_queue_dispatcher.py report  [--out report.md] [--no-verify | --reuse-verify]
  python render_queue_dispatcher.py lock-check                             (exit 3 while a run holds the lock)
  python render_queue_dispatcher.py comfy-submit --workflow WF_API.json ...   (used by the ai command template)
  global options before the command: --queue Q --settings F --out-root DIR --captures-dir DIR
  run_overnight.ps1 (next to this file) does lock-check, build, dry run, run --until 07:00, verify and report in one go.

build   reads studio/episodes/ep01_arjuna_vs_karna/shots.json and writes render_queue.json: one job per teaser shot.
        route 3d -> a Blender job (EEVEE by default, Cycles with --engine cycles) when a shot build script exists for
        that shot (A06 today). A shot that needs filmed moves (moves_map.py, read with ast) gets two jobs that are
        "waiting_on_capture" until the retarget output for its moves is in the captures folder
        (<captures_dir>/captured/<move folder>.json, written by retarget_freemocap_10moves.py --out <captures_dir>,
        with a reports/<move folder>.json that says pass or warn): ASM_<shot> (assemble: layout.blend + captured
        moves -> <shot>_scene.blend, command template settings.assemble.command) and right after it the render job.
        Then they start by themselves on the next run; PREP_layout (layout.blend) runs only once one is captured.
        Other 3d shots are "blocked" with the reason. route ai -> an image-to-video job (Wan 2.2 or LTX) driven by our
        own key frame and the shot's prompt from motion_prompts.md. The command for the video model is a template in
        the settings, because only Naveen knows where it is installed. Order: the EEVEE benchmark on A06 first (task
        11), then grade S > A > B > C, then teaser order; a job always comes after the jobs it waits on. Frame range =
        dur x fps. --aspect 9:16 builds vertical jobs (settings.vertical, 1080x1920; ids end in _916) for Shorts;
        both builds the 16:9 jobs, then the vertical ones.
run     works through the queue in that order, one GPU job at a time. Resumable: progress lives in state.json in the
        output folder; finished jobs are skipped, failed jobs are retried up to max_attempts, every job has a timeout.
        Before each job: GPU temperature and free memory (nvidia-smi), free disk space, the --until time and a STOP
        file in the output folder. Logs go to <out_root>/runs/<date_time>/. Ctrl-C stops cleanly (the job that was
        running goes back to pending). --dry-run prints the commands and runs nothing.
status  prints a table of every job (pending, running, done, failed, waiting_on_capture, blocked).
verify  frames complete (dur x fps), not empty/black/white/flat, the right size and shape, video lengths (verify.md).
report  writes a markdown summary (report.md, with the verify results) to send back to sai.

What it never does: upload anything anywhere, delete or overwrite a render (Blender is told not to overwrite frames that
exist), touch a cloud account, or change Windows settings. While it runs it asks Windows not to go to sleep (the screen
may still turn off); that request ends when the dispatcher exits (--allow-sleep turns it off).

Settings, lowest to highest priority: the "settings" block of render_queue.json, your own settings file
(init-settings writes it to %USERPROFILE%\\.mahabharat\\render_queue_settings.json; --settings or the environment
variable RENDER_QUEUE_SETTINGS point elsewhere), the environment variable BLENDER_EXE, then command-line flags.

When this file is run by Blender itself (`blender -b scene.blend --python render_queue_dispatcher.py ... -- blender-setup
--engine EEVEE`), it only sets the render engine, samples, size, GPU device and "don't overwrite frames", then Blender
goes on to render. That is how the render step switches a shot file to EEVEE or Cycles on the GPU.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import glob
import json
import os
import pathlib
import platform
import re
import shutil
import signal
import socket
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
EPISODE = "ep01_arjuna_vs_karna"
EP_DIR = REPO / "studio" / "episodes" / EPISODE
SHOTS_JSON = EP_DIR / "shots.json"
MOTION_PROMPTS = EP_DIR / "motion_prompts.md"
NEXT_TASKS = REPO / "docs" / "NEXT_TASKS.md"
DEFAULT_QUEUE = HERE / "render_queue.json"
IS_WIN = os.name == "nt"
FPS = 24                                    # every teaser script renders at 24 fps (shot_a06_*, moves_ep01_demo, teaser_fx)
GRADE_RANK = {"S": 0, "A": 1, "B": 2, "C": 3}
STATUSES = ("pending", "running", "done", "failed", "waiting_on_capture", "blocked")
MOVES_MAP = HERE / "moves_map.py"
ASPECTS = ("16:9", "9:16")
SET_ME = "<SET ME"

# The 10 battle moves sai films (docs/NEXT_TASKS.md, "film the 10 battle moves"). Used only when that table can't be read.
FALLBACK_MOVES = {
    1: ("Bow salute", ["A03"]), 2: ("Full draw to the cheek, hold, release", ["A04", "A07", "A19"]),
    3: ("Fast volley", ["A06", "A07"]), 4: ("Draw to the ear, release", ["A10", "A11"]),
    5: ("Hit on the head, drop to one knee", ["A14"]), 6: ("Rise from one knee, lift the bow", ["A15"]),
    7: ("Jump down, heave the wheel", ["A16"]), 8: ("Open palm: wait", ["A17"]),
    9: ("Charioteer: reins, foot press", ["A05", "A13"]), 10: ("Lower the bow, stand still", ["A20", "A22"]),
}
# Shots that need no filmed move but still have no shot build script.
NO_MOVE_NOTES = {
    "A01": "FX-only shot. Its FX layout draft is studio/fx/teaser_fx.py (CPU compositing, not a GPU render); "
           "the final shot build script is not written yet",
    "A12": "sky and FX shot (the snake arrow's line); no shot build script yet",
    "A18": "banner-fall shot; no shot build script yet",
    "A09": "split-screen close-ups (move 'exhausted' in moves_ep01.py); no shot build script yet",
}
# layout_blender.py (the PREP_layout job) also needs krk_duryodhana_chariot and krk_horse_team_dark.
KURUKSHETRA_MODELS = ["krk_ape_banner", "krk_arjuna_chariot", "krk_arrow_cluster", "krk_chariot_wreck",
                      "krk_duryodhana_chariot", "krk_horse_team", "krk_horse_team_dark",
                      "krk_kaurava_soldier", "krk_kaurava_soldier_b", "krk_pandava_archer", "krk_pandava_archer_b",
                      "krk_pandava_cavalry", "krk_rank_chariot", "krk_rank_chariot_red", "krk_war_drum_cart",
                      "krk_war_elephant", "krk_war_elephant_red", "krk_war_tent", "krk_war_tent_red"]

DEFAULT_SETTINGS = {
    "_help": "Edit your own copy (init-settings), not this block. Empty strings mean: find it automatically.",
    "blender": "",                      # empty: BLENDER_EXE, then blender on PATH, then C:\Program Files\Blender Foundation
    "blender_version_prefix": "5.3",    # decision E: Blender 5.3 only for season 1
    "python": "",                       # empty: the repo's .venv, then the Python running this script
    "out_root": "",                     # empty: %USERPROFILE%\MahabharatRenders\ep01_teaser (outside the repo and OneDrive)
    "kurukshetra_models": "",           # empty: <out_root>\_prep\kurukshetra_hero (built by the prep job)
    "karna_fulldraw_blend": "",         # empty: the newest studio\cast\karna\model\rig\karna_fulldraw_v*.blend
    "width": 1920, "height": 1080,
    "vertical": {"width": 1080, "height": 1920},   # --aspect 9:16 jobs (Shorts / Reels)
    "captures_dir": "",                 # empty: <out_root>\_captures. The retarget's --out folder (captured\<move>.json)
    "capture_accept": ["pass", "warn"], # retarget report statuses that count as captured (reports\<move>.json)
    "layout_blend": "",                 # empty: <out_root>\_prep\layout\layout.blend (built by PREP_layout)
    "assemble": {
        "_help": "Task 6b: layout + captured move -> one shot .blend. {assemble_script} is the script below; "
                 "{capture_files} lists the captured move files, separated by the system's path separator.",
        "script": "{repo}/studio/tools/moves_automation/assemble_shot.py",
        "command": ["{blender}", "-b", "--factory-startup", "--python", "{assemble_script}", "--",
                    "--shot", "{shot}", "--layout", "{layout_blend}", "--captures", "{captures_dir}",
                    "--moves", "{moves}", "--capture-files", "{capture_files}", "--heroes", "{heroes}",
                    "--frames", "{frame_start}-{frame_end}", "--fps", "{fps}", "--size", "{width}x{height}",
                    "--out", "{scene_blend}"],
        "timeout_min": 45,
    },
    "eevee_samples": 64, "cycles_samples": 128, "cycles_device": "OPTIX",
    "max_attempts": 2, "retry_wait_s": 60, "default_timeout_min": 240,
    "min_free_disk_gb": 40,
    "gpu": {"nvidia_smi": "nvidia-smi", "required": False, "pause_above_c": 83, "resume_below_c": 75,
            "kill_above_c": 92, "min_free_vram_mb": 6000, "vram_wait_min": 20, "poll_s": 30},
    "ai": {
        "fps": 24,
        "negative": "",                 # empty: the NEGATIVE line of studio/tools/gen_video.py
        "input_frames": {},             # {"A02": "C:\\path\\to\\locked_frame.png"} overrides the frame build picked
        "command_examples": {
            "comfyui": ["{python}", "{dispatcher}", "comfy-submit", "--workflow", "C:\\ComfyUI\\mahabharat\\wan22_i2v_api.json",
                        "--comfy-input-dir", "C:\\ComfyUI\\ComfyUI\\input", "--input-frame", "{input_frame}",
                        "--prompt-file", "{prompt_file}", "--negative", "{negative}", "--seed", "{seed}",
                        "--steps", "{steps}", "--frames", "{num_frames}", "--width", "{width}", "--height", "{height}",
                        "--fps", "{fps}", "--out", "{out}", "--prefix", "{job}", "--timeout-min", "85"],
            "_note": "Copy one of these into models[...].command and change the two C:\\ComfyUI paths to yours.",
        },
        "models": {
            "wan2.2": {
                "command": [SET_ME + ": the command that runs Wan 2.2 image-to-video on this PC. Use the placeholders "
                            "{python} {input_frame} {prompt} {prompt_file} {negative} {out} {steps} {seed} {num_frames} "
                            "{fps} {width} {height}. See docs/NAVEEN_5090_RUNBOOK.md, part 6>"],
                "cwd": "", "steps": 40, "seed": 1, "width": 1280, "height": 720, "timeout_min": 90,
                "frames_rule": "4n+1",
            },
            "ltx": {
                "command": [SET_ME + ": the command that runs LTX-Video image-to-video on this PC (same placeholders)>"],
                "cwd": "", "steps": 30, "seed": 1, "width": 1216, "height": 704, "timeout_min": 60,
                "frames_rule": "8n+1",
            },
        },
    },
}


# ------------------------------------------------------------------------------------------------------------- helpers
def now() -> dt.datetime:
    return dt.datetime.now()


def iso(t: float | None) -> str:
    return dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S") if t else ""


def hms(s: float | None) -> str:
    if s is None:
        return ""
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def deep_merge(base: dict, over: dict) -> dict:
    out = json.loads(json.dumps(base))
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def read_json(p: pathlib.Path, default=None):
    try:
        return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def write_json_atomic(p: pathlib.Path, data) -> None:
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for _ in range(20):                       # Windows: a virus scanner or an editor can hold the file for a moment
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            time.sleep(0.25)
    os.replace(tmp, p)


def newest_version(pattern: str) -> str:
    """newest file of a _vN family: karna_fulldraw_v7.blend over _v6 and the unversioned one"""
    def ver(f):
        m = re.search(r"_v(\d+)\.[^.]+$", f)
        return int(m.group(1)) if m else 0
    files = sorted(glob.glob(pattern), key=ver)
    return files[-1] if files else ""


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if IS_WIN:                                # os.kill(pid, 0) would TERMINATE the process on Windows
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.windll.kernel32
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k32.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        k32.CloseHandle.argtypes = (wintypes.HANDLE,)
        h = k32.OpenProcess(0x1000, False, pid)            # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = wintypes.DWORD()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259              # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:                                      # Linux: a zombie (exited, not yet reaped) is not running
        with open(f"/proc/{pid}/stat", encoding="ascii", errors="replace") as f:
            return f.read().rsplit(")", 1)[-1].split()[0] != "Z"
    except (OSError, IndexError):
        return True


def keep_awake(on: bool) -> None:
    """Windows only: ask the system not to sleep while the queue runs (ES_CONTINUOUS | ES_SYSTEM_REQUIRED)."""
    if not IS_WIN:
        return
    try:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))
    except Exception:
        pass


# ------------------------------------------------------------------------------------------------------------ settings
def default_settings_file() -> pathlib.Path:
    return pathlib.Path.home() / ".mahabharat" / "render_queue_settings.json"


def load_settings(queue: dict, settings_file: str | None = None, overrides: dict | None = None) -> dict:
    s = deep_merge(DEFAULT_SETTINGS, queue.get("settings", {}))
    f = settings_file or os.environ.get("RENDER_QUEUE_SETTINGS") or ""
    path = pathlib.Path(f).expanduser() if f else default_settings_file()
    local = read_json(path, None)
    if local is None and f:
        raise SystemExit(f"settings file not found: {path}")
    if local:
        s = deep_merge(s, local)
    s["_settings_file"] = str(path) if local else ""
    if os.environ.get("BLENDER_EXE"):
        s["blender"] = os.environ["BLENDER_EXE"]
    for k, v in (overrides or {}).items():
        if v not in (None, ""):
            s[k] = v
    if not s.get("out_root"):
        s["out_root"] = str(pathlib.Path.home() / "MahabharatRenders" / "ep01_teaser")
    s["out_root"] = str(pathlib.Path(os.path.expandvars(s["out_root"])).expanduser())
    if not s.get("kurukshetra_models"):
        s["kurukshetra_models"] = str(pathlib.Path(s["out_root"]) / "_prep" / "kurukshetra_hero")
    if not s.get("captures_dir"):
        s["captures_dir"] = str(pathlib.Path(s["out_root"]) / "_captures")
    s["captures_dir"] = str(pathlib.Path(os.path.expandvars(s["captures_dir"])).expanduser())
    if not s.get("layout_blend"):
        s["layout_blend"] = str(pathlib.Path(s["out_root"]) / "_prep" / "layout" / "layout.blend")
    if not s.get("karna_fulldraw_blend"):
        s["karna_fulldraw_blend"] = newest_version(str(REPO / "studio/cast/karna/model/rig/karna_fulldraw*.blend"))
    if not s.get("python"):
        venv = REPO / (".venv/Scripts/python.exe" if IS_WIN else ".venv/bin/python")
        s["python"] = str(venv) if venv.exists() else sys.executable
    return s


def find_blender(configured: str = "") -> str:
    """Same search as studio/setup/install_workstation.ps1 (FindBlender), preferring a 5.3 install."""
    if configured:
        return configured
    w = shutil.which("blender")
    if w:
        return w
    if IS_WIN:
        roots = [os.environ.get("ProgramFiles", r"C:\Program Files") + r"\Blender Foundation"]
    else:
        roots = ["/opt", "/usr/local", str(pathlib.Path.home() / "blender")]
    cands = []
    for r in roots:
        cands += glob.glob(os.path.join(r, "**", "blender.exe" if IS_WIN else "blender"), recursive=True)
    cands = [c for c in cands if os.path.isfile(c)]
    cands.sort(reverse=True)
    for c in cands:
        if "5.3" in c:
            return c
    return cands[0] if cands else ""


def blender_version(exe: str) -> str:
    try:
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-expr",
                            "import bpy; print('BLENDER_VERSION', bpy.app.version_string)"],
                           capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"ERROR {e.__class__.__name__}"
    m = re.search(r"BLENDER_VERSION (\S+)", r.stdout)
    return m.group(1) if m else "ERROR no version printed"


# --------------------------------------------------------------------------------------------------------------- build
def read_moves_table() -> dict:
    """{move number: (name, [shots])} from the 'film the 10 battle moves' table of docs/NEXT_TASKS.md"""
    moves = {}
    try:
        text = NEXT_TASKS.read_text(encoding="utf-8")
    except OSError:
        return dict(FALLBACK_MOVES)
    sec = text.split("film the 10 battle moves", 1)[-1].split("\n## ", 1)[0]
    for line in sec.splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*((?:A\d\d[ ,]*)+)\|\s*$", line)
        if m:
            moves[int(m.group(1))] = (re.split(r"[,:(]", m.group(2))[0].strip(), re.findall(r"A\d\d", m.group(3)))
    return moves or dict(FALLBACK_MOVES)


def read_moves_map(path: pathlib.Path = MOVES_MAP) -> list:
    """[{id, folder, name, shots, heroes, description}] from the MOVES list of moves_map.py, read with ast (no import:
    moves_map needs numpy, and this dispatcher stays standard library only). Falls back to the NEXT_TASKS table."""
    keep = ("id", "folder", "name", "shots", "heroes", "description")
    try:
        tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MOVES" for t in node.targets):
                out = []
                for el in node.value.elts:
                    if not (isinstance(el, ast.Call) and getattr(el.func, "id", "") == "dict"):
                        continue
                    kw = {k.arg: k.value for k in el.keywords if k.arg in keep}
                    m = {}
                    for k, v in kw.items():
                        try:
                            m[k] = ast.literal_eval(v)
                        except ValueError:
                            pass
                    if m.get("id") and m.get("shots"):
                        m.setdefault("folder", m["id"])
                        m.setdefault("name", m["folder"])
                        m.setdefault("heroes", [])
                        out.append(m)
                if out:
                    return out
    except (OSError, SyntaxError):
        pass
    return [{"id": f"move{n:02d}", "folder": f"move{n:02d}", "name": name, "shots": ids, "heroes": [],
             "description": name} for n, (name, ids) in sorted(read_moves_table().items())]


def find_capture(move: dict, captures_dir: str) -> tuple[str, str]:
    """(path of the captured move file or '', retarget report status or ''). The retarget CLI
    (retarget_freemocap_10moves.py --out DIR) writes DIR/captured/<folder>.json and DIR/reports/<folder>.json;
    DIR may also hold one folder per hero (DIR/karna/captured/...), or point straight at a captured folder."""
    folder = move.get("folder") or move["id"]
    base = pathlib.Path(captures_dir)
    bases = [base]
    if base.is_dir():
        bases += sorted(p for p in base.iterdir() if p.is_dir() and p.name not in ("captured", "reports"))
    for b in bases:
        for cand in (b / "captured" / f"{folder}.json", b / f"{folder}.json"):
            if cand.is_file():
                rep = cand.parent.parent / "reports" / f"{folder}.json" if cand.parent.name == "captured" else None
                status = ""
                if rep and rep.is_file():
                    try:
                        status = str(json.loads(rep.read_text(encoding="utf-8")).get("status", ""))
                    except (OSError, ValueError):
                        status = "unreadable"
                return str(cand), status
    return "", ""


def capture_status(job: dict, s: dict) -> tuple[bool, str, list]:
    """(all captured, reason when not, captured files) for a job that needs filmed moves"""
    need = job.get("needs_moves") or []
    accept = [str(x) for x in s.get("capture_accept", ["pass", "warn"])]
    files, missing, bad = [], [], []
    for mv in need:
        path, status = find_capture(mv, s["captures_dir"])
        if not path:
            missing.append(mv)
        elif status and status not in accept:
            bad.append((mv, status))
        else:
            files.append(path)
    if missing:
        names = ", ".join(f"{m['id']} ({m.get('name', '')})" for m in missing)
        return False, (f"waiting on the filmed {names}: no captured/{missing[0].get('folder', missing[0]['id'])}.json "
                       f"in {s['captures_dir']} yet (run the retarget with --out pointing there)"), files
    if bad:
        names = ", ".join(f"{m['id']} (retarget report says {st})" for m, st in bad)
        return False, (f"captured but not accepted: {names}; re-film or re-run the retarget, or add the status to "
                       "settings.capture_accept"), files
    return True, "", files


def read_motion_prompts() -> dict:
    """{shot: prompt} from motion_prompts.md. The Sound line is dropped: these video models make no sound."""
    out = {}
    try:
        text = MOTION_PROMPTS.read_text(encoding="utf-8")
    except OSError:
        return out
    for m in re.finditer(r"^## (A\d\d)\s*\n+```\n(.*?)\n```", text, re.S | re.M):
        lines = [ln for ln in m.group(2).splitlines() if not ln.startswith("Sound:")]
        out[m.group(1)] = "\n".join(lines).strip()
    return out


def read_negative() -> str:
    """the NEGATIVE prompt of studio/tools/gen_video.py, read without importing that (paid) script"""
    try:
        tree = ast.parse((REPO / "studio/tools/gen_video.py").read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return ""
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "NEGATIVE" for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except ValueError:
                return ""
    return ""


def pick_input_frame(shot: str, route_note: str = "", mode: str = "auto") -> tuple[str, str]:
    """Our own frame for an ai shot (decision A: always our own render or locked key frame).
    auto follows the shot card's route_note: "...key frame" -> the key frame, "...render" -> our 3D layout render.
    A key frame is an approved frames/<shot>_vN.png when there is one, else the best key frame candidate (not locked)."""
    def rel(p):
        return "{repo}/" + pathlib.Path(p).relative_to(REPO).as_posix()
    layout = EP_DIR / "layout" / f"{shot}.jpg"
    if mode == "auto":
        mode = "keyframe" if "key frame" in route_note.lower() else "layout"
    if mode == "layout" and layout.exists():
        return rel(layout), "our 3D layout render (layout/, stand-in figures), as the shot card asks"
    approved = newest_version(str(EP_DIR / "frames" / f"{shot}_v*.png"))
    if approved:
        return rel(approved), "approved frame (frames/)"
    cand = EP_DIR / "keyframes_nb3" / "best" / f"{shot}.jpg"
    if cand.exists():
        return rel(cand), "key frame CANDIDATE, not locked yet (task 4: sai picks); a test input only"
    return rel(layout), "our 3D layout render (no key frame yet); a test input only"


def frames_rule(n: int, rule: str) -> int:
    m = re.fullmatch(r"(\d+)n\+1", rule or "")
    if not m:
        return n
    k = int(m.group(1))
    return ((max(n - 1, 0) + k - 1) // k) * k + 1


def scan_shot_scripts() -> dict:
    """studio/tools/blender/shot_<id>_*.py, so a new shot script is noticed even before it has a recipe here"""
    found = {}
    for p in sorted((REPO / "studio/tools/blender").glob("shot_a[0-9][0-9]_*.py")):
        sid = "A" + p.name[6:8]
        found.setdefault(sid, []).append(p.name)
    return found


def blender_render_steps(engine: str, frame_start: int, frame_end: int, scene: str = "{out}/a06_scene.blend") -> list:
    return [{
        "name": f"render_{engine.lower()}",
        "gpu": True,
        "argv": ["{blender}", "-b", scene, "--python", "{dispatcher}",
                 "-o", "{out}/frames/####", "-F", "PNG", "-x", "1", "-s", str(frame_start), "-e", str(frame_end), "-a",
                 "--", "blender-setup", "--engine", engine, "--samples", "{samples}", "--width", "{width}",
                 "--height", "{height}", "--compute-device", "{cycles_device}"],
    }]


def recipe_a06(engine: str, job_id: str, frame_start: int, frame_end: int, bench: bool) -> dict:
    """A06: the only teaser shot with a shot build script today (shot_a06_volley_v3_look.py, the web-series look).
    Step 1 builds the animated shot file once (CPU; --frames 1-0 renders no frame, it only saves a06_scene.blend and
    fx.json). Step 2 renders that file on the GPU. Step 3 (optional) is the 2D FX and grade pass to an mp4 preview."""
    steps = [{
        "name": "build_scene",
        "gpu": False,
        "skip_if_exists": "{out}/a06_scene.blend",
        "argv": ["{blender}", "-b", "--factory-startup", "--python",
                 "{repo}/studio/tools/blender/shot_a06_volley_v3_look.py", "--",
                 "{karna_fulldraw_blend}", "{out}", "--size", "{width}x{height}", "--frames", "1-0",
                 "--world", "{kurukshetra_models}"],
    }]
    steps += blender_render_steps(engine, frame_start, frame_end)
    if not bench:
        steps.append({
            "name": "post_preview",
            "gpu": False, "optional": True,
            "skip_if_exists": "{out}/" + job_id + "_post_web.mp4",
            "argv": ["{python}", "{repo}/studio/tools/fx_a06_post.py", "{out}", "{out}/" + job_id + "_post_web.mp4",
                     "--look", "web"],
        })
    return {
        "steps": steps,
        "inputs": ["{karna_fulldraw_blend}", "{repo}/studio/tools/blender/shot_a06_volley_v3_look.py"]
                  + ["{kurukshetra_models}/SM_" + m + ".blend" for m in KURUKSHETRA_MODELS],
        "depends_on": ["PREP_kurukshetra_models"],
        "script": "studio/tools/blender/shot_a06_volley_v3_look.py",
    }


SHOT_RECIPES = {"A06": recipe_a06}
ASSEMBLE_NOTE = ("the assemble script (task 6b: layout + captured move -> shot .blend) is not written yet; write "
                 "studio/tools/moves_automation/assemble_shot.py, or point settings.assemble.command at your own")


def aspect_suffix(aspect: str) -> str:
    return "" if aspect == "16:9" else "_" + aspect.replace(":", "")


def build_queue(engine: str = "eevee", ai_models: list | None = None, old_settings: dict | None = None,
                shots_path: pathlib.Path = SHOTS_JSON, ai_input: str = "auto", aspect: str = "16:9") -> dict:
    engine = engine.upper()
    if engine not in ("EEVEE", "CYCLES"):
        raise SystemExit("--engine must be eevee or cycles")
    aspects = list(ASPECTS) if aspect == "both" else [aspect]
    if any(a_ not in ASPECTS for a_ in aspects):
        raise SystemExit("--aspect must be 16:9, 9:16 or both")
    ai_models = ai_models or ["wan2.2"]
    data = json.loads(pathlib.Path(shots_path).read_text(encoding="utf-8"))
    shots = data["shots"]
    moves = read_moves_map()
    move_of = {}
    for mv in moves:
        for sid in mv["shots"]:
            move_of.setdefault(sid, []).append({k: mv[k] for k in ("id", "folder", "name", "heroes")})
    prompts = read_motion_prompts()
    scripts = scan_shot_scripts()
    sfx = engine.lower()
    jobs = []

    def base(sh, order, job_id, kind, asp="16:9"):
        dur = float(sh["dur"])
        fps = FPS
        n = int(round(dur * fps))
        return {
            "id": job_id, "shot": sh["id"], "kind": kind, "route": sh.get("route", "3d"), "grade": sh.get("grade", "C"),
            "teaser_order": order, "dur_s": dur, "fps": fps, "frames": n, "frame_start": 0, "frame_end": n - 1,
            "aspect": asp, "out": "{out_root}/jobs/" + job_id, "timeout_min": None, "depends_on": [], "inputs": [],
            "steps": [], "needs_moves": [], "blocked_reason": "", "notes": "",
        }

    # the shared prep job: the Kurukshetra battle models the A06 field is built from (CPU, once)
    jobs.append({
        "id": "PREP_kurukshetra_models", "shot": "", "kind": "blender", "route": "prep", "grade": "",
        "teaser_order": 0, "dur_s": 0, "fps": FPS, "frames": 0, "frame_start": 0, "frame_end": -1, "aspect": "",
        "out": "{kurukshetra_models}", "timeout_min": 120, "depends_on": [], "inputs": [
            "{repo}/world/kurukshetra/hero/build_hero.py"],
        "steps": [{"name": "build_models", "gpu": False,
                   "skip_if_exists": ["{kurukshetra_models}/SM_" + m + ".blend" for m in KURUKSHETRA_MODELS],
                   "argv": ["{blender}", "-b", "--factory-startup", "--python",
                            "{repo}/world/kurukshetra/hero/build_hero.py", "--", "{kurukshetra_models}"]
                           + KURUKSHETRA_MODELS + ["--no-render"]}],
        "needs_moves": [], "blocked_reason": "", "priority": -2, "benchmark": False,
        "notes": "Builds the 17 Kurukshetra battle models (SM_krk_*.blend) that shot_a06_volley_v3_look.py places on "
                 "the field. CPU only, once; skipped when they exist.",
    })
    capture_shots = [sh["id"] for sh in shots if sh.get("route", "3d") != "ai" and sh["id"] not in SHOT_RECIPES
                     and sh["id"] not in scripts and move_of.get(sh["id"])]
    if capture_shots:
        # the layout scene the assemble jobs start from: one camera and blocking collection per shot (CPU, once)
        jobs.append({
            "id": "PREP_layout", "shot": "", "kind": "blender", "route": "prep", "grade": "",
            "teaser_order": 0, "dur_s": 0, "fps": FPS, "frames": 0, "frame_start": 0, "frame_end": -1, "aspect": "",
            "out": "{layout_dir}", "timeout_min": 120, "depends_on": ["PREP_kurukshetra_models"],
            "inputs": ["{repo}/studio/tools/layout_blender.py"],
            "steps": [{"name": "build_layout", "gpu": False, "skip_if_exists": "{layout_blend}",
                       "argv": ["{blender}", "-b", "--factory-startup", "--python", "{repo}/studio/tools/layout_blender.py",
                                "--", "--models", "{kurukshetra_models}", "--out", "{layout_dir}",
                                "--only", ",".join(capture_shots), "--samples", "8", "--blend"]}],
            "needs_moves": [], "blocked_reason": "", "priority": -2, "benchmark": False, "only_when_needed": True,
            "notes": "Builds layout.blend (cameras and blocking for the shots that wait on filmed moves) with "
                     "studio/tools/layout_blender.py. CPU, once; runs only when some filmed move has been captured.",
        })

    for asp in aspects:
        later = 0 if asp == aspects[0] else 1000            # with --aspect both, the vertical versions come last
        vs = aspect_suffix(asp)
        for order, sh in enumerate(shots, start=1):
            sid = sh["id"]
            route = sh.get("route", "3d")
            if route == "ai":
                for model in ai_models:
                    j = base(sh, order, f"{sid}_ai_{model.replace('.', '')}{vs}", "ai_i2v", asp)
                    frame, frame_note = pick_input_frame(sid, sh.get("route_note", ""), ai_input)
                    j.update({
                        "model": model, "input_frame": frame, "input_note": frame_note,
                        "prompt": prompts.get(sid, ""),
                        "inputs": [frame],
                        "steps": [{"name": "image_to_video", "gpu": True, "argv": "{ai_command}"}],
                        "expect_output": True,
                        "notes": f"Task 10: image-to-video test from our own frame ({frame_note}). Compare with the 3D "
                                 f"version before anything is used. {sh.get('route_note', '')}".strip(),
                    })
                    if not j["prompt"]:
                        j["blocked_reason"] = f"no prompt for {sid} in motion_prompts.md"
                    if later:
                        j["priority"] = later + GRADE_RANK.get(j["grade"], 9) * 100 + order
                    jobs.append(j)
                continue
            recipe = SHOT_RECIPES.get(sid)
            if recipe:
                # A06 is also the EEVEE benchmark (task 11): its first second renders first, into the same folder, so
                # the full job afterwards keeps those frames (Blender does not overwrite frames that exist) and goes on.
                if sid == "A06" and asp == aspects[0]:
                    jb = base(sh, order, f"A06_bench_{sfx}{vs}", "blender", asp)
                    jb["out"] = "{out_root}/jobs/" + f"A06_{sfx}{vs}"
                    r = recipe(engine, jb["id"], 0, FPS - 1, True)
                    jb.update({k: r[k] for k in ("steps", "inputs", "depends_on")})
                    jb.update({"engine": engine, "frame_end": FPS - 1, "frames": FPS, "benchmark": True,
                               "timeout_min": 90, "script": r["script"],
                               "notes": f"Task 11: {engine} benchmark on A06, first second (24 frames). The report "
                                        "shows seconds per frame."})
                    jobs.append(jb)
                j = base(sh, order, f"{sid}_{sfx}{vs}", "blender", asp)
                r = recipe(engine, j["id"], j["frame_start"], j["frame_end"], False)
                j.update({k: r[k] for k in ("steps", "inputs", "depends_on")})
                j.update({"engine": engine, "script": r["script"],
                          "notes": "Task 7: final render. Hand-keyed proof animation (shot_a06_volley_v3_look.py); it "
                                   "is replaced when the filmed volley (move03) is in the moves library."
                                   + (" Vertical 9:16 version for Shorts and Reels." if asp == "9:16" else "")})
                if later:
                    j["priority"] = later + GRADE_RANK.get(j["grade"], 9) * 100 + order
                jobs.append(j)
                continue
            j = base(sh, order, f"{sid}_{sfx}{vs}", "blender", asp)
            j["engine"] = engine
            mv = move_of.get(sid, [])
            if later:
                j["priority"] = later + GRADE_RANK.get(j["grade"], 9) * 100 + order
            if sid in scripts:
                j["blocked_reason"] = (f"shot script {', '.join(scripts[sid])} exists but the dispatcher has no recipe "
                                       "for it yet (add one to SHOT_RECIPES)")
            elif mv:
                # waits on the filmed move(s); becomes ready by itself once the retarget output is in captures_dir
                asm_id = f"ASM_{sid}"
                scene = "{out_root}/jobs/" + asm_id + f"/{sid}_scene.blend"
                if asp == aspects[0]:
                    a = base(sh, order, asm_id, "assemble", "")
                    a.update({
                        "needs_moves": mv, "depends_on": ["PREP_layout"], "timeout_min": None,
                        "inputs": ["{layout_blend}", "{assemble_script}"],
                        "input_notes": {"{assemble_script}": ASSEMBLE_NOTE},
                        "scene_blend": scene,
                        "steps": [{"name": "assemble", "gpu": False, "skip_if_exists": scene,
                                   "argv": "{assemble_command}"}],
                        "expect_files": [scene],
                        "notes": "Task 6b: layout.blend + the captured " + ", ".join(m["id"] for m in mv)
                                 + f" -> {sid}_scene.blend (CPU). Its render job comes right after it.",
                    })
                    jobs.append(a)
                j.update({
                    "needs_moves": mv, "depends_on": [asm_id], "scene_blend": scene,
                    "steps": blender_render_steps(engine, j["frame_start"], j["frame_end"], scene),
                    "notes": "Task 7: final render of the shot assembled from the filmed "
                             + "; ".join(f"{m['id']} ({m['name']})" for m in mv)
                             + (". Vertical 9:16 version for Shorts and Reels." if asp == "9:16" else "."),
                })
            else:
                j["blocked_reason"] = (NO_MOVE_NOTES.get(sid, "no shot build script yet")
                                       + " (task 6b: assemble the 22 shots)")
            jobs.append(j)

    for j in jobs:
        if "priority" not in j:
            j["priority"] = (-1 if j.get("benchmark") else GRADE_RANK.get(j["grade"], 9) * 100 + j["teaser_order"])
        j.setdefault("benchmark", False)
        j.setdefault("needs_moves", [])
    jobs = topo_order(jobs)
    settings = deep_merge(DEFAULT_SETTINGS, old_settings or {})
    if not settings["ai"].get("negative"):
        settings["ai"]["negative"] = read_negative()
    counts = {}
    for j in jobs:
        st = ("blocked" if j["blocked_reason"] else "waiting_on_capture" if j["needs_moves"] else
              "when_needed" if j.get("only_when_needed") else "ready")
        key = f"{j['kind']}:{st}"
        counts[key] = counts.get(key, 0) + 1
    return {
        "_about": "Generated by render_queue_dispatcher.py build from shots.json. Rebuild instead of editing jobs by "
                  "hand; put your own paths in your settings file (init-settings). Guide: docs/NAVEEN_5090_RUNBOOK.md",
        "episode": EPISODE, "title": data.get("title", ""), "source": "studio/episodes/ep01_arjuna_vs_karna/shots.json",
        "engine": engine, "ai_models": ai_models, "ai_input": ai_input, "aspect": aspect, "fps": FPS,
        "shots": len(shots), "counts": counts,
        "moves": {m["id"]: {"folder": m["folder"], "name": m["name"], "shots": m["shots"]} for m in moves},
        "settings": settings, "jobs": jobs,
    }


def topo_order(jobs: list) -> list:
    """sorted by (priority, teaser order, id), then every job's dependencies moved in front of it: the runner works
    through the queue once per run, so a job must never come before the job it waits on"""
    by_id = {j["id"]: j for j in jobs}
    out, seen = [], set()

    def visit(j, stack=()):
        if j["id"] in seen or j["id"] in stack:
            return
        for d in j.get("depends_on", []):
            if d in by_id:
                visit(by_id[d], stack + (j["id"],))
        seen.add(j["id"])
        out.append(j)
    for j in sorted(jobs, key=lambda j: (j.get("priority", 999), j.get("teaser_order", 0), j["id"])):
        visit(j)
    return out


# ----------------------------------------------------------------------------------------------------------- templates
class MissingSetting(Exception):
    pass


def fill(text: str, ctx: dict) -> str:
    def rep(m):
        key = m.group(1)
        if key not in ctx:
            raise MissingSetting(f"unknown placeholder {{{key}}}")
        v = ctx[key]
        if v is None or v == "":
            raise MissingSetting(f"{{{key}}} is not set")
        return str(v)
    return re.sub(r"\{([a-z_][a-z0-9_]*)\}", rep, text)


def job_context(job: dict, s: dict) -> dict:
    ctx = {
        "repo": str(REPO), "dispatcher": str(pathlib.Path(__file__).resolve()), "blender": s.get("_blender", ""),
        "python": s["python"], "out_root": s["out_root"], "kurukshetra_models": s["kurukshetra_models"],
        "karna_fulldraw_blend": s["karna_fulldraw_blend"], "width": s["width"], "height": s["height"],
        "cycles_device": s["cycles_device"], "job": job["id"], "shot": job.get("shot", ""),
        "fps": job.get("fps", FPS), "frames": job.get("frames", 0), "dur": job.get("dur_s", 0),
        "frame_start": job.get("frame_start", 0), "frame_end": job.get("frame_end", 0),
        "samples": s["cycles_samples"] if job.get("engine") == "CYCLES" else s["eevee_samples"],
        "aspect": job.get("aspect") or "16:9", "captures_dir": s.get("captures_dir", ""),
        "layout_blend": s.get("layout_blend", ""),
        "layout_dir": os.path.dirname(s.get("layout_blend", "")) or "",
        "moves": ",".join(m.get("folder", m["id"]) for m in job.get("needs_moves") or []),
        "move_ids": ",".join(m["id"] for m in job.get("needs_moves") or []),
        "heroes": ",".join(sorted({h for m in job.get("needs_moves") or [] for h in m.get("heroes", [])})),
    }
    if job.get("aspect") == "9:16":                       # Shorts / Reels: the vertical size from settings
        v = s.get("vertical") or {}
        ctx["width"], ctx["height"] = int(v.get("width", s["height"])), int(v.get("height", s["width"]))
    for k, v in (s.get("extra_placeholders") or {}).items():
        ctx.setdefault(k, v)
    ctx["assemble_script"] = fill((s.get("assemble") or {}).get("script", ""), ctx) \
        if (s.get("assemble") or {}).get("script") else ""
    if job.get("needs_moves"):
        ok, _, files = capture_status(job, s)
        ctx["capture_files"] = os.pathsep.join(files) if ok else ""
    ctx["out"] = os.path.normpath(fill(job["out"], ctx))
    if job.get("scene_blend"):
        ctx["scene_blend"] = os.path.normpath(fill(job["scene_blend"], ctx))
    if job["kind"] == "ai_i2v":
        ai = s["ai"]
        m = ai["models"].get(job.get("model", ""), {})
        fps = int(ai.get("fps", FPS))
        n = int(round(float(job.get("dur_s", 0)) * fps))
        frame = ai.get("input_frames", {}).get(job["shot"]) or job.get("input_frame", "")
        mw, mh = int(m.get("width", s["width"])), int(m.get("height", s["height"]))
        if job.get("aspect") == "9:16" and mw > mh:
            mw, mh = mh, mw
        ctx.update({
            "model": job.get("model", ""), "steps": m.get("steps", 30), "seed": m.get("seed", 1),
            "width": mw, "height": mh, "fps": fps,
            "frames": n, "num_frames": frames_rule(n, m.get("frames_rule", "")),
            "prompt": job.get("prompt", ""), "negative": ai.get("negative", ""),
            "prompt_file": os.path.join(ctx["out"], "prompt.txt"),
        })
        ctx["input_frame"] = os.path.normpath(fill(frame, ctx)) if frame else ""
    return ctx


def resolve_job(job: dict, s: dict) -> dict:
    """the job's real commands and input paths; raises MissingSetting with a plain reason"""
    ctx = job_context(job, s)
    steps = []
    for st in job.get("steps", []):
        argv = st["argv"]
        cwd = ""
        timeout = job.get("timeout_min")
        if argv == "{ai_command}":
            m = s["ai"]["models"].get(job.get("model", ""))
            if not m:
                raise MissingSetting(f"no settings for ai model {job.get('model')} (settings.ai.models)")
            argv = m.get("command") or []
            cwd = m.get("cwd", "")
            timeout = timeout or m.get("timeout_min")
            if isinstance(argv, str):
                argv = [argv]
            if not argv or any(SET_ME in a for a in argv):
                raise MissingSetting(f"the {job.get('model')} command is not set yet "
                                     f"(settings.ai.models[\"{job.get('model')}\"].command, runbook part 6)")
        if argv == "{assemble_command}":
            asm = s.get("assemble") or {}
            argv = asm.get("command") or []
            timeout = timeout or asm.get("timeout_min")
            if isinstance(argv, str):
                argv = [argv]
            if not argv or any(SET_ME in a for a in argv):
                raise MissingSetting("the assemble command is not set (settings.assemble.command)")
        if any("{blender}" in a for a in argv) and not ctx["blender"]:
            raise MissingSetting("Blender not found: set BLENDER_EXE or \"blender\" in your settings file")
        steps.append({
            "name": st["name"], "gpu": st.get("gpu", True), "optional": st.get("optional", False),
            "argv": [fill(a, ctx) for a in argv],
            "cwd": fill(cwd, ctx) if cwd else "",
            "skip_if_exists": [os.path.normpath(fill(p, ctx)) for p in
                               ([st["skip_if_exists"]] if isinstance(st.get("skip_if_exists"), str)
                                else st.get("skip_if_exists") or [])],
        })
    inputs = [os.path.normpath(fill(p, ctx)) for p in job.get("inputs", [])]
    timeout = job.get("timeout_min") or (s["ai"]["models"].get(job.get("model", ""), {}).get("timeout_min")
                                         if job["kind"] == "ai_i2v" else (s.get("assemble") or {}).get("timeout_min")
                                         if job["kind"] == "assemble" else None) or s["default_timeout_min"]
    return {"steps": steps, "inputs": inputs, "out": ctx["out"], "ctx": ctx, "timeout_min": float(timeout)}


# ------------------------------------------------------------------------------------------------------------ GPU/disk
def gpu_query(s: dict) -> dict | None:
    cmd = s["gpu"].get("nvidia_smi") or "nvidia-smi"
    argv = list(cmd) if isinstance(cmd, list) else [cmd]
    argv += ["--query-gpu=name,memory.free,memory.total,temperature.gpu", "--format=csv,noheader,nounits"]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    parts = [p.strip() for p in r.stdout.strip().splitlines()[0].split(",")]
    try:
        return {"name": parts[0], "free_mb": int(float(parts[1])), "total_mb": int(float(parts[2])),
                "temp_c": int(float(parts[3]))}
    except (IndexError, ValueError):
        return None


def free_disk_gb(path: str) -> float:
    p = pathlib.Path(path)
    while not p.exists() and p != p.parent:
        p = p.parent
    return shutil.disk_usage(p).free / 1e9


# ------------------------------------------------------------------------------------------------------------- runner
class Stop(Exception):
    pass


class Runner:
    def __init__(self, queue_path: pathlib.Path, s: dict, args):
        self.queue_path = queue_path
        self.queue = read_json(queue_path)
        if self.queue is None:
            raise SystemExit(f"queue not found: {queue_path} (run: build)")
        self.s = s
        self.args = args
        self.out_root = pathlib.Path(s["out_root"])
        self.state_path = self.out_root / "state.json"
        self.lock_path = self.out_root / "dispatcher.lock"
        self.stop_file = self.out_root / "STOP"
        self.run_dir = None
        self.logf = None
        self.state = read_json(self.state_path, {}) or {}
        self.state.setdefault("jobs", {})
        self.state.setdefault("runs", [])
        self.until = parse_until(args.until) if getattr(args, "until", None) else None
        self.gpu_warned = False
        self.blender_checked = None
        self.current_job = ""
        self.wait_kind = "blocked"

    # -- logging and state
    def log(self, msg: str) -> None:
        line = f"[{now().strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        if self.logf:
            self.logf.write(line + "\n")
            self.logf.flush()

    def js(self, jid: str) -> dict:
        return self.state["jobs"].setdefault(jid, {"status": "pending", "attempts": 0, "history": []})

    def save(self) -> None:
        if not self.args.dry_run:
            self.state["updated"] = iso(time.time())
            write_json_atomic(self.state_path, self.state)

    # -- lock
    def acquire_lock(self) -> None:
        info = read_json(self.lock_path, None)
        if info and pid_alive(int(info.get("pid", 0))) and info.get("host") == socket.gethostname() \
                and int(info.get("pid", 0)) != os.getpid():
            raise SystemExit(f"another dispatcher is already running (pid {info['pid']}, started {info.get('started')}). "
                             f"Stop it first, or delete {self.lock_path} if you are sure it is not running.")
        if info:
            self.log(f"an old lock file was left by pid {info.get('pid')} (not running any more); taking over")
        write_json_atomic(self.lock_path, {"pid": os.getpid(), "host": socket.gethostname(), "started": iso(time.time())})

    def release_lock(self) -> None:
        info = read_json(self.lock_path, None)
        if info and int(info.get("pid", 0)) == os.getpid():
            try:
                self.lock_path.unlink()
            except OSError:
                pass

    # -- checks
    def stop_reason(self) -> str:
        if self.stop_file.exists():
            return f"STOP file found ({self.stop_file}); delete it to run again"
        if self.until and now() >= self.until:
            return f"--until {self.until.strftime('%H:%M')} reached: no new job starts after it"
        if not self.args.dry_run:
            free = free_disk_gb(str(self.out_root))
            if free < float(self.s["min_free_disk_gb"]):
                return f"only {free:.1f} GB free on the output drive (min_free_disk_gb is {self.s['min_free_disk_gb']})"
        return ""

    def wait_gpu_ready(self) -> dict | None:
        g = self.s["gpu"]
        info = gpu_query(self.s)
        if info is None:
            if g.get("required"):
                raise Stop("nvidia-smi did not answer and settings.gpu.required is true")
            if not self.gpu_warned:
                self.log("nvidia-smi did not answer: GPU temperature and memory checks are OFF for this run")
                self.gpu_warned = True
            return None
        if info["temp_c"] >= g["pause_above_c"]:
            self.log(f"GPU at {info['temp_c']} C (pause_above_c {g['pause_above_c']}): waiting until it is "
                     f"{g['resume_below_c']} C or cooler before the next job")
            while info and info["temp_c"] > g["resume_below_c"]:
                self.sleep(g["poll_s"])
                info = gpu_query(self.s)
            self.log(f"GPU cooled to {info['temp_c'] if info else '?'} C, going on")
        t0 = time.time()
        while info and info["free_mb"] < g["min_free_vram_mb"]:
            if time.time() - t0 > g["vram_wait_min"] * 60:
                self.log(f"only {info['free_mb']} MB GPU memory free after {g['vram_wait_min']} min of waiting; "
                         "starting anyway (close other GPU programs for a clean benchmark)")
                break
            if time.time() - t0 < 1:
                self.log(f"only {info['free_mb']} MB GPU memory free (min_free_vram_mb {g['min_free_vram_mb']}): "
                         "another program is using the GPU; waiting")
            self.sleep(g["poll_s"])
            info = gpu_query(self.s)
        return info

    def sleep(self, secs: float) -> None:
        end = time.time() + float(secs)
        while time.time() < end:
            if self.stop_file.exists():
                raise Stop("STOP file found")
            if self.until and now() >= self.until:
                raise Stop(f"--until {self.until.strftime('%H:%M')} reached while waiting")
            time.sleep(min(0.5, max(0.0, end - time.time())))

    def check_blender(self) -> str:
        """'' if the Blender is fine, else the reason; checked once per run (decision E: 5.3 only)"""
        if self.blender_checked is None:
            exe = self.s.get("_blender", "")
            if not exe:
                self.blender_checked = "Blender not found: set BLENDER_EXE or \"blender\" in your settings file"
            elif not (os.path.isfile(exe) or shutil.which(exe)):
                self.blender_checked = f"Blender not found at {exe}: fix \"blender\" in your settings file"
            elif getattr(self.args, "skip_blender_check", False):
                self.blender_checked = ""
            else:
                v = blender_version(exe)
                want = str(self.s.get("blender_version_prefix", "5.3"))
                self.log(f"Blender {v} at {exe}")
                self.state["blender_version"] = v
                ok = v.startswith(want) or getattr(self.args, "allow_other_blender", False)
                self.blender_checked = "" if ok else (f"Blender is {v}, season 1 is locked to {want} (decision E). "
                                                      f"Install {want} or point BLENDER_EXE at it")
        return self.blender_checked

    # -- one job
    def preflight(self, job: dict):
        """(resolved, reason). reason '' means ready to run. self.wait_kind says which status a reason means:
        waiting_on_capture (a filmed move is not captured yet; it starts by itself once it is) or blocked."""
        self.wait_kind = "blocked"
        if job.get("blocked_reason"):
            return None, job["blocked_reason"]
        if job.get("needs_moves"):
            ok, why, _ = capture_status(job, self.s)
            if not ok:
                self.wait_kind = "waiting_on_capture"
                return None, why
        if job.get("only_when_needed") and not self.needed(job):
            self.wait_kind = "waiting_on_capture"
            return None, "only needed once a filmed move is captured; no job that uses it can start yet"
        for dep in job.get("depends_on", []):
            st = self.js(dep)["status"]
            if st != "done":
                if st == "waiting_on_capture":
                    self.wait_kind = st
                if st in ("failed", "blocked"):
                    return None, f"waits on {dep}, which is {st}"
                return None, f"waits on {dep} ({st})"
        try:
            r = resolve_job(job, self.s)
        except MissingSetting as e:
            return None, str(e)
        missing = [p for p in r["inputs"] if not os.path.exists(p)]
        if missing:
            more = f" and {len(missing) - 1} more" if len(missing) > 1 else ""
            notes = {}
            for k, v in (job.get("input_notes") or {}).items():
                try:
                    notes[os.path.normpath(fill(k, r["ctx"]))] = v
                except MissingSetting:
                    pass
            missing.sort(key=lambda m: m not in notes)        # a missing input with a known cause first
            note = f" ({notes[missing[0]]})" if missing[0] in notes else ""
            self.wait_kind = "blocked_note" if note else "blocked"
            return r, f"input not found: {missing[0]}{more}{note}"
        uses_blender = any(st["argv"][:1] == [r["ctx"]["blender"]] for st in r["steps"])
        if (job["kind"] == "blender" or uses_blender) and not self.args.dry_run:
            why = self.check_blender()
            if why:
                return r, why
        return r, ""

    def needed(self, job: dict) -> bool:
        """an only_when_needed job (PREP_layout) runs once some job that depends on it has its filmed moves"""
        for j in self.queue["jobs"]:
            if job["id"] in j.get("depends_on", []) and self.js(j["id"])["status"] != "done":
                if not j.get("needs_moves") or capture_status(j, self.s)[0]:
                    return True
        return False

    def kill_tree(self, p: subprocess.Popen) -> None:
        if p.poll() is not None:
            return
        if IS_WIN:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError):
                pass
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            pass

    def run_step(self, step: dict, logfile, deadline: float, gpu_stats: dict) -> tuple[int, str]:
        """returns (exit code, reason). Raises KeyboardInterrupt / Stop after killing the child."""
        kw = {"stdout": logfile, "stderr": subprocess.STDOUT, "stdin": subprocess.DEVNULL}
        if step.get("cwd"):
            kw["cwd"] = step["cwd"]
        if IS_WIN:
            kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP   # Ctrl-C reaches only the dispatcher
        else:
            kw["start_new_session"] = True
        env = dict(os.environ)
        env.setdefault("PYTHONUNBUFFERED", "1")
        try:
            p = subprocess.Popen(step["argv"], env=env, **kw)
        except OSError as e:
            return 127, f"could not start {step['argv'][0]}: {e}"
        self.current = p
        if self.current_job:
            self.js(self.current_job)["child_pid"] = p.pid
            self.save()
        g = self.s["gpu"]
        next_poll = time.time() + float(g["poll_s"])
        hot = 0
        try:
            while p.poll() is None:
                time.sleep(0.2)
                t = time.time()
                if t > deadline:
                    self.kill_tree(p)
                    return -1, "timeout"
                if step.get("gpu") and t >= next_poll:
                    next_poll = t + float(g["poll_s"])
                    info = gpu_query(self.s)
                    if info:
                        gpu_stats["max_temp_c"] = max(gpu_stats.get("max_temp_c", 0), info["temp_c"])
                        used = info["total_mb"] - info["free_mb"]
                        gpu_stats["max_used_mb"] = max(gpu_stats.get("max_used_mb", 0), used)
                        gpu_stats["gpu"] = info["name"]
                        hot = hot + 1 if info["temp_c"] >= g["kill_above_c"] else 0
                        if hot >= 2:
                            self.kill_tree(p)
                            return -2, f"GPU reached {info['temp_c']} C (kill_above_c {g['kill_above_c']}): stopped"
            return p.returncode, "" if p.returncode == 0 else f"exit code {p.returncode}"
        except BaseException:
            self.kill_tree(p)
            raise
        finally:
            self.current = None

    def run_job(self, job: dict, r: dict) -> bool:
        st = self.js(job["id"])
        self.current_job = job["id"]
        st["attempts"] = st.get("attempts", 0) + 1
        attempt = st["attempts"]
        st.update({"status": "running", "started": iso(time.time()), "pid": os.getpid(), "reason": "",
                   "out": r["out"]})
        log_path = self.run_dir / f"{job['id']}_attempt{attempt}.log"
        st["log"] = str(log_path)
        self.save()
        os.makedirs(r["out"], exist_ok=True)
        if job["kind"] == "ai_i2v":
            pf = pathlib.Path(r["ctx"]["prompt_file"])
            pf.write_text(r["ctx"]["prompt"] + "\n", encoding="utf-8")
            before = set(os.listdir(r["out"]))
        t_job = time.time()
        deadline = t_job + r["timeout_min"] * 60
        gpu_stats = {}
        steps_state = {}
        ok, reason = True, ""
        self.log(f"START {job['id']} (attempt {attempt}/{self.s['max_attempts']}, timeout {r['timeout_min']:g} min) "
                 f"log: {log_path}")
        with open(log_path, "a", encoding="utf-8", errors="replace") as lf:
            for step in r["steps"]:
                if step["skip_if_exists"] and all(os.path.exists(p) for p in step["skip_if_exists"]):
                    lf.write(f"== {step['name']}: skipped, {', '.join(step['skip_if_exists'])[:300]} exist(s)\n")
                    steps_state[step["name"]] = {"skipped": True}
                    continue
                lf.write(f"== {step['name']} {iso(time.time())}\n$ {subprocess.list2cmdline(step['argv'])}\n")
                lf.flush()
                t0 = time.time()
                rc, why = self.run_step(step, lf, deadline, gpu_stats)
                dur = time.time() - t0
                lf.write(f"\n== {step['name']} ended: rc {rc} after {hms(dur)} {why}\n")
                lf.flush()
                steps_state[step["name"]] = {"rc": rc, "duration_s": round(dur, 1)}
                if step["name"].startswith("render_"):
                    steps_state[step["name"]].update(render_stats(log_path, step["name"]))
                if rc != 0:
                    if step["optional"] and rc > 0:
                        self.log(f"  optional step {step['name']} failed ({why}); the job still counts as done")
                        continue
                    ok, reason = False, f"{step['name']}: {why}"
                    break
            if ok and job.get("expect_files"):
                gone = [p for p in job["expect_files"] if not os.path.exists(os.path.normpath(fill(p, r["ctx"])))]
                if gone:
                    ok, reason = False, f"the command ended without writing {os.path.normpath(fill(gone[0], r['ctx']))}"
            if ok and job.get("expect_output"):
                new = set(os.listdir(r["out"])) - before - {"prompt.txt"}
                if not new:
                    ok, reason = False, f"the command ended without writing anything into {r['out']}"
        dur = time.time() - t_job
        st.update({"finished": iso(time.time()), "duration_s": round(dur, 1), "steps": steps_state, "gpu": gpu_stats})
        st["history"].append({"attempt": attempt, "started": st["started"], "duration_s": round(dur, 1),
                              "result": "done" if ok else reason, "log": str(log_path)})
        if ok:
            st.update({"status": "done", "reason": ""})
            self.log(f"DONE  {job['id']} in {hms(dur)}")
        else:
            st["reason"] = reason
            st["status"] = "failed" if attempt >= int(self.s["max_attempts"]) else "pending"
            self.log(f"FAIL  {job['id']} after {hms(dur)}: {reason}"
                     + ("" if st["status"] == "failed" else " (will retry)"))
        st.pop("pid", None)
        st.pop("child_pid", None)
        self.current_job = ""
        self.save()
        return ok

    # -- the loop
    def ordered_jobs(self) -> list:
        jobs = topo_order(self.queue["jobs"])
        only = [x.strip() for x in (self.args.only or "").split(",") if x.strip()]
        if only:
            keep = {j["id"] for j in jobs if j["id"] in only or j.get("shot") in only}
            for j in reversed(jobs):             # keep what the picked jobs depend on (dependencies come first)
                if j["id"] in keep:
                    keep.update(j.get("depends_on", []))
            jobs = [j for j in jobs if j["id"] in keep]
        return jobs

    def run(self) -> int:
        ids = {j["id"] for j in self.queue["jobs"]}
        if self.args.dry_run:
            return self.dry_run()
        self.out_root.mkdir(parents=True, exist_ok=True)
        self.run_dir = self.out_root / "runs" / now().strftime("%Y%m%d_%H%M%S")
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.logf = open(self.run_dir / "dispatcher.log", "a", encoding="utf-8")
        self.acquire_lock()
        keep_awake(not self.args.allow_sleep)
        run_rec = {"started": iso(time.time()), "dir": str(self.run_dir), "until": self.args.until or "",
                   "host": socket.gethostname(), "os": platform.platform()}
        self.state["runs"].append(run_rec)
        self.state["queue"] = str(self.queue_path)
        g = gpu_query(self.s)
        self.log(f"queue {self.queue_path} ({len(ids)} jobs), output {self.out_root}")
        self.log(f"GPU: {g['name'] + ', ' + str(g['temp_c']) + ' C, ' + str(g['free_mb']) + ' MB free' if g else 'not seen (nvidia-smi)'}")
        if self.s.get("_settings_file"):
            self.log(f"settings file: {self.s['_settings_file']}")
        # jobs left 'running' by a crash or power cut go back to pending (that attempt counts)
        for jid, st in self.state["jobs"].items():
            child = int(st.get("child_pid") or 0)
            if st.get("status") == "running" and child and pid_alive(child):
                self.release_lock()
                keep_awake(False)
                raise SystemExit(f"{jid}: its program from an earlier run (pid {child}) still seems to be running. "
                                 "Let it finish or close it (Task Manager), then start the queue again.")
        for jid, st in self.state["jobs"].items():
            if st.get("status") == "running" and not pid_alive(int(st.get("pid", 0)) if st.get("pid") else 0):
                st["status"] = "pending" if st.get("attempts", 0) < int(self.s["max_attempts"]) else "failed"
                st["reason"] = "interrupted (the dispatcher stopped while this job ran)"
                self.log(f"{jid} was left running by an earlier run: now {st['status']}")
        if self.args.retry_failed:
            for st in self.state["jobs"].values():
                if st.get("status") == "failed":
                    st.update({"status": "pending", "attempts": 0, "reason": ""})
        started = 0
        stopped = ""
        code = 0
        try:
            for job in self.ordered_jobs():
                st = self.js(job["id"])
                if st["status"] == "done":
                    continue
                if st["status"] == "failed":
                    continue
                stopped = self.stop_reason()
                if stopped:
                    break
                r, why = self.preflight(job)
                if why:
                    kind = "blocked" if self.wait_kind == "blocked_note" else self.wait_kind
                    if st["status"] != kind or st.get("reason") != why:
                        self.log(f"{'WAITING' if kind == 'waiting_on_capture' else 'BLOCKED'} {job['id']}: {why}")
                    st.update({"status": kind, "reason": why})
                    self.save()
                    continue
                if self.args.max_jobs and started >= self.args.max_jobs:
                    stopped = f"--max-jobs {self.args.max_jobs} reached"
                    break
                st["status"] = "pending"
                while True:
                    if any(s_["gpu"] for s_ in r["steps"]):
                        self.wait_gpu_ready()
                    started += 1
                    if self.run_job(job, r):
                        break
                    if st["status"] == "failed":
                        break
                    stopped = self.stop_reason()
                    if stopped:
                        break
                    self.log(f"retrying {job['id']} in {self.s['retry_wait_s']} s")
                    self.sleep(self.s["retry_wait_s"])
                    stopped = self.stop_reason()
                    if stopped:
                        break
                if stopped:
                    break
        except KeyboardInterrupt:
            code = 130
            stopped = "Ctrl-C"
            for jid, st in self.state["jobs"].items():
                if st.get("status") == "running":
                    st["status"] = "pending"
                    st["attempts"] = max(0, st.get("attempts", 1) - 1)   # your stop does not use up an attempt
                    st["reason"] = "stopped with Ctrl-C; runs again next time"
                    st.pop("pid", None)
                    st.pop("child_pid", None)
                    self.log(f"Ctrl-C: {jid} stopped, back to pending")
        except Stop as e:
            stopped = str(e)
            for st in self.state["jobs"].values():
                if st.get("status") == "running":
                    st["status"] = "pending"
                    st["attempts"] = max(0, st.get("attempts", 1) - 1)
                    st["reason"] = f"stopped: {e}"
                    st.pop("pid", None)
                    st.pop("child_pid", None)
        finally:
            run_rec.update({"ended": iso(time.time()), "jobs_started": started, "stopped": stopped})
            self.save()
            keep_awake(False)
            self.release_lock()
            self.log(f"run ended: {stopped or 'queue worked through'}. {summary_line(self.queue, self.state)}")
            self.log("next: python render_queue_dispatcher.py report   (then send report.md and the runs folder)")
            if self.logf:
                self.logf.close()
        return code

    def dry_run(self) -> int:
        print(f"DRY RUN: nothing is started and no file is written. Queue {self.queue_path}")
        print(f"output folder: {self.out_root}")
        print(f"blender: {self.s.get('_blender') or 'NOT FOUND'}   python: {self.s['python']}")
        if self.until:
            print(f"--until: no new job would start after {self.until.strftime('%Y-%m-%d %H:%M')}")
        g = gpu_query(self.s)
        print(f"GPU: {g if g else 'nvidia-smi did not answer (checks would be off)'}")
        build_blocked, waiting = [], []
        sim_done = {jid for jid, st in self.state["jobs"].items() if st.get("status") == "done"}
        n = 0
        for job in self.ordered_jobs():
            st = self.js(job["id"])
            if st["status"] == "done":
                print(f"\n-- {job['id']}: done already, skipped")
                continue
            saved = {d: self.js(d)["status"] for d in job.get("depends_on", [])}
            for d in job.get("depends_on", []):          # pretend earlier ready jobs finished, to show the full plan
                if d in sim_done:
                    self.js(d)["status"] = "done"
            if job.get("blocked_reason"):
                build_blocked.append(job["id"])
                continue
            r, why = self.preflight(job)
            for d, v in saved.items():
                self.js(d)["status"] = v
            if why and self.wait_kind == "waiting_on_capture":
                waiting.append(job["id"])
                continue
            if why and not (r and why.startswith("input not found") and job.get("depends_on")
                            and self.wait_kind != "blocked_note"):
                print(f"\n-- {job['id']}: BLOCKED: {why}")
                continue
            n += 1
            sim_done.add(job["id"])
            print(f"\n-- {n}. {job['id']}  [{job.get('grade') or '-'} {job['route']}] timeout {r['timeout_min']:g} min"
                  + (f"   (note: {why}; made by an earlier job)" if why else ""))
            for stp in r["steps"]:
                sk = stp["skip_if_exists"]
                skip = (f" (skipped if {sk[0]}" + (f" and {len(sk) - 1} more exist)" if len(sk) > 1 else " exists)")
                        if sk else "")
                print(f"   {stp['name']}{skip}:\n     {subprocess.list2cmdline(stp['argv'])}")
        if build_blocked:
            print(f"\n-- blocked when the queue was built ({len(build_blocked)}; reasons: status): "
                  + ", ".join(build_blocked))
        if waiting:
            print(f"\n-- waiting on filmed moves ({len(waiting)}; they start by themselves once the retarget output is "
                  f"in {self.s['captures_dir']}): " + ", ".join(waiting))
        print(f"\n{n} job(s) would run.")
        return 0


def render_stats(log_path: pathlib.Path, step_name: str) -> dict:
    """Frames saved and seconds per frame, read from this step's part of the log. Blender 5 prints lines like
    "01:38.359  render | Saved: '...0000.png'" (time since start); older builds print "Saved: ..." and " Time: 00:01.50".
    s_per_frame is the steady rate between saved frames (scene loading and shader compiling left out) when it can be
    read, else the Time lines' average."""
    try:
        text = pathlib.Path(log_path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    heads = list(re.finditer(rf"^== {re.escape(step_name)} (?!ended)", text, re.M))
    part = text[heads[-1].end():] if heads else text

    def secs(h, m, sec):
        return int(h or 0) * 3600 + int(m) * 60 + float(sec)
    saved = re.findall(r"^(?:(?:(\d+):)?(\d+):(\d+\.\d+)\s.*?\|\s*)?Saved: ", part, re.M)
    out = {"frames_saved": len(saved)}
    stamps = [secs(*t) for t in saved if t[1]]
    if len(stamps) >= 2 and stamps[-1] > stamps[0]:
        out["s_per_frame"] = round((stamps[-1] - stamps[0]) / (len(stamps) - 1), 2)
        out["first_frame_s"] = round(stamps[0], 1)
        return out
    times = [secs(*m.groups()) for m in re.finditer(r"^\s*Time: (?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", part, re.M)]
    if times:
        out["s_per_frame"] = round(sum(times) / len(times), 2)
    return out


def parse_until(s: str) -> dt.datetime:
    """'07:00' or '07:00:30' -> the next time the clock shows it (tomorrow if it has passed today)"""
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", s.strip())
    if not m:
        raise SystemExit(f"--until wants HH:MM, for example 07:00 (got {s!r})")
    t = now()
    u = t.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=int(m.group(3) or 0), microsecond=0)
    if u <= t:
        u += dt.timedelta(days=1)
    return u


# --------------------------------------------------------------------------------------------------- status / report
def default_status(j: dict) -> str:
    return ("blocked" if j.get("blocked_reason") else
            "waiting_on_capture" if j.get("needs_moves") or j.get("only_when_needed") else "pending")


def summary_line(queue: dict, state: dict) -> str:
    c = {k: 0 for k in STATUSES}
    for j in queue["jobs"]:
        st = state.get("jobs", {}).get(j["id"], {}).get("status") or default_status(j)
        c[st] = c.get(st, 0) + 1
    return ", ".join(f"{v} {k}" for k, v in c.items() if v)


def rows(queue: dict, state: dict, s: dict | None = None) -> list:
    """one row per job. With settings, a job waiting on a filmed move is checked against the captures folder now."""
    out = []
    for j in topo_order(queue["jobs"]):
        st = state.get("jobs", {}).get(j["id"], {})
        status = st.get("status") or default_status(j)
        reason = st.get("reason") or (j.get("blocked_reason") if status == "blocked" else "")
        if status == "waiting_on_capture" and j.get("needs_moves") and s:
            ok, why, _ = capture_status(j, s)
            if ok:
                status, reason = "pending", "captured: starts on the next run"
            else:
                reason = why
        elif status == "waiting_on_capture" and not reason:
            reason = ("waiting on the filmed " + ", ".join(m["id"] for m in j.get("needs_moves", []))
                      if j.get("needs_moves") else "runs once a filmed move is captured")
        what = j.get("engine") or j.get("model") or ""
        out.append({"id": j["id"], "shot": j.get("shot", ""), "grade": j.get("grade", ""), "route": j["route"],
                     "what": what, "frames": j.get("frames", 0), "status": status, "attempts": st.get("attempts", 0),
                     "time": hms(st.get("duration_s")) if st.get("duration_s") is not None else "",
                     "reason": reason, "st": st, "job": j})
    return out


def cmd_status(queue: dict, state: dict, out_root: str, s: dict | None = None) -> str:
    rs = rows(queue, state, s)
    lines = [f"Queue: {queue.get('title', '')} ({len(rs)} jobs)   output: {out_root}",
             f"{'job':26} {'gr':2} {'route':5} {'engine':7} {'frm':>4} {'status':18} {'try':>3} {'time':>8}  reason"]
    for r in rs:
        lines.append(f"{r['id']:26} {r['grade'] or '-':2} {r['route']:5} {r['what']:7} {r['frames']:>4} "
                     f"{r['status']:18} {r['attempts']:>3} {r['time']:>8}  {r['reason'][:90]}")
    lines.append(summary_line(queue, state))
    run = (state.get("runs") or [{}])[-1]
    if run:
        lines.append(f"last run: {run.get('started', '')} to {run.get('ended', 'still running?')}, "
                     f"stopped by: {run.get('stopped') or 'end of queue'}")
    return "\n".join(lines)


def cmd_report(queue: dict, state: dict, s: dict, verify: dict | None = None) -> str:
    rs = rows(queue, state, s)
    L = [f"# Render queue report: {queue.get('title', '')}", "",
         f"Written {iso(time.time())} on {socket.gethostname()} by render_queue_dispatcher.py. "
         f"Output folder: `{s['out_root']}`.", "",
         f"**Summary:** {summary_line(queue, state)}.", ""]
    if state.get("blender_version"):
        L.append(f"Blender: {state['blender_version']}.")
    gpus = {r["st"].get("gpu", {}).get("gpu") for r in rs if r["st"].get("gpu", {}).get("gpu")}
    if gpus:
        L.append(f"GPU: {', '.join(sorted(gpus))}.")
    L.append(f"Settings: {s['width']}x{s['height']}, EEVEE {s['eevee_samples']} samples, Cycles {s['cycles_samples']} "
             f"samples on {s['cycles_device']}, up to {s['max_attempts']} tries a job.")
    L.append("")
    bench = [r for r in rs if r["job"].get("benchmark")]
    if bench:
        L += [f"## Benchmark (task 11: {', '.join(sorted({r['what'] for r in bench if r['what']})) or 'EEVEE'} on A06)", ""]
        for r in bench:
            stp = {k: v for k, v in r["st"].get("steps", {}).items() if k.startswith("render_")}
            for name, v in stp.items():
                frames = v.get("frames_saved") or r["frames"]
                per = v.get("s_per_frame") or (round(v["duration_s"] / frames, 2) if v.get("duration_s") and frames else None)
                vert = s.get("vertical") or {}
                size = (f"{vert.get('width', s['height'])}x{vert.get('height', s['width'])}"
                        if r["job"].get("aspect") == "9:16" else f"{s['width']}x{s['height']}")
                L.append(f"- {r['id']}: {name} took {hms(v.get('duration_s'))} for {frames} frames at {size}"
                         + (f", about **{per} s a frame**" if per else "")
                         + (f" (the first frame, with loading the scene, after {v['first_frame_s']} s)"
                            if v.get("first_frame_s") else "")
                         + (f"; a 90 s teaser (2160 frames) would take about {hms(per * 2160)}" if per else "") + ".")
            if not stp:
                L.append(f"- {r['id']}: {r['status']}" + (f" ({r['reason']})" if r["reason"] else "") + ".")
        L.append("")
    ai = [r for r in rs if r["job"]["kind"] == "ai_i2v"]
    if ai:
        L += ["## Image-to-video tests (task 10)", ""]
        for r in ai:
            j = r["job"]
            L.append(f"- {r['id']} ({j.get('model')}): {r['status']}. Input `{j.get('input_frame', '').replace('{repo}/', '')}`"
                     f": {j.get('input_note', '')}." + (f" Output `{r['st'].get('out')}`." if r["status"] == "done" else ""))
        L += ["", "Compare each take with the 3D version of the shot before anything is used (decision A).", ""]
    L += ["## Jobs", "", "| job | grade | route | engine/model | frames | status | tries | time | GPU max C | note |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rs:
        g = r["st"].get("gpu", {})
        note = r["reason"].replace("|", "/")
        L.append(f"| {r['id']} | {r['grade'] or '-'} | {r['route']} | {r['what']} | {r['frames']} | {r['status']} | "
                 f"{r['attempts']} | {r['time']} | {g.get('max_temp_c', '')} | {note} |")
    L.append("")
    done = [r for r in rs if r["status"] == "done"]
    if done:
        L += ["## Where the results are", ""]
        for r in done:
            L.append(f"- {r['id']}: `{r['st'].get('out', '')}`")
        L.append("")
    failed = [r for r in rs if r["status"] in ("failed",) or (r["status"] == "pending" and r["attempts"])]
    if failed:
        L += ["## Failures (send these logs)", ""]
        for r in failed:
            L.append(f"- {r['id']}: {r['reason']} (log `{r['st'].get('log', '')}`)")
        L.append("")
    if verify is not None:
        L += ["## Render checks (verify_renders.py)", "",
              f"{verify.get('summary', '')}. Full list: `{verify.get('md', 'verify.md')}`.", ""]
        for v in verify.get("jobs", []):
            if v["verdict"] in ("FAIL", "WARN", "OK"):
                L.append(f"- **{v['verdict']}** {v['id']}: " + "; ".join(v["problems"][:4] or v["facts"][:2]))
        if verify.get("notes"):
            L += [""] + [f"Note: {n}" for n in verify["notes"]]
        L.append("")
    waiting = {}
    for r in rs:
        if r["status"] == "waiting_on_capture":
            key = ", ".join(m["id"] for m in r["job"].get("needs_moves", [])) or "a filmed move"
            waiting.setdefault(key, []).append(r["id"])
    if waiting:
        L += ["## Waiting on filmed moves", "",
              f"These start by themselves on a later run once the retarget output is in `{s.get('captures_dir', '')}` "
              "(captured\\<move folder>.json, and a reports\\<move folder>.json that says pass or warn).", ""]
        for key, ids in waiting.items():
            L.append(f"- {key}: {', '.join(ids)}")
        L.append("")
    blocked = {}
    for r in rs:
        if r["status"] == "blocked":
            blocked.setdefault(r["reason"], []).append(r["id"])
    if blocked:
        L += ["## Blocked, and why", ""]
        for why, ids in blocked.items():
            L.append(f"- {', '.join(ids)}: {why}")
        L.append("")
    if state.get("runs"):
        L += ["## Runs", ""]
        for run in state["runs"][-10:]:
            L.append(f"- {run.get('started')} to {run.get('ended', '?')}: {run.get('jobs_started', 0)} job(s) started; "
                     f"stopped by: {run.get('stopped') or 'end of queue'}. Logs: `{run.get('dir')}`")
        L.append("")
    L += ["Nothing was uploaded and no render was deleted. Send this file and the newest `runs` folder to sai.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------------------------------------- ComfyUI (local only)
COMFY_TOKENS = {"__INPUT_IMAGE__": "image", "__PROMPT__": "prompt", "__NEGATIVE__": "negative",
                "__OUTPUT_PREFIX__": "prefix", "__SEED__": "seed", "__STEPS__": "steps", "__FRAMES__": "frames",
                "__WIDTH__": "width", "__HEIGHT__": "height", "__FPS__": "fps"}
COMFY_NUMBERS = {"seed", "steps", "frames", "width", "height", "fps"}


def comfy_fill(node, values: dict):
    """replace the __TOKEN__ placeholders in an API-format workflow (whole values become numbers where they should)"""
    if isinstance(node, dict):
        return {k: comfy_fill(v, values) for k, v in node.items()}
    if isinstance(node, list):
        return [comfy_fill(v, values) for v in node]
    if isinstance(node, str):
        if node in COMFY_TOKENS:
            key = COMFY_TOKENS[node]
            v = values[key]
            return (float(v) if "." in str(v) else int(v)) if key in COMFY_NUMBERS else str(v)
        for tok, key in COMFY_TOKENS.items():
            if tok in node:
                node = node.replace(tok, str(values[key]))
    return node


def comfy_submit(argv: list) -> int:
    """Run one image-to-video take through a ComfyUI that runs on THIS PC (its default address 127.0.0.1:8188).
    The workflow is one Naveen saved from ComfyUI with "Export (API)", with placeholders typed into its fields:
    __INPUT_IMAGE__ (LoadImage), __PROMPT__, __NEGATIVE__, __SEED__, __STEPS__, __FRAMES__, __WIDTH__, __HEIGHT__,
    __FPS__ and __OUTPUT_PREFIX__ (the save node's filename prefix). The key frame is copied into ComfyUI's input
    folder, the workflow is queued, and the finished files are copied into --out. Nothing leaves this PC."""
    import urllib.error
    import urllib.parse
    import urllib.request
    import uuid
    ap = argparse.ArgumentParser(prog="comfy-submit")
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--comfy-input-dir", required=True, help="ComfyUI's input folder (ComfyUI\\input)")
    ap.add_argument("--input-frame", required=True)
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--negative", default="")
    ap.add_argument("--seed", default="1")
    ap.add_argument("--steps", default="30")
    ap.add_argument("--frames", default="121")
    ap.add_argument("--width", default="1280")
    ap.add_argument("--height", default="720")
    ap.add_argument("--fps", default="24")
    ap.add_argument("--out", required=True)
    ap.add_argument("--prefix", default="take")
    ap.add_argument("--timeout-min", type=float, default=90)
    a = ap.parse_args(argv)
    host = urllib.parse.urlparse(a.server).hostname or ""
    if host not in ("127.0.0.1", "localhost", "::1"):
        print(f"comfy-submit only talks to a ComfyUI on this PC (127.0.0.1), not {host}", flush=True)
        return 2
    base = a.server.rstrip("/")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # never through a proxy: local only

    def call(path, data=None):
        req = urllib.request.Request(base + path, data=json.dumps(data).encode() if data is not None else None,
                                     headers={"Content-Type": "application/json"} if data is not None else {})
        with opener.open(req, timeout=60) as r:
            return r.read()

    wf = json.loads(pathlib.Path(a.workflow).read_text(encoding="utf-8"))
    if "nodes" in wf and "links" in wf:
        print("this workflow is the normal UI save; in ComfyUI use Workflow > Export (API) and point to that file",
              flush=True)
        return 2
    used = {tok for tok in COMFY_TOKENS if tok in json.dumps(wf)}
    if "__INPUT_IMAGE__" not in used:
        print("the workflow has no __INPUT_IMAGE__ placeholder (type it into the LoadImage node's image field)", flush=True)
        return 2
    frame = pathlib.Path(a.input_frame)
    name = f"{a.prefix}_{frame.stem}{frame.suffix}"
    os.makedirs(a.comfy_input_dir, exist_ok=True)
    shutil.copy2(frame, os.path.join(a.comfy_input_dir, name))
    values = {"image": name, "prompt": pathlib.Path(a.prompt_file).read_text(encoding="utf-8").strip(),
              "negative": a.negative, "prefix": f"mahabharat/{a.prefix}", "seed": a.seed, "steps": a.steps,
              "frames": a.frames, "width": a.width, "height": a.height, "fps": a.fps}
    wf = comfy_fill(wf, values)
    client = str(uuid.uuid4())
    try:
        resp = json.loads(call("/prompt", {"prompt": wf, "client_id": client}))
    except urllib.error.HTTPError as e:
        print("ComfyUI refused the workflow:", e.read().decode(errors="replace")[:2000], flush=True)
        return 3
    except OSError as e:
        print(f"ComfyUI is not answering at {base} ({e}). Start ComfyUI first.", flush=True)
        return 3
    pid = resp["prompt_id"]
    print(f"queued in ComfyUI: prompt {pid}; placeholders filled: {', '.join(sorted(used))}", flush=True)
    t0 = time.time()
    def on_term(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, on_term)                 # the dispatcher's timeout: stop the ComfyUI prompt too
    try:
        while True:
            hist = json.loads(call(f"/history/{pid}")).get(pid)
            if hist:
                status = hist.get("status", {})
                if status.get("status_str") == "error":
                    print("ComfyUI reported an error:", json.dumps(status)[:2000], flush=True)
                    return 4
                if status.get("completed", True) and hist.get("outputs") is not None:
                    break
            if time.time() - t0 > a.timeout_min * 60:
                raise TimeoutError
            time.sleep(3)
    except (KeyboardInterrupt, TimeoutError):
        try:
            call("/interrupt", {"prompt_id": pid})
            print("stopped the ComfyUI prompt", flush=True)
        except OSError:
            pass
        return 5
    os.makedirs(a.out, exist_ok=True)
    got = 0
    for node_out in hist["outputs"].values():
        for items in node_out.values():
            for it in items if isinstance(items, list) else []:
                if not isinstance(it, dict) or "filename" not in it or it.get("type", "output") != "output":
                    continue
                q = urllib.parse.urlencode({"filename": it["filename"], "subfolder": it.get("subfolder", ""),
                                            "type": "output"})
                dest = pathlib.Path(a.out) / pathlib.Path(it["filename"]).name
                if dest.exists():
                    dest = dest.with_name(f"{dest.stem}_{int(time.time())}{dest.suffix}")   # never overwrite a take
                dest.write_bytes(call(f"/view?{q}"))
                print("saved", dest, flush=True)
                got += 1
    print(f"done in {time.time() - t0:.0f} s, {got} file(s)", flush=True)
    return 0 if got else 6


# ------------------------------------------------------------------------------------------------- inside Blender only
def blender_setup(argv: list) -> None:
    """Run by Blender (--python this file ... -- blender-setup ...): sets engine, samples, size, GPU and
    'don't overwrite frames that exist'. Must not exit: Blender renders after it returns."""
    import bpy                                                   # only inside Blender
    ap = argparse.ArgumentParser(prog="blender-setup")
    ap.add_argument("--engine", default="EEVEE")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--width", type=int, default=0)
    ap.add_argument("--height", type=int, default=0)
    # not "--cycles-device": Cycles itself reads that word after "--" on Blender's command line and then insists on
    # that device, so a PC without it stops with "Found no Cycles device of the specified type" (seen 2026-12-11)
    ap.add_argument("--compute-device", default="OPTIX")
    a = ap.parse_args(argv)
    want = a.compute_device.upper()
    order = [want] + [d for d in (("CUDA",) if want == "OPTIX" else ()) if d != want]
    for sc in bpy.data.scenes:
        r = sc.render
        if a.engine.upper() == "CYCLES":
            r.engine = "CYCLES"
            sc.cycles.samples = a.samples
            try:
                prefs = bpy.context.preferences.addons["cycles"].preferences
                used, kind = [], "NONE"
                for kind in order:                                # OptiX, else CUDA on the same card, else the CPU
                    try:
                        prefs.compute_device_type = kind
                    except (TypeError, ValueError):               # this Blender build has no such backend
                        continue
                    getattr(prefs, "refresh_devices", getattr(prefs, "get_devices", lambda: None))()
                    for d in prefs.devices:
                        d.use = d.type == kind
                        if d.use:
                            used.append(d.name)
                    if used:
                        break
                if not used:
                    prefs.compute_device_type = "NONE"
                sc.cycles.device = "GPU" if used else "CPU"
                print("RENDER_SETUP cycles devices:", f"{kind} {used}" if used else
                      f"no {'/'.join(order)} device found: rendering on the CPU", flush=True)
            except Exception as e:                                # report it; Cycles then falls back to the CPU
                print("RENDER_SETUP no GPU device set:", e, flush=True)
        else:
            r.engine = "BLENDER_EEVEE"
            sc.eevee.taa_render_samples = a.samples
        if a.width and a.height:
            r.resolution_x, r.resolution_y, r.resolution_percentage = a.width, a.height, 100
        r.use_overwrite = False                                   # keep frames that exist: resume, never overwrite
        r.use_placeholder = False
        r.image_settings.file_format = "PNG"
    print(f"RENDER_SETUP engine {a.engine} samples {a.samples} size {a.width}x{a.height}", flush=True)


# ----------------------------------------------------------------------------------------------------------------- CLI
def main(argv: list | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):          # a Windows console or log file must never crash on a character
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--queue", default=str(DEFAULT_QUEUE), help="queue file (default: render_queue.json beside this)")
    ap.add_argument("--settings", default=None, help="your settings file (default ~/.mahabharat/render_queue_settings.json)")
    ap.add_argument("--out-root", default=None, help="output folder for renders, state and logs")
    ap.add_argument("--captures-dir", default=None,
                    help="the retarget's --out folder (captured/<move>.json); default <out_root>/_captures")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write the queue from shots.json")
    b.add_argument("--engine", default="eevee", choices=["eevee", "cycles"])
    b.add_argument("--ai-models", default="wan2.2", help="comma list: wan2.2, ltx")
    b.add_argument("--aspect", default="16:9", choices=["16:9", "9:16", "both"],
                   help="16:9 finals (default), 9:16 vertical for Shorts/Reels, or both (vertical jobs last)")
    b.add_argument("--ai-input", default="auto", choices=["auto", "layout", "keyframe"],
                   help="frame that drives the ai shots: auto follows each shot card's route_note")
    b.add_argument("--shots", default=str(SHOTS_JSON))
    b.add_argument("--out", default=None, help="where to write the queue (default: --queue)")
    sub.add_parser("init-settings", help="write your own settings file to edit (never overwrites)")
    r = sub.add_parser("run", help="work through the queue")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--until", default=None, help="HH:MM: start no new job after this time")
    r.add_argument("--only", default=None, help="comma list of job ids or shot ids")
    r.add_argument("--max-jobs", type=int, default=0)
    r.add_argument("--retry-failed", action="store_true", help="give failed jobs a fresh set of attempts")
    r.add_argument("--allow-other-blender", action="store_true", help="run even if Blender is not 5.3 (not for finals)")
    r.add_argument("--skip-blender-check", action="store_true", help=argparse.SUPPRESS)
    r.add_argument("--allow-sleep", action="store_true", help="do not ask Windows to stay awake")
    sub.add_parser("status", help="table of every job")
    rp = sub.add_parser("report", help="write report.md")
    rp.add_argument("--out", default=None)
    rp.add_argument("--no-verify", action="store_true", help="do not run the render checks (verify_renders.py)")
    rp.add_argument("--reuse-verify", action="store_true",
                    help="use the checks the last verify wrote (verify.json) instead of checking again")
    rp.add_argument("--every", type=int, default=1, help="pixel-check every Nth frame (1: all)")
    vf = sub.add_parser("verify", help="check the renders (verify_renders.py): frames, sizes, black/white, videos")
    vf.add_argument("--only", default="")
    vf.add_argument("--every", type=int, default=1)
    vf.add_argument("--out", default=None)
    sub.add_parser("lock-check", help="exit 3 if a dispatcher run holds the lock (used by run_overnight.ps1)")
    sbs = sub.add_parser("blender-setup", help=argparse.SUPPRESS)
    sbs.add_argument("rest", nargs=argparse.REMAINDER)
    if argv[:1] == ["comfy-submit"]:
        return comfy_submit(argv[1:])
    a = ap.parse_args(argv)
    queue_path = pathlib.Path(a.queue).resolve()

    if a.cmd == "build":
        out = pathlib.Path(a.out or queue_path)
        old = read_json(out, {}) or {}
        q = build_queue(a.engine, [m.strip() for m in a.ai_models.split(",") if m.strip()],
                        old.get("settings"), pathlib.Path(a.shots), a.ai_input, a.aspect)
        write_json_atomic(out, q)
        print(f"wrote {out}: {len(q['jobs'])} jobs from {q['shots']} shots; " +
              ", ".join(f"{v} {k}" for k, v in sorted(q["counts"].items())))
        for j in q["jobs"]:
            print(f"  {j['id']:26} {j.get('grade') or '-':2} {j['route']:5} "
                  + ("BLOCKED: " + j["blocked_reason"] if j["blocked_reason"] else
                     "WAITING ON CAPTURE: " + ", ".join(m["id"] for m in j["needs_moves"]) + " (starts by itself once "
                     "captured)" if j.get("needs_moves") else "runs once a filmed move is captured"
                     if j.get("only_when_needed") else f"ready, frames "
                     f"{j['frame_start']}-{j['frame_end']}" if j["frames"] else "ready"))
        return 0

    if a.cmd == "init-settings":
        path = pathlib.Path(a.settings).expanduser() if a.settings else default_settings_file()
        if path.exists():
            print(f"{path} exists already; edit it (nothing was changed)")
            return 0
        q = read_json(queue_path, {}) or {}
        tmpl = deep_merge(DEFAULT_SETTINGS, q.get("settings", {}))
        tmpl["_help"] = ("Your own settings for render_queue_dispatcher.py. Empty strings mean: find it automatically. "
                         "Windows paths need double backslashes, e.g. \"C:\\\\Program Files\\\\Blender Foundation\\\\"
                         "Blender 5.3\\\\blender.exe\".")
        write_json_atomic(path, tmpl)
        print(f"wrote {path}. Open it in Notepad and fill in what you need (see docs/NAVEEN_5090_RUNBOOK.md).")
        return 0

    queue = read_json(queue_path, None)
    if queue is None:
        raise SystemExit(f"queue not found: {queue_path}. Run: python {pathlib.Path(__file__).name} build")
    s = load_settings(queue, a.settings, {"out_root": a.out_root, "captures_dir": a.captures_dir})
    s["_blender"] = find_blender(s.get("blender", ""))
    state = read_json(pathlib.Path(s["out_root"]) / "state.json", {}) or {}

    if a.cmd == "run":
        return Runner(queue_path, s, a).run()
    if a.cmd == "status":
        print(cmd_status(queue, state, s["out_root"], s))
        return 0
    if a.cmd == "lock-check":
        print(f"OUT_ROOT={s['out_root']}")
        print(f"CAPTURES_DIR={s['captures_dir']}")
        print(f"BLENDER={s.get('_blender', '')}")
        info = read_json(pathlib.Path(s["out_root"]) / "dispatcher.lock", None)
        if info and info.get("host") == socket.gethostname() and pid_alive(int(info.get("pid", 0))):
            print(f"LOCKED: a dispatcher run is going (pid {info['pid']}, started {info.get('started')}); "
                  f"lock file {pathlib.Path(s['out_root']) / 'dispatcher.lock'}")
            return 3
        print(f"free: no dispatcher run holds the lock. Output folder {s['out_root']}")
        return 0
    if a.cmd == "verify":
        verify_renders = _verify_module()
        v = verify_renders.run_verify(queue, state, s, a.only, a.every, a.out)
        print(f"{v['summary']}. Wrote {v['md']}")
        for n in v["notes"]:
            print("  note:", n)
        return 1 if v["counts"].get("FAIL") else 0
    if a.cmd == "report":
        v = None
        vj = pathlib.Path(s["out_root"]) / "verify.json"
        if a.reuse_verify and vj.exists():
            v = read_json(vj, None)
            print(f"render checks from {vj}: {v.get('summary', '') if v else 'unreadable'}")
        elif not a.no_verify:
            verify_renders = _verify_module()
            v = verify_renders.run_verify(queue, state, s, every=a.every)
            print(f"render checks: {v['summary']} ({v['md']})")
        text = cmd_report(queue, state, s, v)
        out = pathlib.Path(a.out) if a.out else pathlib.Path(s["out_root"]) / "report.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
        return 0
    return 2


def _verify_module():
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import verify_renders
    return verify_renders


def _blender_entry() -> bool:
    """True when Blender runs this file with '-- blender-setup ...' after its own arguments"""
    if "--" in sys.argv and "blender-setup" in sys.argv[sys.argv.index("--") + 1:][:1]:
        try:
            import bpy  # noqa: F401
        except ImportError:
            return False
        blender_setup(sys.argv[sys.argv.index("--") + 2:])
        return True
    return False


if __name__ == "__main__":
    if not _blender_entry():
        sys.exit(main())
