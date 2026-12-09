#!/usr/bin/env python3
"""FX layout pass for the teaser "The Anjalika": every effect of the 22 shot cards placed in its shot's layout camera.

Each effect is anchored to a WORLD point of the layout scene (studio/tools/layout_blender.py) and projected through
that shot's camera (layout/cameras.json), so the same recipe lines up again when the shot is re-rendered from the same
camera with the real rigs. The plate here is the layout still, held for the shot's length, so this is a timing and
placement draft, not a final.

  python studio/fx/teaser_fx.py OUT_DIR [--only A06,A12] [--size 960x540]

Writes OUT_DIR/teaser_fx_layout.mp4 (all shots cut to the frozen card lengths, about 90 s), fx_contact.jpg and
fx_tracks.json (the screen position of every anchor per shot, for the compositor or for sai's hand-drawn S-shot FX).
Free, CPU only, no model call.
"""
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fxlib as fx  # noqa: E402
from camproj import Cam  # noqa: E402
import fx_reel  # noqa: E402

EP = HERE.parent / "episodes" / "ep01_arjuna_vs_karna"
FPS = fx.FPS
RED = {"core": fx.hexc("#FFD9C8"), "rim": fx.hexc("#C21E12"), "ink": fx.hexc("#120404"), "paper": fx.hexc("#E0301E"), "energy": fx.hexc("#7A0E08")}
SERPENT = {"core": fx.hexc("#F0FFC0"), "rim": fx.hexc("#7CFF6A"), "ink": fx.hexc("#061206"), "paper": fx.hexc("#F0FFC0"), "energy": fx.hexc("#7CFF6A")}

# ---------------------------------------------------------------- world anchors (same numbers as layout_blender.py)
FAR, NEAR, SINK = 12.0, 6.5, 0.45
SUN = np.array([200.0, 300.0, 58.0])
SUN /= np.linalg.norm(SUN)
V = np.array
ARJ = V([-FAR - 0.35, 0, 1.07])                  # Arjuna's warrior spot, acts I-II
KAR = V([FAR + 0.35, 0, 1.07])
ARJ_N = V([-NEAR - 0.35, 0, 1.07 - SINK])        # acts III-IV, chariot sunk
KAR_N = V([NEAR + 0.35, 0, 1.07 - SINK])
KRI_N = V([-NEAR + 1.0, 0, 0.85 - SINK])         # Krishna, the driver
HEAD = V([0, 0, 1.62])
SUN_FAR = SUN * 600


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


class Shot:
    """per-shot context handed to a recipe"""

    def __init__(self, sid, card, cam, plate, w, h):
        self.sid, self.card, self.cam, self.plate, self.w, self.h = sid, card, cam, plate, w, h
        self.n = int(card["dur"] * FPS)
        self.tracks = {}

    def uv(self, name, p):
        q = self.cam.uv(p)
        if q is not None:
            self.tracks[name] = [round(q[0], 4), round(q[1], 4)]
        return q

    def size(self, p, metres):
        return self.cam.size_at(p, metres)


# ---------------------------------------------------------------- recipes: f(shot, t, layer, plate) -> plate
def r_A01(s, t, L, plate):
    return fx_reel.a01_frame(t, s.w, s.h)


def r_A02(s, t, L, plate):
    for i, x in enumerate((-6, -2, 2, 6)):
        fx.dust_burst(L, t, s.uv(f"dust{i}", V([x, -3, 0.2])), start=-10 + i * 18, dur=80, size=0.10, puffs=6, seed=i,
                      ground=False, direction=0.0)
    return plate


def r_A04(s, t, L, plate):
    grip = s.uv("bow_grip", ARJ + V([0.75, -0.1, 1.45]))
    tip = s.uv("bow_tip", ARJ + V([0.8, -0.1, 2.35]))
    u = ease(t / (3 * FPS))
    c = (grip[0] + (tip[0] - grip[0]) * u, grip[1] + (tip[1] - grip[1]) * u)     # static crawls grip -> tip
    fx.lightning_wrap(L, t, c, 0.1, fx.ARJUNA, n=7, seed=4)
    fx.lightning_wrap(L, t, grip, 0.05, fx.ARJUNA, n=2, seed=5, intensity=0.6)
    return plate


