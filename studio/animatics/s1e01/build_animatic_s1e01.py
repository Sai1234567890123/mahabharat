#!/usr/bin/env python3
"""S1E01 "The Scribe", story scenes sc01-sc03: timed grey-box animatic with temp sound. Free, CPU only.

    python3 studio/animatics/s1e01/build_animatic_s1e01.py --out /tmp/s1e01_animatic   [--w 640 --h 360]

Reads (never edits) studio/episodes/s1e01_the_scribe/sc0{1,2,3}/shots.json and dialogue_cues.md (P3 lane).
Writes to --out: timeline.json, timing_sheet.csv, timing_sheet.md, s1e01_animatic.edl, temp_sound.wav,
s1e01_animatic.mp4. Renders and audio stay out of git (bucket); the timing files can be committed.

Each shot is a perspective grey-box: ground grid, simple set props and capsule proxies for the cast, seen through a
pinhole camera with the shot's lens (35 mm full-frame equivalent) and its blockout cam/target where shots.json gives
them, else a default placement by shot type. camera_move is played over the shot (push, pull, crane, pan, track,
arc, tilt, shake). Letterbox 2.39:1; shot label top, subtitle (from dialogue_cues In-Out) or action bottom.
Temp sound is generated here (numpy): drone, ambience bed per set, cut ticks, a hummed voice placeholder under each
dialogue line. All of it is our own synthesis, so CC0; no recorded or third-party audio is used.
No Blender was available where this was written, so it does not use bpy; blender_vse_assemble.py rebuilds the
same edit in Blender's VSE from real renders later.
"""
import argparse, csv, json, math, re, subprocess, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
EP = ROOT / "studio" / "episodes" / "s1e01_the_scribe"
FPS = 24
SR = 48000

SET_LOOK = {  # sky top, sky horizon, ground
    "hermitage": ((60, 80, 120), (200, 170, 120), (70, 80, 55)),
    "vyasa_hermitage": ((50, 65, 100), (210, 160, 100), (70, 75, 50)),
    "river_bank": ((70, 100, 140), (190, 200, 200), (60, 85, 70)),
    "forest_road": ((90, 110, 140), (220, 190, 140), (120, 100, 65)),
    "city_gate": ((80, 100, 140), (220, 180, 130), (130, 110, 80)),
    "court_hall": ((40, 30, 30), (120, 80, 50), (90, 60, 40)),
    "sky": ((20, 30, 80), (240, 170, 90), (60, 50, 70)),
}
CHAR_COL = {"vyasa": (230, 220, 200), "brahma": (255, 220, 120), "ganesha": (216, 138, 58),
            "dushmanta": (90, 130, 200), "shakuntala": (220, 140, 160), "kanwa": (240, 240, 230),
            "viswamitra": (200, 120, 60), "menaka": (180, 200, 255), "bharata": (150, 210, 120)}
LEFT_FIRST = ["vyasa", "dushmanta", "menaka", "kanwa", "shakuntala", "viswamitra", "ganesha", "brahma", "bharata"]
DIST = {"establishing_wide": 16, "crowd": 12, "sky": 14, "wide": 8, "water": 9, "action": 9, "crane": 10,
        "sacred": 7, "two_shot": 4.5, "medium": 3.4, "hero_closeup": 1.6, "insert": 0.9}


def load():
    shots, t = [], 0.0
    for sc in ("sc01", "sc02", "sc03"):
        d = json.loads((EP / sc / "shots.json").read_text())
        titles = {s["id"]: s["title"] for s in d.get("scenes", [])}
        cues = parse_cues((EP / sc / "dialogue_cues.md").read_text(), t)
        for s in d["shots"]:
            dur = float(s["dur"])
            b = s.get("blockout", {}) or {}
            shots.append(dict(id=s["id"], sc_folder=sc, scene=s.get("scene", ""),
                              scene_title=titles.get(s.get("scene", ""), ""), start=round(t, 3),
                              end=round(t + dur, 3), dur=dur, shot_type=s.get("shot_type", "wide"),
                              camera_move=s.get("camera_move", "locked"), lens_mm=s.get("lens_mm", 35),
                              set=b.get("set", "hermitage"), cam=b.get("cam"), target=b.get("target"),
                              cam_end=b.get("cam_end"), target_end=b.get("target_end"),
                              chars=[c.lstrip("@") for c in s.get("chars", [])],
                              action=s.get("action", ""), sound=s.get("sound", ""),
                              dialogue=[c for c in cues if t - 0.01 <= c["in"] < t + dur]))
            t += dur
    return shots, t


