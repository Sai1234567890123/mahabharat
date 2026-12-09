#!/usr/bin/env python3
"""Render the FX library test reel and a full FX draft of teaser shot A01. Free, CPU only, no model call.

  python studio/fx/fx_reel.py OUT_DIR [--size 960x540] [--png]

Writes into OUT_DIR (refuses to overwrite an existing file):
  fx_library_reel.mp4    each effect for about 2 s over a neutral dusk plate, labelled
  A01_fx_draft.mp4       shot A01 "the clash" (4 s): two arrowheads tremble, touch, impact cards, snap zoom out, rings
  fx_contact.jpg         one frame of each effect plus 4 frames of A01
  png/<effect>/0000.png  (with --png) straight-alpha RGBA sequences of each effect, ready to lay over a render
"""
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fxlib as fx  # noqa: E402

FPS = fx.FPS


def dusk_plate(w, h, seed=3):
    """neutral test plate: dark smoky battlefield at dusk (not a look; just something to see glow and ink against)"""
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    sky = np.array([0.10, 0.07, 0.09], np.float32) * (1 - y) + np.array([0.30, 0.17, 0.10], np.float32) * y
    a = np.repeat(sky[:, None, :], w, 1).reshape(h, w, 3) if sky.ndim == 2 else sky
    a = np.broadcast_to(sky[:, None, :] if sky.ndim == 2 else sky, (h, w, 3)).copy()
    rng = np.random.default_rng(seed)
    n = rng.random((h // 16 + 2, w // 16 + 2)).astype(np.float32)
    smoke = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a = a * (0.8 + 0.35 * smoke[..., None])
    ground = (np.linspace(0, 1, h)[:, None] > 0.72)[..., None]
    a = np.where(ground, a * np.array([0.55, 0.42, 0.36], np.float32), a)
    return np.clip(a, 0, 1)


def label(img, text):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(12, img.height // 30))
    except OSError:
        font = ImageFont.load_default()
    d.text((img.width * 0.03 + 1, img.height * 0.04 + 1), text, fill=(0, 0, 0), font=font)
    d.text((img.width * 0.03, img.height * 0.04), text, fill=(240, 232, 214), font=font)
    return img


# ------------------------------------------------------------------ effect demos: name, frames, fn(lay, t)
DEMOS = [
    ("arrow streak (Karna)", 48, lambda L, t: [fx.arrow_streak(L, t, (0.05, 0.62), (0.95, 0.38), 14, fx.KARNA, start=s, seed=s)
                                              for s in (0, 8, 16, 24, 32)]),
    ("arrow streak (Arjuna)", 48, lambda L, t: [fx.arrow_streak(L, t, (0.95, 0.55), (0.05, 0.42), 12, fx.ARJUNA, start=s, seed=s)
                                               for s in (0, 6, 12, 18, 24, 30)]),
    ("sun-fire", 48, lambda L, t: fx.sun_fire(L, t, (0.5, 0.6), 0.1, fx.KARNA, seed=1)),
    ("lightning", 48, lambda L, t: (fx.lightning(L, t, (0.18, 0.1), (0.62, 0.78), fx.ARJUNA, seed=2),
                                    fx.lightning_wrap(L, t, (0.78, 0.5), 0.09, fx.ARJUNA, seed=4))),
    ("shockwave ring", 36, lambda L, t: (fx.shockwave(L, t, (0.5, 0.7), start=2, dur=14, radius=0.55, astra=fx.KARNA),
                                         fx.shockwave(L, t, (0.5, 0.45), start=18, dur=14, radius=0.45, squash=1.0, astra=fx.ARJUNA))),
    ("dust burst", 40, lambda L, t: fx.dust_burst(L, t, (0.5, 0.82), start=2, dur=34, size=0.3, seed=5)),
    ("sacred ring", 48, lambda L, t: fx.sacred_ring(L, t, (0.5, 0.48), 0.26, fx.KARNA, start=0, dur=48)),
]


def render_demo(name, n, fn, w, h, plate):
    frames = []
    for t in range(n):
        L = fx.Layer(w, h)
        fn(L, t)
        frames.append((L, label(Image.fromarray((L.over(plate) * 255 + 0.5).astype(np.uint8)), name)))
    return frames


def impact_demo(w, h, plate):
    """impact cards on a fake silhouette plate: 3 Karna cards, a flash tail, then 3 Arjuna cards"""
    sil = np.full_like(plate, 0.42)                  # mid-grey sky so all three value bands show
    yy, xx = np.mgrid[0:h, 0:w]
    body = ((xx - w * 0.5) / (w * 0.07)) ** 2 + ((yy - h * 0.55) / (h * 0.3)) ** 2 < 1
    sil[body] = 0.05
    sun = ((xx - w * 0.7) ** 2 + (yy - h * 0.3) ** 2) < (h * 0.12) ** 2
    sil[sun] = 0.95
    out = []
    seq = [("K", 0), ("K", 1), ("K", 2), ("F", 0), ("F", 1), ("F", 2), ("A", 0), ("A", 1), ("A", 2), ("F", 3), ("F", 4), ("F", 5)]
    for kind, k in seq:
        for _ in range(2):
            if kind == "F":
                a = fx.flash(sil, 1 - (k % 3) / 3)
            else:
                a = fx.impact_card(sil, k, fx.KARNA if kind == "K" else fx.ARJUNA)
            out.append((None, label(Image.fromarray((a * 255 + 0.5).astype(np.uint8)), "impact cards (Karna, then Arjuna)")))
    return out


# ------------------------------------------------------------------ shot A01
def arrowhead(L, tip, direction, length, color, edge):
    """a steel or gold arrowhead silhouette pointing along direction (pixel units on the Layer)"""
    d = np.array([math.cos(direction), math.sin(direction)])
    n = np.array([-d[1], d[0]])
    T = np.array(L.px(tip))
    pts = [T, T - d * length + n * length * 0.28, T - d * length * 0.78, T - d * length - n * length * 0.28]

    def fn(dr, s):
        dr.polygon([tuple(p * s) for p in pts], fill=255)
        dr.line([tuple((T - d * length * 0.78) * s), tuple((T - d * length * 3.2) * s)], fill=255, width=max(1, int(length * 0.09 * s)))

    L.paint(fn, color)

    def hi(dr, s):
        dr.line([tuple(T * s), tuple((T - d * length * 0.8) * s)], fill=255, width=max(1, int(length * 0.04 * s)))

    L.paint(hi, edge, alpha=0.8)


def a01_frame(t, w, h):
    """A01 (4 s = 96 frames): 0-2 s tremble a hair apart, sparks; 2-3 s they touch, 2 white impact frames;
    3-4 s snap zoom out over 6 frames, the burst becomes blue and orange rings."""
    black = np.zeros((h, w, 3), np.float32)
    TOUCH = 48
    L = fx.Layer(w, h)
    # zoom: 1 until the snap at 72, then out to 0.35 in 6 frames
    z = 1.0 if t < 72 else 1 - 0.65 * fx.ease_out((t - 72) / 6)
    c = (0.5, 0.5)
    if t < TOUCH:
        gap = 0.018 + 0.004 * math.sin(t * 1.7)
        trem = 0.0025 * math.sin(t * 9.1)
    elif t < TOUCH + 24:
        gap, trem = 0.0, 0.004 * math.sin(t * 13)
    else:
        gap, trem = 0.0, 0.0
    size = h * 0.26 * z
    left_tip = (c[0] - gap * z, c[1] + trem)
    right_tip = (c[0] + gap * z, c[1] - trem)
    if t < TOUCH + 24:
        arrowhead(L, left_tip, 0.0, size, fx.hexc("#9AA6B4"), fx.hexc("#E6F0FF"))
        arrowhead(L, right_tip, math.pi, size, fx.hexc("#C8922A"), fx.hexc("#FFE7A0"))
        fx.lightning_wrap(L, t, (left_tip[0] - 0.09 * z, left_tip[1]), 0.09 * z, fx.ARJUNA, n=6, seed=11)
        fx.lightning(L, t, (0.0, 0.5 + 0.02 * math.sin(t)), (left_tip[0] - 0.14 * z, left_tip[1]), fx.ARJUNA, width=0.005, branches=2, seed=12,
                     intensity=0.8)
        fx.sun_fire(L, t, (right_tip[0] + 0.1 * z, right_tip[1]), 0.07 * z, fx.KARNA, direction=0.0, length=2.6, seed=13)
        if t >= TOUCH - 6:       # sparks at the meeting point
            fx.lightning_wrap(L, t, c, 0.03, fx.ARJUNA, n=3, seed=t // 2)
        img = L.over(black)
        if TOUCH <= t < TOUCH + 2:                       # the 2-frame white impact
            img = np.ones_like(img) * fx.hexc("#FFFDF6")
        elif TOUCH + 2 <= t < TOUCH + 5:
            img = fx.flash(img, 1 - (t - TOUCH - 2) / 3, fx.KARNA)
        return img
    # after the burst: rings open, sparks fly, then the snap zoom out shrinks it all
    rt = t - (TOUCH + 24)
    fx.shockwave(L, rt, c, start=0, dur=20, radius=0.75 * z, astra=fx.ARJUNA, squash=1.0, seed=1)
    fx.shockwave(L, rt, c, start=3, dur=20, radius=0.6 * z, astra=fx.KARNA, squash=1.0, seed=2)
    fx.sacred_ring(L, rt, c, 0.18 * z, fx.KARNA, petals=12, start=0, dur=12, intensity=max(0.0, 1 - rt / 24))
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.3
        fx.arrow_streak(L, rt, c, (0.5 + math.cos(a) * 0.6 * z * h / w, 0.5 + math.sin(a) * 0.6 * z), 10,
                        fx.ARJUNA if i % 2 else fx.KARNA, start=i % 3, trail=0.5, head=False, seed=i, hairlines=1)
    return L.over(black)


# ------------------------------------------------------------------ output
def writer(path, w, h):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)],
                            stdin=subprocess.PIPE)


def main():
    args = sys.argv[1:]
    w, h = 960, 540
    png = "--png" in args
    if png:
        args.remove("--png")
    if "--size" in args:
        i = args.index("--size")
        w, h = map(int, args[i + 1].split("x"))
        del args[i:i + 2]
    out = pathlib.Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    targets = [out / "fx_library_reel.mp4", out / "A01_fx_draft.mp4", out / "fx_contact.jpg"]
    for p in targets:
        if p.exists():
            raise SystemExit(f"exists, not overwriting: {p}")
    plate = dusk_plate(w, h)
    contact = []

    p = writer(targets[0], w, h)
    for name, n, fn in DEMOS:
        frames = render_demo(name, n, fn, w, h, plate)
        contact.append(frames[n * 2 // 3 if "streak" not in name else n // 3][1])
        if png:
            d = out / "png" / name.split(" (")[0].replace(" ", "_").replace("-", "_") / (name.split("(")[-1].rstrip(")").lower() if "(" in name else "")
            d.mkdir(parents=True, exist_ok=True)
            for t, (L, _) in enumerate(frames):
                Image.fromarray(L.rgba()).save(d / f"{t:04d}.png")
        for _, im in frames:
            p.stdin.write(im.tobytes())
        print("  reel:", name, flush=True)
    frames = impact_demo(w, h, plate)
    contact.append(frames[0][1])
    contact.append(frames[12][1])
    for _, im in frames:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()

    p = writer(targets[1], w, h)
    a01_picks = {20, 49, 60, 80}
    for t in range(96):
        img = Image.fromarray((np.clip(a01_frame(t, w, h), 0, 1) * 255 + 0.5).astype(np.uint8))
        p.stdin.write(img.tobytes())
        if t in a01_picks:
            contact.append(label(img.copy(), f"A01 frame {t}"))
    p.stdin.close()
    p.wait()
    print("  A01 done", flush=True)

    tw, th = w // 2, h // 2
    cols = 4
    rows = math.ceil(len(contact) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 12, 10))
    for i, im in enumerate(contact):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    sheet.save(targets[2], quality=90)
    for p in targets:
        print("wrote", p)


if __name__ == "__main__":
    main()