def r_A05(s, t, L, plate):
    wheel = s.uv("wheel", V([-FAR + 1.15, -1.14, 0.3]))
    for i in range(4):
        fx.dust_burst(L, t, (wheel[0] + 0.05 * i, wheel[1] + 0.02), start=20 + i * 10, dur=40, size=0.35, puffs=9, seed=10 + i)
    return plate


def r_A06(s, t, L, plate):
    R = 24                                                     # release frame
    hand = KAR + V([0.06, 0.14, 1.56])
    h = s.uv("draw_hand", hand)
    if t < R:
        fx.sun_fire(L, t, h, 0.03 + 0.02 * t / R, fx.KARNA, direction=0.0, length=1.6, seed=6, intensity=0.4 + 0.6 * t / R)
        return plate
    if t in (R, R + 1):
        return fx.impact_card(plate, t - R, fx.KARNA)
    for i, a in enumerate((-3, -2, -1, 0, 1, 2, 3)):
        end = (h[0] - 1.3, h[1] - 0.12 * a - 0.15)
        fx.arrow_streak(L, t, h, end, 14, fx.KARNA, start=R + 2 + abs(a), trail=0.45, seed=i)
    fx.shockwave(L, t, h, start=R + 2, dur=12, radius=0.5, astra=fx.KARNA, squash=1.0)
    return fx.flash(plate, max(0.0, 1 - (t - R - 2) / 4), fx.KARNA) if t < R + 6 else plate


def r_A07(s, t, L, plate):
    hits = [V([x, 0, 3.0 + 0.2 * math.sin(x)]) for x in (-9.4, -8.8, -8.2, -7.6, -7.0, -6.4)]
    for i, p in enumerate(hits):
        q = s.uv(f"hit{i}", p)
        T = 10 + i * 13
        fx.arrow_streak(L, t, (q[0] - 0.35, q[1] + 0.03), q, 8, fx.ARJUNA, start=T - 8, trail=0.6, seed=i)
        fx.arrow_streak(L, t, (q[0] + 0.45, q[1] - 0.02), q, 8, fx.KARNA, start=T - 8, trail=0.6, seed=20 + i)
        fx.shockwave(L, t, q, start=T, dur=6, radius=0.07, astra=fx.ARJUNA if i % 2 else fx.KARNA, squash=1.0, spikes=8, seed=i)
    last = 10 + 5 * 13
    if t in (last, last + 1):
        return fx.impact_card(plate, 1 if t == last else 0, fx.ARJUNA)
    return plate