def parse_cues(md, off):
    """In-Out times in dialogue_cues.md are on the scene-folder timeline; shift them to the episode timeline."""
    out = []
    blocks = re.split(r"\n(?=### |\d+\. \*\*In-Out|- \*\*In-Out)", md)
    for b in blocks:
        m = re.search(r"\*\*In-Out:\*\*\s*([\d.]+)\s*-\s*([\d.]+)", b)
        if not m:
            continue
        sub = re.search(r"\*\*English subtitle:\*\*\s*(.+)", b)
        who = re.search(r"\*\*Who:\*\*\s*`?@?(\w+)", b)
        text = re.sub(r"\s*\((Ganguli )?[\d\-, ]+\)\s*$", "", sub.group(1).strip()) if sub else ""
        out.append({"in": round(float(m.group(1)) + off, 2), "out": round(float(m.group(2)) + off, 2),
                    "who": who.group(1) if who else "", "text": text})
    return out


# ------------------------------------------------------------------------------------------------ camera
def default_cam(s):
    d = DIST.get(s["shot_type"], 6)
    h = {"insert": 0.9, "hero_closeup": 1.5, "sky": 0.5}.get(s["shot_type"], 1.7 if d < 6 else 3.0)
    return [0.0, -d, h], [0.0, 0.0, 1.2 if d < 6 else 1.0]


def cam_at(s, u):
    c0, t0 = (s["cam"], s["target"]) if s["cam"] and s["target"] else default_cam(s)
    c0, t0 = np.array(c0, float), np.array(t0, float)
    if s.get("cam_end") and s.get("target_end"):
        return c0 + (np.array(s["cam_end"]) - c0) * u, t0 + (np.array(s["target_end"]) - t0) * u, 0
    mv = (s["camera_move"] or "").lower()
    fwd = t0 - c0
    c, tg, shake = c0.copy(), t0.copy(), 0
    if "push" in mv or "follow" in mv or "steadicam" in mv:
        c = c0 + fwd * (0.12 if "slow" in mv else 0.25) * u
    elif "pull" in mv:
        c = c0 - fwd * 0.3 * u
    elif "crane" in mv:
        dz = 2.5 if "up" in mv else -2.5
        c = c0 + np.array([0, 0, dz * (u if "up" in mv else (1 - u))])
    elif "tilt" in mv:
        tg = t0 + np.array([0, 0, 4 * u])
    elif "whip" in mv:
        a = math.radians(-35 + 70 * (u ** 3))
        tg = c0 + rot(fwd, a)
    elif "pan" in mv:
        tg = c0 + rot(fwd, math.radians(-15 + 30 * u))
    elif "track" in mv or "lateral" in mv:
        c, tg = c0 + np.array([-1.5 + 3 * u, 0, 0]), t0 + np.array([-1.5 + 3 * u, 0, 0])
    elif "arc" in mv:
        c = t0 + rot(c0 - t0, math.radians(-12 + 24 * u))
    if s["shot_type"] == "action":
        shake = 1
    return c, tg, shake


def rot(v, a):
    x, y = v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)
    return np.array([x, y, v[2]])


class Cam:
    def __init__(self, pos, tgt, lens, W, H):
        f = tgt - pos
        f = f / (np.linalg.norm(f) + 1e-9)
        r = np.cross(f, [0, 0, 1.0])
        r = r / (np.linalg.norm(r) + 1e-9) if np.linalg.norm(r) > 1e-6 else np.array([1.0, 0, 0])
        self.p, self.f, self.r, self.u = pos, f, r, np.cross(r, f)
        self.k = (lens / 36.0) * W
        self.W, self.H = W, H

    def proj(self, pts):
        d = np.atleast_2d(pts) - self.p
        z = d @ self.f
        x, y = d @ self.r, d @ self.u
        ok = z > 0.05
        zz = np.where(ok, z, 1)
        return np.stack([self.W / 2 + self.k * x / zz, self.H / 2 - self.k * y / zz], 1), ok, z


