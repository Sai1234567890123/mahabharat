#!/usr/bin/env python3
"""Build storyboard animatics for the two choreography sequences.

For each sequence (battle_mace_duel 90 s, dance_brihannala 75 s) this script:
  1. reads the sub-shot timing list (coverage.json: id, t_in, t_out, action, camera_move);
     if it is missing, falls back to the fixed beat skeleton from the shared brief;
  2. scans the storyboard panel folders and picks, per sub-shot, the panel whose
     id (name) or time is nearest (time read from the filename or a JSON sidecar);
  3. holds that panel for the sub-shot's duration with a gentle push-in (Ken Burns)
     and a caption bar (sub-shot id, timecode, action, camera move);
     where no panel fits, it draws a clean placeholder card with the sub-shot text;
  4. puts a 2 s slate at the start (the audio is delayed by the same 2 s, so
     sequence time t sits at video time t + 2 s);
  5. encodes 1280x720, 24 fps, H.264 yuv420p with ffmpeg and muxes the temp WAV if present;
  6. writes README.txt with what went in.

Usage:
  python3 build_animatic.py                 # build both once
  python3 build_animatic.py --watch 720 --interval 60   # rebuild when inputs change

Needs only Pillow, numpy (optional) and ffmpeg. No network, no installs.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHOREO = os.path.join(REPO, "studio", "choreography")
PF = os.environ.get("CHOREO_FILES", "/mnt/project-files/choreography")
OUT_DIR = os.path.join(PF, "previews", "animatic")

W, H, FPS = 1280, 720, 24
SLATE_S = 2.0
PUSH = 0.07          # Ken Burns: scale 1.00 -> 1.07 over each hold
FFMPEG = "/usr/bin/ffmpeg" if os.path.exists("/usr/bin/ffmpeg") else "ffmpeg"

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(size, bold=False, mono=False):
    name = "DejaVuSansMono.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except Exception:
        return ImageFont.load_default()


SEQUENCES = {
    "battle_mace_duel": {
        "title": "THE MACE DUEL",
        "subtitle": "S6E22 sc10  |  Bhima vs Duryodhana at Samantapanchaka",
        "duration": 90.0,
        "coverage": os.path.join(CHOREO, "battle_mace_duel", "coverage.json"),
        "panel_dirs": [os.path.join(PF, "renders", "boards_battle_a"),
                       os.path.join(PF, "renders", "boards_battle_b")],
        "audio": os.path.join(PF, "audio", "score", "battle_temp.wav"),
        "out": "battle_mace_duel_animatic_v1.mp4",
        "accent": (196, 120, 48),
        "fallback": [
            ("B1", 0, 15, "Approach from opposite sides, bull-like charge, first mace clash at 9.0 s, recoil", "wide to medium"),
            ("B2", 15, 30, "Mandalas: circling, advancing, receding, feints (Duryodhana clockwise, Bhima counter-clockwise)", "orbit"),
            ("B3", 30, 45, "Duryodhana strikes Bhima's head at 38.0 s; Bhima does not move; both end in GUARD", "push-in"),
            ("B4", 45, 60, "Bhima hurls his mace (50.0 s); Duryodhana jumps aside (51.0 s), strikes Bhima's chest (53.5 s)", "whip pan"),
            ("B5", 60, 75, "Flank strike 63 s; forehead strike 68 s; Duryodhana falls like a sala tree 71.5 s, rises 74 s", "handheld"),
            ("B6", 75, 90, "Duryodhana knocks Bhima down 78 s; flowers fall from 81 s; Bhima wipes his face, rises 88 s", "crane up"),
        ],
    },
    "dance_brihannala": {
        "title": "BRIHANNALA'S LESSON",
        "subtitle": "S4E15 sc03  |  Virata's dancing hall  |  96 BPM, 8-beat cycle",
        "duration": 75.0,
        "coverage": os.path.join(CHOREO, "dance_brihannala", "coverage.json"),
        "panel_dirs": [os.path.join(PF, "renders", "boards_dance")],
        "audio": os.path.join(PF, "audio", "score", "dance_temp.wav"),
        "out": "dance_brihannala_animatic_v1.mp4",
        "accent": (150, 120, 200),
        "fallback": [
            ("D1", 0, 10, "Hall establishing; Brihannala keeps time with claps and syllables; invocation: eyes, neck, hands", "slow dolly"),
            ("D2", 10, 30, "Teaching: demonstration, Uttara mirrors, one slip, quiet correction of the arm line, clean repeat", "two-shot"),
            ("D3", 30, 55, "Ensemble: line -> V -> circle; the phrase at double speed from 40 s", "overhead crane"),
            ("D4", 55, 70, "Climax: rapid footwork, turns, final pose lands on the sam at 70.0 s", "track"),
            ("D5", 70, 75, "Held tableau; Brihannala's quiet pride; camera drifts to the bedstead", "drift"),
        ],
    },
}


# ---------------------------------------------------------------- inputs
def _find_subshot_list(obj):
    """Return the first list of dicts that look like sub-shots (have t_in/t_out)."""
    if isinstance(obj, list):
        if obj and all(isinstance(x, dict) for x in obj) and any(
                ("t_in" in x or "start" in x or "in" in x) for x in obj):
            out = []
            for x in obj:
                if any(k in x for k in ("t_in", "start", "in")):
                    out.append(x)
                else:  # nested container inside a list (e.g. beats with subshots)
                    out.extend(_find_subshot_list(x) or [])
            return out
        res = []
        for x in obj:
            r = _find_subshot_list(x)
            if r:
                res.extend(r)
        return res
    if isinstance(obj, dict):
        for key in ("subshots", "sub_shots", "shots", "coverage", "items", "beats"):
            if key in obj:
                r = _find_subshot_list(obj[key])
                if r:
                    return r
        res = []
        for v in obj.values():
            if isinstance(v, (list, dict)):
                r = _find_subshot_list(v)
                if r:
                    res.extend(r)
        return res
    return []


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        m = re.match(r"^\s*(\d+):(\d+)(?::(\d+))?\s*$", v)
        if m:  # mm:ss or hh:mm:ss
            parts = [int(p) for p in m.groups() if p is not None]
            s = 0
            for p in parts:
                s = s * 60 + p
            return float(s)
        m = re.search(r"-?\d+(?:\.\d+)?", v)
        if m:
            return float(m.group(0))
    return None


def load_subshots(seq):
    dur = seq["duration"]
    src = "fallback (beat skeleton from BRIEF.md)"
    subs = []
    path = seq["coverage"]
    if os.path.exists(path):
        try:
            data = json.load(open(path))
            raw = _find_subshot_list(data)
            for i, r in enumerate(raw):
                tin = _num(r.get("t_in", r.get("start", r.get("in"))))
                tout = _num(r.get("t_out", r.get("end", r.get("out"))))
                if tin is None or tout is None:
                    continue
                subs.append({
                    "id": str(r.get("id", r.get("name", "S%02d" % (i + 1)))),
                    "t_in": tin, "t_out": tout,
                    "action": str(r.get("action", r.get("description", r.get("desc", "")))),
                    "camera_move": str(r.get("camera_move", r.get("camera", ""))),
                })
            if subs:
                # frames instead of seconds?
                if max(s["t_out"] for s in subs) > dur * 2.5:
                    for s in subs:
                        s["t_in"] /= FPS
                        s["t_out"] /= FPS
                src = os.path.relpath(path, REPO)
        except Exception as e:  # noqa
            print("  ! could not read %s: %s" % (path, e))
            subs = []
    if not subs:
        subs = [{"id": i, "t_in": float(a), "t_out": float(b), "action": t, "camera_move": c}
                for (i, a, b, t, c) in seq["fallback"]]
    subs.sort(key=lambda s: s["t_in"])
    # sanitise: clip, fill gaps, drop overlaps so the timeline is continuous 0..dur
    clean = []
    cursor = 0.0
    for s in subs:
        tin = max(0.0, min(dur, s["t_in"]))
        tout = max(0.0, min(dur, s["t_out"]))
        if tout <= cursor + 1e-6:
            continue
        if tin > cursor + 1e-6:  # gap -> extend previous or add a filler
            if clean:
                clean[-1]["t_out"] = tin
            else:
                tin = 0.0
        tin = max(tin, cursor)
        c = dict(s)
        c["t_in"], c["t_out"] = tin, tout
        clean.append(c)
        cursor = tout
    if clean and clean[-1]["t_out"] < dur:
        clean[-1]["t_out"] = dur
    return clean, src


IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")
TIME_KEYS = ("t", "time", "time_s", "t_s", "sec", "seconds", "timecode", "tc", "t_mid", "t_in", "start")


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def _time_from_name(name):
    base = os.path.splitext(name)[0].lower()
    pats = [
        (r"(?:^|[_\-\s])t(\d+(?:[.p]\d+)?)(?:s)?(?=$|[_\-\s.])", 1.0),
        (r"(?:^|[_\-\s])(\d+(?:[.p]\d+)?)s(?=$|[_\-\s.])", 1.0),
        (r"(?:^|[_\-\s])f(?:rame)?(\d{2,5})(?=$|[_\-\s.])", 1.0 / FPS),
    ]
    for p, mul in pats:
        m = re.search(p, base)
        if m:
            return float(m.group(1).replace("p", ".")) * mul
    m = re.search(r"(\d{1,2})[-_:](\d{2})[-_:](\d{2})", base)  # mm-ss-ff
    if m:
        return int(m.group(1)) * 60 + int(m.group(2)) + int(m.group(3)) / FPS
    return None


def _meta_time(d):
    for k in TIME_KEYS:
        if k in d:
            v = _num(d[k])
            if v is not None:
                if k in ("t_in", "start") and "t_out" in d and _num(d["t_out"]) is not None:
                    return (v + _num(d["t_out"])) / 2.0
                return v
    if "frame" in d and _num(d["frame"]) is not None:
        return _num(d["frame"]) / FPS
    return None


def board_script_hints(d):
    """Read PANELS = [dict(t=.., id=.., sub=..), ...] from tools/<folder>.py without running it."""
    import ast
    hints = {}
    py = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(d.rstrip("/")) + ".py")
    if not os.path.exists(py):
        return hints
    try:
        tree = ast.parse(open(py).read())
    except Exception:
        return hints
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PANELS" for t in node.targets) \
                and isinstance(node.value, ast.List):
            for i, el in enumerate(node.value.elts, 1):
                kv = {}
                if isinstance(el, ast.Call):
                    for k in el.keywords:
                        if isinstance(k.value, ast.Constant):
                            kv[k.arg] = k.value.value
                elif isinstance(el, ast.Dict):
                    for k, v in zip(el.keys, el.values):
                        if isinstance(k, ast.Constant) and isinstance(v, ast.Constant):
                            kv[k.value] = v.value
                stems = [str(kv["id"])] if "id" in kv else []
                stems += ["panel_%02d" % i]
                for st in stems:
                    hints[st.lower()] = kv
    return hints


def scan_panels(dirs):
    """Return list of panels: {path, name, t, ids(list), source}."""
    panels = {}
    for d in dirs:
        if not os.path.isdir(d):
            continue
        files = sorted(os.listdir(d))
        hints = board_script_hints(d)
        for f in files:
            if f.lower().startswith("cap_") and f[4:] in files:
                continue  # prefer the raw panel; the animatic draws its own caption
            p = os.path.join(d, f)
            if not f.lower().endswith(IMG_EXT) or not os.path.isfile(p):
                continue
            low = f.lower()
            if any(k in low for k in ("contact", "sheet", "thumb", "_tmp", ".part")):
                continue
            panels[p] = {"path": p, "name": f, "t": _time_from_name(f), "ids": [], "tsrc": "filename"}
            h = hints.get(os.path.splitext(f)[0].lower()) or hints.get(os.path.splitext(f)[0].lower()[4:])
            if h and _num(h.get("t")) is not None:
                panels[p]["t"], panels[p]["tsrc"] = _num(h["t"]), "board script"
            side = os.path.splitext(p)[0] + ".json"
            if os.path.exists(side):
                try:
                    meta = json.load(open(side))
                    if isinstance(meta, dict):
                        mt = _meta_time(meta)
                        if mt is not None:
                            panels[p]["t"], panels[p]["tsrc"] = mt, "sidecar"
                        for k in ("id", "sub", "subshot", "sub_shot", "subshot_id"):
                            if k in meta:
                                panels[p]["ids"].append(str(meta[k]))
                except Exception:
                    pass
        # folder-level index JSONs listing many panels
        for j in glob.glob(os.path.join(d, "*.json")):
            if os.path.splitext(j)[0] + ".png" in panels or os.path.splitext(j)[0] + ".jpg" in panels:
                continue
            try:
                meta = json.load(open(j))
            except Exception:
                continue
            entries = meta if isinstance(meta, list) else next(
                (v for v in meta.values() if isinstance(v, list)), []) if isinstance(meta, dict) else []
            if isinstance(meta, dict) and not entries:  # {"B4-1": {...}, ...} keyed by file stem
                entries = [dict(v, file=k + ".png") for k, v in meta.items() if isinstance(v, dict)]
            for e in entries:
                if not isinstance(e, dict):
                    continue
                fn = next((e[k] for k in ("file", "png", "image", "path", "filename", "panel") if k in e), None)
                if not fn:
                    continue
                fp = fn if os.path.isabs(fn) else os.path.join(d, os.path.basename(fn))
                if fp not in panels:
                    continue
                mt = _meta_time(e)
                if mt is not None:
                    panels[fp]["t"], panels[fp]["tsrc"] = mt, "index json"
                for k in ("id", "sub", "subshot", "sub_shot", "subshot_id"):
                    if k in e:
                        panels[fp]["ids"].append(str(e[k]))
    out = sorted(panels.values(), key=lambda x: x["name"])
    return out


def assign_panels(subs, panels, dur):
    """Pick a panel per sub-shot. Returns list of (panel or None, how)."""
    # panels with no time at all: map by order across the duration
    untimed = [p for p in panels if p["t"] is None and not p["ids"]]
    if untimed and len(untimed) == len(panels):
        n = len(untimed)
        for i, p in enumerate(untimed):
            p["t"], p["tsrc"] = (i + 0.5) * dur / n, "order"
    result = []
    sub_ids = [_norm(s["id"]) for s in subs]
    for s in subs:
        sid = _norm(s["id"])
        mid = (s["t_in"] + s["t_out"]) / 2.0
        best, how = None, None
        # 1. explicit id match (sidecar id or filename containing the id, longest id wins)
        cands = []
        for p in panels:
            pid = [_norm(x) for x in p["ids"]]
            nm = _norm(os.path.splitext(p["name"])[0])
            if sid and (sid in pid or (len(sid) >= 2 and sid in nm and
                        not any(len(o) > len(sid) and o.startswith(sid) and o in nm for o in sub_ids))):
                cands.append(p)
        if cands:
            best = min(cands, key=lambda p: abs((p["t"] if p["t"] is not None else mid) - mid))
            how = "id match"
        else:
            timed = [p for p in panels if p["t"] is not None]
            inside = [p for p in timed if s["t_in"] - 1e-6 <= p["t"] < s["t_out"] + 1e-6]
            if inside:
                best = min(inside, key=lambda p: abs(p["t"] - mid))
                how = "time inside (%s)" % best["tsrc"]
            elif timed:
                near = min(timed, key=lambda p: abs(p["t"] - mid))
                tol = max(3.0, (s["t_out"] - s["t_in"]) * 0.75)
                if abs(near["t"] - mid) <= tol:
                    best, how = near, "nearest time (%s, %+.1fs)" % (near["tsrc"], near["t"] - mid)
        result.append((best, how))
    return result


# ---------------------------------------------------------------- drawing
def tc(t):
    f = int(round(t * FPS))
    return "%02d:%02d:%02d" % (f // (FPS * 60), (f // FPS) % 60, f % FPS)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_panel(path):
    im = Image.open(path).convert("RGB")
    canvas = Image.new("RGB", (W, H), (14, 14, 18))
    r = min(W / im.width, H / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas.paste(im, ((W - nw) // 2, (H - nh) // 2))
    return canvas


def placeholder_card(seq, s):
    acc = seq["accent"]
    im = Image.new("RGB", (W, H), (28, 30, 38))
    d = ImageDraw.Draw(im)
    # subtle grid + frame lines
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(34, 36, 45))
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(34, 36, 45))
    d.rectangle([60, 50, W - 60, H - 150], outline=(90, 94, 110), width=2)
    d.rectangle([60, 50, 74, H - 150], fill=acc)
    d.text((100, 78), s["id"], font=font(64, bold=True), fill=(240, 240, 245))
    d.text((100, 160), "%s  ->  %s   (%.1f s)" % (tc(s["t_in"]), tc(s["t_out"]), s["t_out"] - s["t_in"]),
            font=font(26, mono=True), fill=(190, 192, 205))
    y = 220
    for line in wrap(d, s["action"] or "(no action text)", font(30), W - 220)[:5]:
        d.text((100, y), line, font=font(30), fill=(225, 225, 232))
        y += 42
    if s.get("camera_move"):
        d.text((100, y + 12), "Camera: " + s["camera_move"], font=font(24), fill=acc)
    d.text((W - 360, H - 200), "PANEL PENDING", font=font(30, bold=True), fill=(120, 124, 140))
    return im


def slate(seq, subs, n_real, audio_ok):
    acc = seq["accent"]
    im = Image.new("RGB", (W, H), (10, 10, 12))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=acc)
    d.text((80, 90), "MAHABHARATA  |  CHOREOGRAPHY ANIMATIC", font=font(26, bold=True), fill=(170, 170, 180))
    d.text((80, 150), seq["title"], font=font(72, bold=True), fill=(245, 240, 230))
    d.text((80, 250), seq["subtitle"], font=font(28), fill=(210, 210, 215))
    rows = [
        ("Version", "v1 (storyboard animatic, temp)"),
        ("Length", "%.0f s sequence + %.0f s slate, %d fps, %dx%d" % (seq["duration"], SLATE_S, FPS, W, H)),
        ("Sub-shots", "%d  (%d with panels, %d placeholder cards)" % (len(subs), n_real, len(subs) - n_real)),
        ("Audio", "temp score" if audio_ok else "none (silent)"),
        ("Built", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]
    y = 340
    for k, v in rows:
        d.text((80, y), k.upper(), font=font(22, bold=True), fill=acc)
        d.text((300, y), v, font=font(24), fill=(225, 225, 230))
        y += 44
    d.text((80, H - 70), "Temp material, not for release. No gore. Sequence time t = video time - %.0f s."
           % SLATE_S, font=font(20), fill=(130, 130, 140))
    return im


def caption_overlay(seq, s, has_panel):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    bar_h = 96
    d.rectangle([0, H - bar_h, W, H], fill=(0, 0, 0, 185))
    d.rectangle([0, H - bar_h, 8, H], fill=seq["accent"] + (255,))
    d.text((24, H - bar_h + 12), s["id"], font=font(28, bold=True), fill=(255, 255, 255, 255))
    d.text((24, H - bar_h + 52), "%s-%s" % (tc(s["t_in"]), tc(s["t_out"])), font=font(18, mono=True),
           fill=(200, 200, 210, 255))
    lines = wrap(d, s["action"], font(22), W - 260 - 40)[:2]
    for i, line in enumerate(lines):
        d.text((260, H - bar_h + 12 + i * 30), line, font=font(22), fill=(240, 240, 240, 255))
    cam = ("Camera: " + s["camera_move"]) if s.get("camera_move") else ""
    if not has_panel:
        cam = (cam + "   " if cam else "") + "[placeholder]"
    d.text((260, H - 30), cam, font=font(17), fill=seq["accent"] + (255,))
    return ov


def ken_burns(base, u):
    """u in 0..1 -> push-in crop of base, resized to WxH."""
    z = 1.0 + PUSH * (u * u * (3 - 2 * u))  # smoothstep ease
    cw, ch = W / z, H / z
    x0 = (W - cw) / 2.0
    y0 = (H - ch) / 2.0 - (H - ch) * 0.15  # drift slightly upward (faces sit high)
    return base.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)


# ---------------------------------------------------------------- build
def probe_audio(path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        return None
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nw=1:nk=1", path], capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def build(key, log):
    seq = SEQUENCES[key]
    dur = seq["duration"]
    subs, cov_src = load_subshots(seq)
    panels = scan_panels(seq["panel_dirs"])
    picks = assign_panels(subs, panels, dur)
    adur = probe_audio(seq["audio"])
    audio_ok = adur is not None
    n_real = sum(1 for p, _ in picks if p)
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, seq["out"])
    tmp = out + ".tmp.mp4"
    total = SLATE_S + dur
    nframes = int(round(total * FPS))

    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-"]
    if audio_ok:
        ms = int(SLATE_S * 1000)
        cmd += ["-i", seq["audio"], "-filter_complex",
                "[1:a]aformat=channel_layouts=stereo,adelay=%d|%d,apad[a]" % (ms, ms),
                "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-t", "%.3f" % total, "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    tcf = font(18, mono=True)
    sl = slate(seq, subs, n_real, audio_ok)
    sl_bytes = sl.tobytes()
    f = 0
    kb = sl
    for _ in range(int(round(SLATE_S * FPS))):
        proc.stdin.write(sl_bytes)
        f += 1
    used = []
    for s, (p, how) in zip(subs, picks):
        # several panels timed inside one sub-shot: show each from its own time (first from t_in)
        inside = sorted({q["path"]: q for q in panels if q["t"] is not None
                         and s["t_in"] - 1e-6 <= q["t"] < s["t_out"] - 0.5}.values(), key=lambda q: q["t"])
        if len(inside) >= 2:
            segs = [(s["t_in"] if k == 0 else q["t"], q) for k, q in enumerate(inside)]
        else:
            segs = [(s["t_in"], p)]
        used.append(" + ".join(q["name"] for _, q in segs) if p else None)
        ov = caption_overlay(seq, s, bool(p))
        bar = ov.crop((0, H - 96, W, H))
        bar_rgb, bar_a = bar.convert("RGB"), bar.getchannel("A")
        for k, (t0, q) in enumerate(segs):
          t1 = segs[k + 1][0] if k + 1 < len(segs) else s["t_out"]
          base = fit_panel(q["path"]) if q else placeholder_card(seq, s)
          f_in = int(round((SLATE_S + t0) * FPS))
          f_out = int(round((SLATE_S + t1) * FPS))
          n = max(1, f_out - f_in)
          for i in range(n):
              u = i / max(1, n - 1)
              if i % 2 == 0:  # new push-in step every 2nd frame (12 steps/s), saves CPU
                  kb = ken_burns(base, u) if p else ken_burns(base, u * 0.4)
                  kb.paste(bar_rgb, (0, H - 96), bar_a)
              fr = kb.copy()
              d = ImageDraw.Draw(fr)
              t = (f - SLATE_S * FPS) / FPS
              label = "%s  TC %s  f%04d" % (key, tc(max(0.0, t)), int(round(t * FPS)))
              d.rectangle([W - 16 - d.textlength(label, font=tcf) - 12, 10, W - 16, 38], fill=(0, 0, 0))
              d.text((W - 16 - d.textlength(label, font=tcf) - 6, 14), label, font=tcf, fill=(255, 255, 255))
              proc.stdin.write(fr.tobytes())
              f += 1
    while f < nframes:  # rounding safety
        proc.stdin.write(fr.tobytes())
        f += 1
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError("ffmpeg failed for %s (rc %d)" % (key, rc))
    os.replace(tmp, out)
    log[key] = {
        "out": out, "seconds": total, "frames": f, "coverage": cov_src,
        "audio": ("%s (%.1f s)" % (seq["audio"], adur)) if audio_ok else None,
        "subs": [(s, u, how) for s, u, (p, how) in zip(subs, used, picks)],
        "n_real": n_real, "n_panels_found": len(panels),
    }
    print("  built %s: %.1f s, %d sub-shots (%d panels, %d placeholders), audio %s"
          % (seq["out"], total, len(subs), n_real, len(subs) - n_real, "yes" if audio_ok else "no"))


def write_readme(log):
    lines = ["Storyboard animatics (v1), built by studio/choreography/tools/build_animatic.py",
             "Built: %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
             "Format: %dx%d, %d fps, H.264 yuv420p, AAC audio when a temp WAV was found." % (W, H, FPS),
             "Each file opens with a %.0f s slate; the temp score is delayed by the same %.0f s,"
             % (SLATE_S, SLATE_S),
             "so sequence time t = video time - %.0f s. The burnt-in TC at top right is sequence time." % SLATE_S,
             "Panels are held for their sub-shot with a slow push-in (Ken Burns); the caption bar shows",
             "sub-shot id, in/out timecode, action and camera move. Placeholder = grey card with the text.",
             ""]
    for key, L in log.items():
        lines += ["=" * 72, "%s  ->  %s" % (key, os.path.basename(L["out"])),
                  "Length: %.1f s (%d frames incl. slate)" % (L["seconds"], L["frames"]),
                  "Sub-shot timings from: %s" % L["coverage"],
                  "Audio: %s" % (L["audio"] or "none found, silent"),
                  "Panels found in board folders: %d; sub-shots with a real panel: %d of %d"
                  % (L["n_panels_found"], L["n_real"], len(L["subs"])), ""]
        for s, name, how in L["subs"]:
            lines.append("  %-14s %s-%s  %s" % (s["id"], tc(s["t_in"]), tc(s["t_out"]),
                                                ("PANEL %s  [%s]" % (name, how)) if name else "PLACEHOLDER"))
        lines.append("")
    open(os.path.join(OUT_DIR, "README.txt"), "w").write("\n".join(lines) + "\n")


def input_signature():
    sig = []
    for seq in SEQUENCES.values():
        paths = [seq["coverage"], seq["audio"]]
        for d in seq["panel_dirs"]:
            paths += glob.glob(os.path.join(d, "*"))
        for p in sorted(paths):
            if os.path.isfile(p):
                st = os.stat(p)
                sig.append((p, st.st_size, int(st.st_mtime)))
    return tuple(sig)


def build_all(only=None):
    log = {}
    for key in SEQUENCES:
        if only and key not in only:
            continue
        try:
            build(key, log)
        except Exception as e:
            print("  ! %s failed: %s" % (key, e))
    if log:
        write_readme(log)
    return log


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", choices=list(SEQUENCES), help="build only these sequences")
    ap.add_argument("--watch", type=float, default=0, help="keep polling for this many seconds")
    ap.add_argument("--interval", type=float, default=60, help="poll interval in seconds")
    ap.add_argument("--settle", type=float, default=20,
                    help="seconds inputs must be unchanged before a rebuild (lets writers finish)")
    a = ap.parse_args()
    print("[%s] build" % time.strftime("%H:%M:%S"))
    build_all(a.only)
    last = input_signature()
    end = time.time() + a.watch
    while time.time() < end:
        time.sleep(min(a.interval, max(0, end - time.time())))
        sig = input_signature()
        if sig != last:
            time.sleep(min(a.settle, max(0, end - time.time())))
            sig2 = input_signature()
            if sig2 != sig:
                continue  # still being written; check again next tick
            print("[%s] inputs changed, rebuilding" % time.strftime("%H:%M:%S"))
            build_all(a.only)
            last = sig2
        else:
            print("[%s] no change" % time.strftime("%H:%M:%S"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