def r_A08(s, t, L, plate):
    u = t / s.n
    k = int(6 + 34 * u)
    rnd = np.random.default_rng(8)
    for i in range(40):
        y0, y1 = rnd.uniform(0.05, 0.95), rnd.uniform(0.05, 0.95)
        st = int(rnd.uniform(-10, s.n))
        if i < k:
            left = i % 2 == 0
            fx.arrow_streak(L, t, (-0.05 if left else 1.05, y0), (1.05 if left else -0.05, y1), 16, fx.ARJUNA if left else fx.KARNA,
                            start=st % 20 + (st // 20) * 20 - 10, trail=0.3, seed=i, head=False, hairlines=1, width=0.003)
    dusk = np.array([0.16, 0.22, 0.36], np.float32)
    return plate * (1 - 0.6 * ease(u)) + dusk * 0.6 * ease(u) * plate.mean(-1, keepdims=True) * 2


def r_A09(s, t, L, plate):
    fx._embers(L, t, (0.5, 0.75), 0.4, -math.pi / 2, fx.KARNA, 9, 0.8)
    return plate


def r_A10(s, t, L, plate):
    eye = s.uv("serpent_eye", KAR + V([0.16 + 0.02 - 0.03, 0.10 - 0.03, 1.74 + 0.30 + 0.08]))
    if t >= 2 * FPS:
        u = ease((t - 2 * FPS) / 8)
        fx.sacred_ring(L, t, eye, 0.03, SERPENT, petals=6, start=2 * FPS, dur=24, intensity=u * 0.6)
        m = np.zeros((s.h, s.w), np.float32)
        x, y = int(eye[0] * s.w), int(eye[1] * s.h)
        m[max(0, y - 3):y + 3, max(0, x - 3):x + 3] = u
        L.astra_glow(m, SERPENT, scale=0.6, strength=1.5)
    return plate


def r_A11(s, t, L, plate):
    for i in range(12):
        x0 = 0.15 + 0.07 * i
        fx.arrow_streak(L, t, (x0 + 0.25, -0.1), (x0 - 0.1, 0.55 + 0.03 * (i % 3)), 10, fx.KARNA, start=(i * 7) % 80, trail=0.6, seed=i,
                        head=False, width=0.006)
    hand = s.uv("draw_hand", KAR + V([0.06, 0.14, 1.56]))
    if hand and 0 <= hand[0] <= 1:
        fx.sun_fire(L, t, hand, 0.04, fx.KARNA, direction=-math.pi / 2, seed=11, intensity=min(1.0, t / 48))
    return plate


def r_A12(s, t, L, plate):
    start = s.uv("snake_start", KAR + V([-0.8, 0, 1.6]))
    end = (-0.1, 0.40)
    fx.arrow_streak(L, t, start, end, 3 * FPS, fx.KARNA, start=4, trail=1.2, width=0.009, seed=12)
    u = ease((t - 4) / (3 * FPS))
    x = start[0] + (end[0] - start[0]) * min(1.0, u)
    y = start[1] + (end[1] - start[1]) * min(1.0, u)
    fx.sun_fire(L, t, (x, y), 0.035, fx.KARNA, direction=0.0, length=2.5, seed=13)
    yy = np.linspace(0, 1, s.h, dtype=np.float32)[:, None, None]
    sky = (yy < 0.62).astype(np.float32)
    return plate * (1 - 0.45 * u * sky)


def r_A13(s, t, L, plate):
    if t < 2:
        return 1 - plate                                       # negative-flash cut
    foot = KRI_N + V([0, 0, -0.4])
    f = s.uv("krishna_foot", foot)
    if t in (26, 27):
        return fx.impact_card(plate, 0, {**fx.KARNA, "energy": fx.hexc("#FFE7A0")})
    fx.shockwave(L, t, f, start=28, dur=14, radius=0.9, astra=fx.KARNA, squash=0.3, seed=13)
    fx.shockwave(L, t, f, start=32, dur=14, radius=0.7, astra=fx.KARNA, squash=0.3, seed=14)
    fx.dust_burst(L, t, (f[0], f[1] + 0.08), start=30, dur=50, size=0.45, puffs=16, seed=13)
    return plate


def r_A14(s, t, L, plate):
    crown = s.uv("crown", ARJ_N + V([-0.1, 0.05, 2.1]))
    fx.arrow_streak(L, t, (1.1, crown[1] - 0.04), crown, 6, fx.KARNA, start=0, trail=0.8, width=0.008, seed=14)
    fx.sun_fire(L, t, crown, 0.04, fx.KARNA, direction=0.0, seed=14, intensity=1.0 if t < 8 else max(0.0, 1 - (t - 8) / 30))
    if t in (6, 7):
        return fx.impact_card(plate, t - 6, fx.KARNA)
    fx.shockwave(L, t, crown, start=8, dur=10, radius=0.25, astra=fx.KARNA, squash=1.0, seed=14)
    fx.dust_burst(L, t, (crown[0] - 0.25, 0.92), start=74, dur=22, size=0.15, puffs=8, seed=15)
    return plate


def r_A15(s, t, L, plate):
    sh = s.uv("shoulder", ARJ_N + V([0.15, -0.1, 1.45]))
    if t >= 48:
        fx.lightning_wrap(L, t, sh, 0.06, fx.ARJUNA, n=3, seed=15, intensity=0.8 if (t // 4) % 2 else 0.4)
    return plate


def r_A16(s, t, L, plate):
    wheel = s.uv("sunk_wheel", KAR_N + V([1.15, -1.14, 0.0]))
    for i in range(3):
        fx.dust_burst(L, t, (wheel[0] - 0.1 + 0.1 * i, wheel[1] + 0.05), start=48 + i * 8, dur=60, size=0.3, puffs=10, seed=16 + i)
    return plate


def r_A17(s, t, L, plate):
    if 48 <= t < 60:                                         # 12-frame red silhouette insert (placeholder)
        return fx.impact_card(plate, 2, RED)
    return plate


def r_A18(s, t, L, plate):
    pole = s.uv("banner_pole", KAR_N + V([-1.2, -0.5, 4.6]))
    fx.arrow_streak(L, t, (-0.1, pole[1] + 0.1), pole, 6, fx.ARJUNA, start=4, trail=0.8, width=0.006, seed=18)
    if 10 <= t < 16:                                          # selective colour: grey except the gold banner
        g = plate @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        r, gg, b = plate[..., 0], plate[..., 1], plate[..., 2]
        gold = ((r > gg) & (gg > b) & (r - b > 0.25))[..., None]
        plate = np.where(gold, plate, g[..., None] * 0.9)
    if t >= 10:
        fx.shockwave(L, t, pole, start=10, dur=8, radius=0.12, astra=fx.ARJUNA, squash=1.0, spikes=10, seed=18)
    return plate


def r_A19(s, t, L, plate):
    tip = s.uv("arrowhead", ARJ_N + V([0.7, 0.1, 1.46]))
    for k in range(0, 72, 12):
        fx.shockwave(L, t, tip, start=k, dur=16, radius=0.55, astra=fx.ARJUNA, squash=1.0, spikes=0, seed=k)
    fx.lightning_wrap(L, t, tip, 0.08, fx.ARJUNA, n=4, seed=19)
    if t >= 72:
        fx.sacred_ring(L, t, tip, 0.12, fx.ARJUNA, petals=12, start=72, dur=24)
        m = np.zeros((s.h, s.w), np.float32)
        x, y = int(tip[0] * s.w), int(tip[1] * s.h)
        m[max(0, y - 5):y + 5, max(0, x - 5):x + 5] = 1
        L.astra_glow(m, fx.ARJUNA, scale=2.0, strength=2.0)
    return plate


def r_A20(s, t, L, plate):
    if t < 5:
        return fx.impact_card(plate, t % 3, [fx.ARJUNA, fx.KARNA, fx.ARJUNA][min(t, 4) % 3])
    sun = s.uv("sun", SUN_FAR)
    u = ease((t - 5) / 50)
    yy, xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32)
    r = np.hypot(xx - sun[0] * s.w, yy - sun[1] * s.h) / s.h
    disc = (r < 0.1).astype(np.float32)[..., None]
    plate = plate * (1 - 0.55 * u * (1 - disc))
    return plate * (1 - disc * u) + disc * u * fx.hexc("#5A0E08")


def r_A21(s, t, L, plate):
    sun = s.uv("sun", SUN_FAR)
    base = s.uv("column_base", KAR_N + V([0, 0, -0.9]))
    u = ease(t / s.n)
    fx.sacred_ring(L, t, sun, 0.12, fx.KARNA, petals=16, start=24, dur=48, intensity=u)
    m = np.zeros((s.h, s.w), np.float32)
    x, y = int(sun[0] * s.w), int(sun[1] * s.h)
    m[max(0, y - 12):y + 12, max(0, x - 12):x + 12] = u
    L.astra_glow(m, fx.KARNA, scale=3.0, strength=1.5)
    ux = base[0] + (sun[0] - base[0]) * 0.5
    fx._embers(L, t, ((base[0] + sun[0]) / 2, (base[1] + sun[1]) / 2), 0.3, -math.pi / 2, fx.KARNA, 21, 0.7)
    return plate


RECIPES = {k[2:]: v for k, v in globals().items() if k.startswith("r_A")}
PUSH = {"A02": 0.08, "A03": 0.06, "A19": 0.12, "A21": -0.05}      # slow push-ins from the cards (scale over the shot)


def push(img, amount, u):
    if not amount:
        return img
    h, w = img.shape[:2]
    z = 1 + abs(amount) * (u if amount > 0 else 1 - u)
    cw, ch = int(w / z), int(h / z)
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255


def main():
    args = sys.argv[1:]
    w, h = 960, 540
    only = None
    if "--size" in args:
        i = args.index("--size")
        w, h = map(int, args[i + 1].split("x"))
        del args[i:i + 2]
    if "--only" in args:
        i = args.index("--only")
        only = set(args[i + 1].split(","))
        del args[i:i + 2]
    out = pathlib.Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    mp4, sheet_p, tracks_p = out / "teaser_fx_layout.mp4", out / "fx_contact.jpg", out / "fx_tracks.json"
    for p in (mp4, sheet_p, tracks_p):
        if p.exists():
            raise SystemExit(f"exists, not overwriting: {p}")
    cards = json.loads((EP / "shots.json").read_text())["shots"]
    cams = json.loads((EP / "layout" / "cameras.json").read_text())["shots"]
    p = fx_reel.writer(mp4, w, h)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(12, h // 32))
    except OSError:
        font = ImageFont.load_default()
    tracks, thumbs = {}, []
    for card in cards:
        sid = card["id"]
        if only and sid not in only:
            continue
        cj = cams[sid]["cameras"][0]
        still = Image.open(EP / "layout" / f"{sid}.jpg").convert("RGB").resize((w, h), Image.LANCZOS)
        plate0 = np.asarray(still, np.float32) / 255
        s = Shot(sid, card, Cam.from_json(cj), plate0, w, h)
        rec = RECIPES.get(sid)
        mid = None
        for t in range(s.n):
            L = fx.Layer(w, h)
            img = rec(s, t, L, plate0.copy()) if rec else plate0
            img = L.over(img) if rec else img
            img = push(img, PUSH.get(sid, 0), t / s.n)
            im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
            d = ImageDraw.Draw(im)
            d.text((12, h - h // 18), f"{sid}  {card['grade']}  {t / FPS:4.1f}s", fill=(0, 0, 0), font=font)
            d.text((11, h - h // 18 - 1), f"{sid}  {card['grade']}  {t / FPS:4.1f}s", fill=(240, 232, 214), font=font)
            p.stdin.write(im.tobytes())
            if mid is None and t >= {"A06": 30, "A07": 76, "A13": 32, "A14": 10, "A20": 40, "A01": 80}.get(sid, s.n // 2):
                mid = im
        thumbs.append(mid)
        tracks[sid] = dict(camera=cj, anchors=s.tracks, recipe=bool(rec))
        print("  ", sid, "fx" if rec else "hold", flush=True)
    p.stdin.close()
    p.wait()
    tracks_p.write_text(json.dumps(dict(note="anchors: 0..1 screen positions (x right, y down) on the layout camera's first frame",
                                        shots=tracks), indent=1))
    tw, th, cols = w // 3, h // 3, 6
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 12, 10))
    for i, im in enumerate(thumbs):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    sheet.save(sheet_p, quality=88)
    for q in (mp4, sheet_p, tracks_p):
        print("wrote", q)


if __name__ == "__main__":
    main()