# ------------------------------------------------------------------------------------------------ drawing
def props_for(setname, seed):
    rng = np.random.default_rng(seed)
    out = []  # (kind, x, y, w, d, h, colour)
    if setname in ("hermitage", "vyasa_hermitage"):
        out.append(("box", -3.5, 4, 3, 3, 2.4, (140, 115, 70)))
        out.append(("box", 0.6, 2.5, 0.8, 0.8, 0.5, (160, 90, 50)))
    if setname == "river_bank":
        out.append(("river", 0, 6, 60, 5, 0, (90, 140, 170)))
    if setname in ("court_hall", "city_gate"):
        for x in (-6, -3, 3, 6):
            for y in (2, 8, 14):
                out.append(("box", x, y, 0.6, 0.6, 6, (150, 120, 80)))
        if setname == "court_hall":
            out.append(("box", 4, 4, 1.6, 1.2, 1.4, (200, 160, 60)))
    if setname != "court_hall" and setname != "sky":
        for _ in range(40):
            x, y = rng.uniform(-30, 30), rng.uniform(4, 40)
            out.append(("tree", x, y, 0, 0, rng.uniform(4, 9), (50, 80 + int(rng.uniform(0, 40)), 50)))
    return out


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def render_frame(s, u, W, H, font, small, t_ep, rng):
    look = SET_LOOK.get(s["set"], SET_LOOK["hermitage"])
    pos, tgt, shake = cam_at(s, u)
    if shake:
        pos = pos + rng.normal(0, 0.03, 3)
    cam = Cam(pos, tgt, float(s["lens_mm"] or 35), W, H)
    im = Image.new("RGB", (W, H), look[2])
    dr = ImageDraw.Draw(im)
    # horizon from a far point straight ahead on the ground plane
    far = pos + np.array([cam.f[0], cam.f[1], 0]) * 500
    far[2] = 0
    hz, ok, _ = cam.proj(far)
    hy = int(np.clip(hz[0][1] if ok[0] else -1, -H, 2 * H))
    for y in range(0, max(0, min(H, hy))):
        dr.line([(0, y), (W, y)], fill=lerp(look[0], look[1], y / max(hy, 1)))
    # ground grid
    for g in range(-30, 31, 2):
        for a, b in (((g, 0, 0), (g, 60, 0)), ((-30, g + 30, 0), (30, g + 30, 0))):
            pa = np.linspace(a, b, 24)
            pp, ok, _ = cam.proj(pa)
            seg = [tuple(p) for p, o in zip(pp, ok) if o]
            if len(seg) > 1:
                dr.line(seg, fill=lerp(look[2], (0, 0, 0), 0.25), width=1)
    items = []
    for kind, x, y, w, d, h, col in props_for(s["set"], hash(s["set"]) % 999):
        items.append((np.linalg.norm(np.array([x, y, 0]) - pos), kind, (x, y, w, d, h), col, None))
    tx, ty = tgt[0], tgt[1]
    chars = sorted(s["chars"], key=lambda c: LEFT_FIRST.index(c) if c in LEFT_FIRST else 99)
    n = len(chars)
    for i, c in enumerate(chars):
        cx = tx + (i - (n - 1) / 2) * 1.3 * cam.r[0]
        cy = ty + (i - (n - 1) / 2) * 1.3 * cam.r[1]
        hgt = 1.0 if c == "bharata" else 1.75
        z0 = 1.6 if c == "brahma" else 0
        items.append((np.linalg.norm(np.array([cx, cy, 0]) - pos), "char", (cx, cy, hgt, z0),
                      CHAR_COL.get(c, (200, 200, 200)), c))
    for _, kind, g, col, name in sorted(items, key=lambda i: -i[0]):
        if kind == "tree":
            x, y, _, _, h = g
            pp, ok, z = cam.proj([(x, y, 0), (x, y, h)])
            if ok.all():
                r = max(2, cam.k * 1.6 / z[1])
                dr.line([tuple(pp[0]), tuple(pp[1])], fill=(80, 60, 40), width=max(1, int(cam.k * 0.3 / z[0])))
                dr.ellipse([pp[1][0] - r, pp[1][1] - r, pp[1][0] + r, pp[1][1] + r], fill=col)
        elif kind in ("box", "river"):
            x, y, w, d, h = g
            corners = [(x + sx * w / 2, y + sy * d / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
            pp, ok, _ = cam.proj(corners)
            if ok.all():
                for face in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)):
                    dr.polygon([tuple(pp[i]) for i in face], fill=col, outline=lerp(col, (0, 0, 0), 0.4))
        else:
            cx, cy, hgt, z0 = g
            pp, ok, z = cam.proj([(cx, cy, z0), (cx, cy, z0 + hgt)])
            if ok.all():
                r = max(2, cam.k * 0.25 / z[0])
                (x0, y0), (x1, y1) = pp
                dr.rounded_rectangle([x0 - r, y1 - r, x0 + r, y0], radius=r, fill=col, outline=(30, 30, 30))
                if name == "brahma":
                    dr.ellipse([x0 - 2.5 * r, y1 - 2.5 * r, x0 + 2.5 * r, y1 + 0.5 * r], outline=(255, 230, 150), width=2)
                dr.text((x0, y1 - r - 4), name.capitalize(), fill=(255, 255, 255), font=small, anchor="ms")
    # letterbox + overlays
    bar = int((H - W / 2.39) / 2)
    dr.rectangle([0, 0, W, bar], fill=(0, 0, 0))
    dr.rectangle([0, H - bar, W, H], fill=(0, 0, 0))
    m, sec = divmod(t_ep, 60)
    dr.text((8, 4), f"S1E01 {s['sc_folder']} sc{s['scene']} {s['scene_title']}", fill=(220, 220, 220), font=small)
    dr.text((W - 8, 4), f"{s['id']}  {s['shot_type']}  {s['camera_move']}  {s['lens_mm']}mm  {int(m):02d}:{sec:05.2f}",
            fill=(255, 210, 120), font=small, anchor="ra")
    dr.rectangle([0, bar - 3, int(W * u), bar - 1], fill=(255, 190, 80))
    line = next((d for d in s["dialogue"] if d["in"] <= t_ep < d["out"] and d["text"]), None)
    txt, col = (f"{line['who'].capitalize()}: {line['text']}", (255, 255, 255)) if line else (s["action"], (150, 150, 150))
    words, rows, cur = txt.split(), [], ""
    for w in words:
        if dr.textlength(cur + " " + w, font=font) > W - 30:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    rows.append(cur)
    for i, r in enumerate(rows[:2]):
        dr.text((W / 2, H - bar + 6 + i * (font.size + 2)), r, fill=col, font=font, anchor="ma")
    return im


