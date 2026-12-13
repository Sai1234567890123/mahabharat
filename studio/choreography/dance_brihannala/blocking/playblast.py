"""PIL playblast of the Brihannala's Lesson blocking (640x360, 24 fps, frames 1-1800) with a cycle/count counter.

Reads playblast_data.npz + playblast_meta.json written by block_dance.py (bone heads/tails evaluated in bpy, and the
front-wide camera per frame), draws capsule limbs, skirts and the hall with Pillow, pipes frames to ffmpeg, and muxes
the temp score if it exists.

    python3 playblast.py [--data /mnt/project-files/choreography/blend/dance] [--out .../previews/dance/x.mp4]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 640, 360
SENSOR = 36.0
CYCLE, COUNT = 5.0, 0.625
SKIN = (150, 104, 72)
SECTIONS = [(0, 10, "D1 invocation"), (10, 30, "D2 teaching"), (30, 55, "D3 ensemble"), (55, 70, "D4 climax"),
            (70, 75.1, "D5 tableau")]


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


class Cam:
    def __init__(self, M, lens):
        self.inv = np.linalg.inv(M); self.f = lens / SENSOR * W

    def p(self, P):
        P = np.asarray(P, float)
        q = (self.inv[:3, :3] @ P.T).T + self.inv[:3, 3] if P.ndim == 2 else self.inv[:3, :3] @ P + self.inv[:3, 3]
        d = -q[..., 2]
        d = np.maximum(d, 0.05)
        x = W / 2 + q[..., 0] / d * self.f; y = H / 2 - q[..., 1] / d * self.f
        return np.stack([x, y], -1), d

    def ppm(self, d):
        return self.f / max(d, 0.05)


def draw_hall(dr, cam):
    floor = [(-7, -5, 0), (7, -5, 0), (7, 5, 0), (-7, 5, 0)]
    pts, _ = cam.p(np.array(floor))
    dr.polygon([tuple(p) for p in pts], fill=(92, 70, 50))
    for x in np.arange(-7, 7.01, 1.0):
        a, _ = cam.p(np.array([[x, -5, 0], [x, 5, 0]])); dr.line([tuple(a[0]), tuple(a[1])], fill=(104, 80, 58), width=1)
    for y in np.arange(-5, 5.01, 1.0):
        a, _ = cam.p(np.array([[-7, y, 0], [7, y, 0]])); dr.line([tuple(a[0]), tuple(a[1])], fill=(104, 80, 58), width=1)
    wall, _ = cam.p(np.array([(-7, -5, 0), (7, -5, 0), (7, -5, 5), (-7, -5, 5)]))
    dr.polygon([tuple(p) for p in wall], fill=(140, 116, 90))
    lw, _ = cam.p(np.array([(-7, -5, 0), (-7, 5, 0), (-7, 5, 5), (-7, -5, 5)]))
    dr.polygon([tuple(p) for p in lw], fill=(128, 104, 80))
    # bedstead (corner, pays off in sc07)
    bx = np.array([(-6.8, 3.4, 0), (-4.8, 3.4, 0), (-4.8, 4.8, 0), (-6.8, 4.8, 0)], float)
    top = bx + [0, 0, 0.55]
    t2, _ = cam.p(top); f2, _ = cam.p(np.vstack([bx[:2], top[1::-1]]))
    dr.polygon([tuple(p) for p in f2], fill=(70, 42, 24)); dr.polygon([tuple(p) for p in t2], fill=(95, 60, 34))
    for x, y in ((-6.9, -2.0), (-6.9, 2.0), (-3.0, -4.95), (3.0, -4.95)):
        c, d = cam.p(np.array([x, y, 2.2])); r = 0.12 * cam.ppm(d)
        dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(255, 210, 120))


def draw_pillars(dr, cam, near):
    for x in (-6.2, 6.2):
        for y in (-3.0, 0.0, 3.0):
            if (y > 1.5) != near:
                continue
            a, d = cam.p(np.array([[x, y, 0], [x, y, 4.5]]))
            w = 0.4 * cam.ppm(d.mean())
            dr.line([tuple(a[0]), tuple(a[1])], fill=(176, 156, 126), width=max(2, int(w)))


def cap(dr, a, b, r, col):
    w = max(1, int(round(2 * r)))
    dr.line([tuple(a), tuple(b)], fill=col, width=w)
    rr = r * 0.95
    for p in (a, b):
        dr.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=col)


def draw_dancer(dr, cam, bones, idx, col, k):
    col = tuple(int(c * 255) for c in col); dark = tuple(int(c * 0.75) for c in col)
    P = lambda name, e=0: bones[idx[name], e]
    pr = lambda X: cam.p(np.asarray(X))
    for S in "RL":                                              # legs / feet under the skirt
        for b, r in ((f"thigh_fk.{S}", 0.06), (f"shin_fk.{S}", 0.045), (f"foot_fk.{S}", 0.035), (f"toe_fk.{S}", 0.03)):
            (a, bb), d = pr([P(b, 0), P(b, 1)])
            cap(dr, a, bb, r * k * cam.ppm(d.mean()), SKIN if b.startswith(("foot", "toe")) else dark)
    tor = P("torso"); waist = tor + [0, 0, 0.06 * k]; hem = np.array([tor[0], tor[1], 0.07 * k])
    (w2, h2), d = pr([waist, hem]); s = cam.ppm(d.mean())
    rw, rh = 0.15 * k * s, 0.40 * k * s
    dr.polygon([(w2[0] - rw, w2[1]), (w2[0] + rw, w2[1]), (h2[0] + rh, h2[1]), (h2[0] - rh, h2[1])], fill=col,
               outline=dark)
    sh = (P("upper_arm_fk.L") + P("upper_arm_fk.R")) / 2
    (a, b), d = pr([waist, sh]); cap(dr, a, b, 0.14 * k * cam.ppm(d.mean()), col)
    (a, b), d = pr([P("neck"), P("head")]); cap(dr, a, b, 0.04 * k * cam.ppm(d.mean()), SKIN)
    hc = P("head") + (P("head", 1) - P("head")) * 0.35
    c, d = pr(hc); r = 0.105 * k * cam.ppm(d)
    dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=SKIN, outline=(60, 40, 30))
    for S in "LR":
        for b, r, cc in ((f"upper_arm_fk.{S}", 0.04, col), (f"forearm_fk.{S}", 0.03, SKIN), (f"hand_fk.{S}", 0.022, SKIN)):
            (a, bb), d = pr([P(b, 0), P(b, 1)]); cap(dr, a, bb, r * k * cam.ppm(d.mean()), cc)
        for fn in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
            for j in ("01", "02", "03"):
                b = f"{fn}.{j}.{S}"
                (a, bb), d = pr([P(b, 0), P(b, 1)])
                dr.line([tuple(a), tuple(bb)], fill=(120, 80, 55), width=max(1, int(0.012 * k * cam.ppm(d.mean()))))


def overlay(dr, t, fonts):
    cyc = int(t // CYCLE) + 1; cnt = int((t % CYCLE) // COUNT) + 1
    sec = next(n for a, b, n in SECTIONS if a <= t < b)
    dbl = 40.0 <= t < 70.0
    dr.rectangle([0, 0, W, 26], fill=(0, 0, 0))
    dr.text((8, 4), f"t {t:5.2f}s   f {int(round(t * 24)) + 1:4d}   cycle {cyc:2d}/15   count {cnt}", fill=(255, 255, 255),
            font=fonts[0])
    dr.text((W - 8, 4), sec + ("  x2" if dbl else ""), fill=(255, 220, 120), font=fonts[0], anchor="ra")
    # count dots; the sam (count 1) is red; the current count is lit; flashes at the count boundary
    ph = (t % COUNT) / COUNT
    for i in range(8):
        x = W / 2 - 4 * 22 + i * 22 + 11; y = H - 16; on = i + 1 == cnt
        r = 7 if on and ph < 0.25 else 5
        c = ((255, 70, 60) if i == 0 else (255, 230, 140)) if on else (90, 90, 90)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=c)
    dr.text((8, H - 24), "Brihannala's Lesson - blocking (proxy)", fill=(230, 230, 230), font=fonts[1])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/mnt/project-files/choreography/blend/dance")
    ap.add_argument("--out", default="/mnt/project-files/choreography/previews/dance/brihannala_lesson_blocking_playblast.mp4")
    ap.add_argument("--audio", default="/mnt/project-files/choreography/audio/score/dance_temp.wav")
    ap.add_argument("--stills", default="", help="comma list of frames to also save as PNG")
    a = ap.parse_args(argv)
    data = np.load(pathlib.Path(a.data) / "playblast_data.npz")
    meta = json.loads((pathlib.Path(a.data) / "playblast_meta.json").read_text())
    names = meta["dancers"]; frames = data["frames"]; lens = float(data["lens"][0])
    idx = {n: {b: i for i, b in enumerate(meta["bones"][n])} for n in names}
    out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    silent = out.with_name(out.stem + "_silent.mp4")
    ff = subprocess.Popen(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
                           "-preset", "veryfast", str(silent)], stdin=subprocess.PIPE)
    fonts = (font(14), font(11))
    stills = {int(s) for s in a.stills.split(",") if s}
    for i, f in enumerate(frames):
        cam = Cam(data["camera"][i], lens)
        im = Image.new("RGB", (W, H), (40, 30, 24)); dr = ImageDraw.Draw(im)
        draw_hall(dr, cam); draw_pillars(dr, cam, near=False)
        order = sorted(names, key=lambda n: -cam.p(data[n][i, idx[n]["torso"], 0])[1])
        for n in order:
            draw_dancer(dr, cam, data[n][i], idx[n], meta["colour"][n], meta["height"][n] / 1.835)
        draw_pillars(dr, cam, near=True)
        overlay(dr, (f - 1) / 24.0, fonts)
        if int(f) in stills:
            im.save(out.with_name(f"playblast_f{int(f):04d}.png"))
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    wav = pathlib.Path(a.audio)
    if wav.exists():
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", "75", str(out)], check=True)
        silent.unlink()
        print("muxed with", wav)
    else:
        silent.rename(out)
        print("no temp audio found: silent MP4")
    print(out)


if __name__ == "__main__":
    main()