# ------------------------------------------------------------------------------------------------ sound
def sound(shots, total, path):
    n = int(total * SR) + SR
    rng = np.random.default_rng(7)
    t = np.arange(n) / SR
    L = np.zeros(n)
    sa = 130.81  # C3 drone: Sa, Pa, upper Sa
    for f, a in ((sa, 0.05), (sa * 1.5, 0.03), (sa * 2, 0.025), (sa * 0.5, 0.04)):
        L += a * np.sin(2 * np.pi * f * t) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t + f))
    noise = rng.normal(0, 1, n)
    k = 400
    low = np.convolve(noise, np.ones(k) / k, mode="same")
    for s in shots:
        a, b = int(s["start"] * SR), int(s["end"] * SR)
        seg = slice(a, b)
        st = s["set"]
        if st == "river_bank":
            L[seg] += 0.6 * low[seg] * 6
        elif st in ("forest_road", "hermitage", "vyasa_hermitage"):
            L[seg] += 0.3 * low[seg] * 6
            for c in rng.uniform(a, b, int(s["dur"] * 1.5)).astype(int):  # bird chirps
                m = min(n - c, int(0.08 * SR))
                tt = np.arange(m) / SR
                L[c:c + m] += 0.06 * np.sin(2 * np.pi * (3000 + 2000 * tt / 0.08) * tt) * np.hanning(m)
        elif st == "court_hall":
            L[seg] += 0.15 * low[seg] * 6
        elif st == "sky":
            L[seg] += 0.8 * low[seg] * 6 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t[seg]))
        if "fire" in s["sound"].lower():
            for c in rng.uniform(a, b, int(s["dur"] * 6)).astype(int):
                m = min(n - c, 200)
                L[c:c + m] += rng.normal(0, 0.15, m) * np.exp(-np.arange(m) / 40)
        m = min(n - a, int(0.03 * SR))  # cut tick
        L[a:a + m] += 0.12 * np.sin(2 * np.pi * 1000 * np.arange(m) / SR) * np.exp(-np.arange(m) / 300)
        for d in s["dialogue"]:  # hummed voice placeholder at syllable rate
            i0, i1 = int(d["in"] * SR), int(d["out"] * SR)
            tt = np.arange(i1 - i0) / SR
            f0 = {"shakuntala": 220, "menaka": 240, "bharata": 260}.get(d["who"], 120)
            env = (0.5 + 0.5 * np.sin(2 * np.pi * 4.5 * tt) ** 2) * np.minimum(1, np.minimum(tt, tt[::-1]) * 20)
            v = sum(np.sin(2 * np.pi * f0 * h * tt) / h for h in (1, 2, 3, 4))
            L[i0:i1] += 0.12 * env * v
    L = L / (np.max(np.abs(L)) + 1e-9) * 0.8
    pcm = (np.stack([L, L], 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ------------------------------------------------------------------------------------------------ main
def tc(sec):
    f = int(round(sec * FPS))
    return f"{f // (3600 * FPS):02d}:{f // (60 * FPS) % 60:02d}:{f // FPS % 60:02d}:{f % FPS:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--w", type=int, default=640)
    ap.add_argument("--h", type=int, default=360)
    ap.add_argument("--no-video", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shots, total = load()
    keep = [k for k in shots[0] if k not in ("cam", "target", "cam_end", "target_end")]
    (out / "timeline.json").write_text(json.dumps(
        {"fps": FPS, "width": a.w, "height": a.h, "total_s": total,
         "shots": [{k: s[k] for k in keep} for s in shots]}, indent=1, ensure_ascii=False))
    with open(out / "timing_sheet.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["shot", "folder", "scene", "scene_title", "in_tc", "out_tc", "start_s", "dur_s", "shot_type",
                    "camera_move", "lens_mm", "set", "chars", "dialogue_lines", "sound"])
        for s in shots:
            w.writerow([s["id"], s["sc_folder"], s["scene"], s["scene_title"], tc(s["start"]), tc(s["end"]), s["start"],
                        s["dur"], s["shot_type"], s["camera_move"], s["lens_mm"], s["set"], " ".join(s["chars"]),
                        len(s["dialogue"]), s["sound"]])
    with open(out / "s1e01_animatic.edl", "w") as f:
        f.write("TITLE: S1E01 THE SCRIBE SC01-SC03 ANIMATIC\nFCM: NON-DROP FRAME\n\n")
        for i, s in enumerate(shots, 1):
            f.write(f"{i:03d}  {s['id']:<8} V     C        00:00:00:00 {tc(s['dur'])} {tc(s['start'])} {tc(s['end'])}\n"
                    f"* FROM CLIP NAME: {s['id']}_{s['shot_type']}\n\n")
    md = ["| Shot | In | Out | Dur | Type | Move | Lines |", "|---|---|---|---|---|---|---|"]
    md += [f"| {s['id']} | {tc(s['start'])} | {tc(s['end'])} | {s['dur']:g}s | {s['shot_type']} | {s['camera_move']} | "
           f"{len(s['dialogue'])} |" for s in shots]
    (out / "timing_sheet.md").write_text("\n".join(md) + f"\n\nTotal {total:g} s, {len(shots)} shots.\n")
    sound(shots, total, out / "temp_sound.wav")
    if a.no_video:
        return
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(10, a.h // 26))
        small = ImageFont.truetype("DejaVuSans.ttf", max(8, a.h // 34))
    except OSError:
        font = small = ImageFont.load_default()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{a.w}x{a.h}", "-r", str(FPS), "-i", "-", "-i", str(out / "temp_sound.wav"),
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-shortest", str(out / "s1e01_animatic.mp4")],
                          stdin=subprocess.PIPE)
    rng = np.random.default_rng(1)
    for s in shots:
        nf = int(round(s["dur"] * FPS))
        for i in range(nf):
            im = render_frame(s, i / max(nf - 1, 1), a.w, a.h, font, small, s["start"] + i / FPS, rng)
            ff.stdin.write(im.tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
