"""75-second YouTube trailer layout cut (scratch v1).

Builds every shot as its own clip in shots/, a synthesized scratch score (music.wav),
the VO stem (vo.wav), the mixed master trailer_75s_v1.mp4, a contact sheet and timeline.json
(which make_vse.py turns into a Blender 5.3 VSE edit).

Sources are our own assets only: NB3 keyframes A01-A22, c1 character concepts, A06/A16 render clips.
No third-party footage or music. Study rules applied are noted per shot (YT = YouTube study demo id,
CON = Instagram concept id from studio/refs/library/03_concepts.csv).
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))  # repo root (scratch/mahabharat)
EP = os.path.join(M, "studio", "episodes", "ep01_arjuna_vs_karna")
KF = os.path.join(EP, "keyframes_nb3", "best")
CAST = os.path.join(M, "studio", "cast")
REN = os.path.join(EP, "renders")
W, H, FPS = 1920, 1080, 24
BAR = 138  # 2.39:1 letterbox
FONT = r"C:\Windows\Fonts\palab.ttf"
FONT2 = r"C:\Windows\Fonts\pala.ttf"
SR = 48000
T = 75.0

def kf(a): return os.path.join(KF, a + ".jpg")
def c1(n): return os.path.join(CAST, n, "model", "tripo_in", "c1_concept", n + "_c1_front.png")

# ---------------------------------------------------------------- timeline
# kind: still | char | video | title | black | vishva | impact
# r0/r1: crop rect (cx, cy, zoom) start/end, zoom 1 = full frame width
S = []
def add(t0, t1, kind, **k):
    S.append(dict(t0=t0, t1=t1, kind=kind, **k))

# 0:00-0:05 cold open hook (YT064 hook rules, YT002 four-part shape, YT109 scale cues, CON-0001)
add(0.0, 5.0, "still", src=kf("A02"), r0=(.5, .55, 1.0), r1=(.5, .55, 1.12), grade="dawn", fadein=0.8,
    note="Cold open: two chariots across the red ring at blood-orange dawn", refs="YT064 YT109 CON-0001")
# 0:05-0:08 title slam (YT143 edit-only text cards)
add(5.0, 8.0, "title", text="MAHABHARATA", sub="", flash=True, note="Title slam with embers", refs="YT143 CON-0124")
# 0:08-0:22 royal stakes, 2 s cuts (CON-0308/0385 elder close-ups, CON-0350 palace warmth vs war, CON-0121 dice->war)
for i, (n, g) in enumerate([("shakuni", "sabha"), ("duryodhana", "sabha"), ("draupadi", "fire"),
                             ("kunti", "sabha"), ("dhritarashtra", "shadow")]):
    t0 = 8.0 + i * 2.0
    add(t0, t0 + 2.0, "char", src=c1(n), bg="sabha", grade=g, crop=0.46, note=f"Sabha stakes: {n}",
        refs="CON-0308 CON-0385 CON-0350 YT146", placeholder=True)
add(18.0, 22.0, "still", src=kf("A09"), r0=(.5, .5, 1.0), r1=(.5, .45, 1.1), grade="neutral",
    note="The rivals: Arjuna and Karna face each other", refs="YT064")
# 0:22-0:36 gathering storm, 1.6 s -> 0.8 s cuts, cut on drum hits (YT132 beats first)
g2 = [("char", "bhishma", 1.6), ("still", "A04", 1.4), ("still", "A05", 1.4), ("char", "bhima", 1.2),
      ("still", "A03", 1.4), ("char", "drona", 1.1), ("char", "yudhishthira", 1.0), ("still", "A13", 1.0),
      ("still", "A07", 0.9), ("still", "A15", 0.9), ("still", "A10", 0.9), ("still", "A11", 1.2)]
t = 22.0
for kind, n, d in g2:
    if kind == "char":
        add(t, t + d, "char", src=c1(n), bg="battle", grade="war", crop=0.42, note=f"Gathering: {n}",
            refs="CON-0233 YT132", placeholder=True)
    else:
        add(t, t + d, "still", src=kf(n), r0=(.5, .5, 1.05), r1=(.5, .48, 1.18), grade="war",
            note=f"Gathering: {n}", refs="CON-0233 YT132")
    t = round(t + d, 3)
# 0:36-0:52 war montage 0.6 -> 0.35 s (YT127 battle atmosphere, YT072 impacts on ones, CON-0219/0299, CON-0348/0371)
add(36.0, 37.2, "still", src=kf("A08"), r0=(.5, .5, 1.0), r1=(.5, .5, 1.25), grade="war", dust=True,
    note="Overhead: arrows blot out the sun", refs="CON-0299 YT127")
add(37.2, 38.0, "char", src=c1("abhimanyu"), bg="battle", grade="war", crop=0.42, dust=True,
    note="Abhimanyu charges (Chakravyuha slot)", refs="CON-0219 CON-0162", placeholder=True)
add(38.0, 39.6, "video", src=os.path.join(REN, "A06_look_web_v1_16x9.mp4"), ss=1.0, speed=1.0, grade="video",
    note="A06 render: Karna's seven-arrow fan", refs="YT132")
add(39.6, 40.3, "char", src=c1("ashvatthama"), bg="night", grade="night", crop=0.40, mani=True,
    note="Ashwatthama, glowing Mani in torchlight", refs="CON-0348 CON-0371 CON-0280", placeholder=True)
add(40.3, 41.0, "still", src=kf("A12"), r0=(.55, .4, 1.3), r1=(.6, .4, 1.5), grade="war", dust=True,
    note="Snake arrow splits the sky", refs="CON-0234")
add(41.0, 41.6, "char", src=c1("ghatotkacha"), bg="night", grade="blood", crop=0.40,
    note="Ghatotkacha under a blood-red night (concept only, no 3D model)", refs="CON-0239 CON-0330", placeholder=True)
mont = [("A06", (.6, .45, 1.4)), ("A14", (.45, .5, 1.3)), ("A01", (.5, .5, 1.2)), ("A17", (.5, .5, 1.2)),
        ("A18", (.5, .45, 1.2)), ("A03", (.42, .32, 1.8)), ("A04", (.62, .3, 1.8)), ("A11", (.4, .5, 1.4)),
        ("A07", (.55, .4, 1.5)), ("A13", (.4, .55, 1.4)), ("A12", (.5, .4, 1.6)), ("A19", (.5, .45, 1.6)),
        ("A06", (.45, .4, 1.7)), ("A01", (.5, .5, 1.6)), ("A05", (.5, .5, 1.5)), ("A03", (.5, .45, 1.4)),
        ("A04", (.5, .45, 1.4)), ("A12", (.7, .35, 2.0)), ("A01", (.5, .5, 2.2))]
t = 41.6
durs = np.linspace(0.6, 0.35, len(mont))
for (a, r), d in zip(mont, durs):
    d = float(round(d * 24) / 24)
    if t + d > 51.85: d = 51.85 - t
    if d <= 0.05: break
    add(round(t, 3), round(t + d, 3), "still", src=kf(a), r0=r, r1=(r[0], r[1], r[2] * 1.06), grade="war",
        dust=True, shake=True, note=f"Montage {a}", refs="YT072 YT127")
    t = round(t + d, 3)
add(t, 52.0, "impact", src=kf("A01"), note="White impact frames into silence", refs="YT072")
# 0:52-0:54.5 the silence drop (YT132 speed ramp, YT002 blackout before reveal)
add(52.0, 53.3, "video", src=os.path.join(REN, "A16_draft_v2.mp4"), ss=1.0, speed=0.45, grade="silence",
    note="Silence: Karna's wheel sinks, slow motion", refs="YT132")
add(53.3, 54.5, "still", src=kf("A09"), r0=(.25, .45, 2.0), r1=(.25, .42, 2.15), grade="silence",
    note="Silence: Arjuna's eyes", refs="YT132")
# 0:54.5-1:08 cosmic drop and payoff (CON-0127/0251/0266 Vishvarupa staging, YT003 layered glow, CON-0234)
add(54.5, 58.5, "vishva", src=c1("krishna"), note="Vishvarupa placeholder: Krishna over cosmic rays",
    refs="CON-0127 CON-0251 CON-0266 YT003", placeholder=True)
add(58.5, 62.0, "still", src=kf("A19"), r0=(.5, .5, 1.0), r1=(.48, .45, 1.45), grade="neutral", rings=True,
    note="Arjuna draws the Anjalika", refs="CON-0374")
add(62.0, 62.25, "impact", src=kf("A20"), note="2-frame white/gold impact", refs="YT072")
add(62.25, 65.0, "still", src=kf("A20"), r0=(.5, .5, 1.1), r1=(.5, .48, 1.0), grade="eclipse",
    note="Karna's silhouette as the sun goes dark", refs="CON-0124 CON-0304")
add(65.0, 68.0, "still", src=kf("A21"), r0=(.5, .7, 1.2), r1=(.5, .4, 1.2), grade="neutral",
    note="Column of light enters the sun", refs="YT109")
# 1:08-1:15 hard outro and Ep 1 CTA
add(68.0, 68.6, "black", note="Black on final drum hit")
add(68.6, 72.6, "title", text="EPISODE 1", sub="THE SCRIBE", note="Ep 1 card", refs="YT143")
add(72.6, 75.0, "title", text="COMING SOON", sub="SUBSCRIBE  Â·  MAHABHARATA, THE SERIES", small=True,
    note="End card", refs="YT143")

for i, s in enumerate(S):
    s["id"] = f"T{i+1:02d}"

# ---------------------------------------------------------------- image helpers
GRADES = {  # (lift rgb, gain rgb, gamma, sat)
    "dawn":    ((.03, .01, .0), (1.15, .90, .70), .95, 1.05),
    "neutral": ((.0, .0, .0), (1.0, .97, .92), 1.0, 1.0),
    "war":     ((.02, .01, .0), (1.05, .93, .80), 1.08, .95),
    "sabha":   ((.03, .0, .01), (1.02, .82, .70), 1.2, 1.0),
    "fire":    ((.05, .01, .0), (1.15, .80, .55), 1.15, 1.1),
    "shadow":  ((.0, .0, .02), (.80, .80, .90), 1.35, .7),
    "night":   ((.0, .01, .04), (.75, .80, 1.05), 1.35, .9),
    "blood":   ((.05, .0, .0), (1.1, .55, .45), 1.3, 1.0),
    "silence": ((.01, .01, .02), (.85, .85, .9), 1.2, .45),
    "eclipse": ((.0, .0, .0), (1.0, .85, .75), 1.15, .95),
    "video":   ((.0, .0, .0), (.82, .78, .74), 1.25, .9),
}

def grade(a, g):
    lift, gain, gam, sat = GRADES.get(g, GRADES["neutral"])
    x = a.astype(np.float32) / 255.0
    lum = x @ np.array([.299, .587, .114], np.float32)
    x = lum[..., None] + (x - lum[..., None]) * sat
    x = np.clip(x, 0, 1) ** gam
    x = x * np.array(gain, np.float32) + np.array(lift, np.float32)
    return np.clip(x * 255, 0, 255).astype(np.uint8)

def cover(im, w, h):
    return ImageOps.fit(im, (w, h), Image.LANCZOS)

def crop_at(im, cx, cy, z, w=W, h=H):
    """crop a 16:9 window of width (1/z) of the image centred at (cx,cy), output w x h"""
    iw, ih = im.size
    cw = iw / z
    ch = cw * h / w
    if ch > ih:
        ch = ih; cw = ch * w / h
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
    y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return im.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def matte(im):
    """cheap matte for c1 concepts on a flat grey studio background (YT052: check fringes)"""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    pts = np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3),
                          a[h // 2:h // 2 + 20, :12].reshape(-1, 3), a[h // 2:h // 2 + 20, -12:].reshape(-1, 3)])
    # background is a vertical gradient: model it per row from the side columns
    side = np.concatenate([a[:, :10], a[:, -10:]], axis=1).mean(axis=1)  # h x 3
    d = np.linalg.norm(a - side[:, None, :], axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    m = np.clip((d - 10) / 22, 0, 1)
    m = np.maximum(m, np.clip((sat - 18) / 20, 0, 1))
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    mi = mi.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    out = im.convert("RGB").copy()
    out.putalpha(mi)
    return out

def backdrop(kind, w, h):
    if kind == "battle":
        b = Image.open(kf("A02")).convert("RGB")
        b = cover(b, w, h).filter(ImageFilter.GaussianBlur(14))
        return Image.fromarray(grade(np.asarray(b), "war"))
    if kind == "night":
        y = np.linspace(0, 1, h)[:, None]
        x = np.linspace(-1, 1, w)[None, :]
        r = 40 + 120 * np.exp(-((x + .4) ** 2 * 3 + (y - .9) ** 2 * 4))
        a = np.stack([r, r * .35, r * .15], -1) + np.stack([0 * y + 8 + 0 * x, 10 + 0 * x * y, 26 + 0 * x * y], -1)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # sabha: maroon hall, gold light shafts, pillar silhouettes
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    base = np.stack([70 + 40 * (1 - y) + 0 * x, 18 + 12 * (1 - y) + 0 * x, 16 + 6 * (1 - y) + 0 * x], -1)
    shaft = sum(np.exp(-((x - (c + .35 * y)) ** 2) / .0015) for c in (.12, .38, .64, .9)) * (1 - y) * 120
    base = base + np.stack([shaft, shaft * .75, shaft * .35], -1)
    pil = ((np.sin(x * math.pi * 7) > .82) * 1.0) * 0.55
    base = base * (1 - pil[..., None])
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))

def text_card(text, sub, t, dur, small=False, embers=True):
    im = Image.new("RGB", (W, H), (6, 4, 3))
    d = ImageDraw.Draw(im)
    k = min(1.0, t / 0.35)
    size = 92 if small else 150
    f = ImageFont.truetype(FONT, int(size * (1.12 - .12 * k) * (1 + .03 * t / dur)))
    tw = d.textlength(text, font=f)
    # gold gradient text via mask
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(((W - tw) / 2, H / 2 - size * .75), text, font=f, fill=255)
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    gold = np.stack([230 - 60 * yy, 180 - 70 * yy, 90 - 60 * yy], -1)
    gold = Image.fromarray(np.clip(gold, 0, 255).astype(np.uint8))
    glow = mask.filter(ImageFilter.GaussianBlur(18))
    im = Image.composite(Image.new("RGB", (W, H), (150, 70, 20)), im, glow.point(lambda v: v * .6))
    im = Image.composite(gold, im, mask.point(lambda v: v * k))
    if sub:
        f2 = ImageFont.truetype(FONT2, 40 if small else 64)
        sw = d.textlength(sub, font=f2)
        a = int(255 * min(1, max(0, (t - .5) / .6)))
        ImageDraw.Draw(im).text(((W - sw) / 2, H / 2 + size * .45), sub, font=f2, fill=(a * 200 // 255, a * 170 // 255, a * 120 // 255))
    if embers:
        rng = np.random.default_rng(7)
        n = 160
        px = rng.uniform(0, W, n); py0 = rng.uniform(0, H, n); sp = rng.uniform(40, 160, n); sz = rng.uniform(1, 3.5, n)
        dd = ImageDraw.Draw(im)
        for i in range(n):
            yv = (py0[i] - sp[i] * t) % H
            xv = px[i] + 20 * math.sin(t * 2 + i)
            dd.ellipse([xv - sz[i], yv - sz[i], xv + sz[i], yv + sz[i]], fill=(255, 150 + i % 80, 40))
    return np.asarray(im)

# ---------------------------------------------------------------- per-frame finishing (YT029 halation + grain)
_rng = np.random.default_rng(3)
GRAIN = [(_rng.normal(0, 7, (H // 2, W // 2, 1))).astype(np.float32) for _ in range(6)]
VIG = None

def finish(fr, fi, dust=False):
    global VIG
    if VIG is None:
        y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        VIG = (1 - .38 * np.clip((x ** 2 * .7 + y ** 2) - .25, 0, 1))[..., None].astype(np.float32)
    im = Image.fromarray(fr)
    small = im.resize((W // 6, H // 6), Image.BILINEAR)
    sa = np.asarray(small).astype(np.float32)
    bright = np.clip(sa - 170, 0, 255) * np.array([1.0, .55, .25], np.float32)
    hal = Image.fromarray(np.clip(bright, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)
    a = fr.astype(np.float32) + np.asarray(hal).astype(np.float32) * .35
    a *= VIG
    g = GRAIN[(fi // 2) % len(GRAIN)]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    a += g
    if dust:  # YT127 cheap battle atmosphere: drifting warm haze band
        y = np.linspace(0, 1, H)[:, None, None]
        a = a * (1 - .18 * np.exp(-((y - .72) ** 2) / .02)) + 150 * .18 * np.exp(-((y - .72) ** 2) / .02) * np.array([1, .8, .55])
    a[:BAR] = 0; a[H - BAR:] = 0
    return np.clip(a, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- shot renderers
def ease(u): return u * u * (3 - 2 * u)

def render_shot(s):
    n = int(round((s["t1"] - s["t0"]) * FPS))
    kind = s["kind"]
    out = []
    if kind in ("still", "impact"):
        src = Image.open(s["src"]).convert("RGB")
        if kind == "still":
            src = Image.fromarray(grade(np.asarray(src), s.get("grade", "neutral")))
    if kind == "char":
        ci = matte(Image.open(s["src"]))
        cw, ch = ci.size
        ci = ci.crop((0, 0, cw, int(ch * s.get("crop", .45))))  # head + torso
        ci = Image.fromarray(np.asarray(ci)[..., :3]).convert("RGB"), ci.split()[-1]
        bgi = backdrop(s["bg"], int(W * 1.1), int(H * 1.1))
    if kind == "video":
        tmp = os.path.join(HERE, "_vid")
        os.makedirs(tmp, exist_ok=True)
        for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        span = n / FPS * s.get("speed", 1.0) + .1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["ss"]), "-t", f"{span:.3f}", "-i", s["src"],
                        "-vf", f"scale={W}:{H}", "-q:v", "3", os.path.join(tmp, "f_%04d.jpg")], check=True)
        vf = sorted(os.listdir(tmp))
    if kind == "vishva":
        kr = matte(Image.open(s["src"]))
        kw, kh = kr.size
        kr = kr.crop((0, 0, kw, int(kh * .62)))
    for i in range(n):
        u = i / max(1, n - 1); e = ease(u); t = i / FPS
        if kind == "still":
            r0, r1 = s["r0"], s["r1"]
            cx, cy, z = [a + (b - a) * e for a, b in zip(r0, r1)]
            if s.get("shake"):
                cx += .004 * math.sin(i * 2.1); cy += .004 * math.cos(i * 2.7)
            fr = np.asarray(crop_at(src, cx, cy, z))
            if s.get("rings"):
                fr = fr.astype(np.float32)
                y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1.78, 1.78, W)[None, :]
                rr = np.sqrt(x ** 2 + y ** 2)
                ring = np.exp(-((rr - (t * .55) % 1.6) ** 2) / .002) * 120 * u
                fr = np.clip(fr + ring[..., None] * np.array([.6, .8, 1.0]), 0, 255).astype(np.uint8)
            if s.get("fadein") and t < s["fadein"]:
                fr = (fr * (t / s["fadein"])).astype(np.uint8)
        elif kind == "char":
            (cimg, calpha), bg = ci, bgi
            bz = 1.0 + .03 * e
            bgf = crop_at(bg, .5, .5, bz)
            # 2.5D parallax (YT146 / CON-0137): character layer moves faster than backdrop
            th = int(H * .98 * (1.0 + .07 * e))
            tw = int(cimg.size[0] * th / cimg.size[1])
            c = cimg.resize((tw, th), Image.BILINEAR); al = calpha.resize((tw, th), Image.BILINEAR)
            ox = (W - tw) // 2 + int(30 * (e - .5)); oy = H - th + int(H * .06)
            bgf.paste(c, (ox, oy), al)
            fr = grade(np.asarray(bgf), s.get("grade", "neutral"))
            if s.get("grade") == "fire":
                fl = 1 + .08 * math.sin(i * 1.7) + .05 * math.sin(i * 3.1)
                fr = np.clip(fr.astype(np.float32) * fl, 0, 255).astype(np.uint8)
            if s.get("mani"):
                fr = fr.astype(np.float32)
                y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
                mx, my = ox + tw * .5, oy + th * .145
                gl = np.exp(-((x - mx) ** 2 + (y - my) ** 2) / (2 * 14 ** 2)) * 255 * (0.8 + .2 * math.sin(i))
                fr = np.clip(fr + gl[..., None] * np.array([.5, .9, 1.0]), 0, 255).astype(np.uint8)
        elif kind == "video":
            j = min(len(vf) - 1, int(i * s.get("speed", 1.0)))
            fr = grade(np.asarray(Image.open(os.path.join(tmp, vf[j])).convert("RGB")), s.get("grade", "neutral"))
        elif kind == "impact":
            src2 = crop_at(src, .5, .5, 1.3)
            fr = np.asarray(src2)
            fr = 255 - fr if i % 2 else np.full_like(fr, 250)
            if i % 3 == 2: fr = np.clip(fr.astype(np.int16) * 0 + np.array([255, 220, 150]), 0, 255).astype(np.uint8)
        elif kind == "title":
            fr = text_card(s["text"], s.get("sub", ""), t, n / FPS, small=s.get("small", False))
            if s.get("flash") and i < 3:
                fr = np.full_like(fr, 255)
        elif kind == "black":
            fr = np.zeros((H, W, 3), np.uint8)
        elif kind == "vishva":
            y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1.78, 1.78, W)[None, :]
            ang = np.arctan2(y + .2, x); rr = np.sqrt(x ** 2 + (y + .2) ** 2)
            rays = (np.cos(ang * 24 + t * .8) * .5 + .5) ** 6 * np.exp(-rr * 1.2)
            rings = sum(np.exp(-((rr - k * .32 - (t * .06)) ** 2) / .0008) for k in range(1, 6))
            rng = np.random.default_rng(11)
            sky = np.zeros((H, W), np.float32)
            sx = rng.integers(0, W, 900); sy = rng.integers(0, H, 900); sky[sy, sx] = rng.uniform(.3, 1, 900)
            v = rays * 1.6 + rings * .5 * e + sky + np.exp(-rr * 2.2) * 1.2
            fr = np.clip(np.stack([v * 255, v * 190, v * 90], -1) + np.array([10, 6, 28]), 0, 255).astype(np.uint8)
            bgp = Image.fromarray(fr)
            th = int(H * (1.05 + .25 * e)); tw = int(kr.size[0] * th / kr.size[1])
            kk = kr.resize((tw, th), Image.BILINEAR)
            bgp.paste(kk.convert("RGB"), ((W - tw) // 2, H - th + int(H * .25)), kk.split()[-1])
            fr = np.asarray(bgp)
            if i < 2: fr = np.full_like(fr, 255)
        fr = finish(np.ascontiguousarray(fr), int(s["t0"] * FPS) + i, dust=s.get("dust", False))
        out.append(fr)
        if len(out) >= 12:
            yield out; out = []
    if out: yield out

def encode_shot(s):
    path = os.path.join(HERE, "shots", s["id"] + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-threads", "2", path], stdin=subprocess.PIPE)
    first = None
    for chunk in render_shot(s):
        if first is None: first = chunk[len(chunk) // 2]
        for fr in chunk: p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    Image.fromarray(first).resize((384, 216)).save(os.path.join(HERE, "shots", s["id"] + "_thumb.jpg"), quality=85)
    return path

# ---------------------------------------------------------------- scratch score (synthesized, no samples)
def env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

def drum(f0=55, f1=150, dec=.35, amp=1.0):
    n = int(SR * dec * 4); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.exp(-t / .04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / dec) + np.random.default_rng(1).normal(0, 1, n) * np.exp(-t / .012) * .5
    return x * amp

def boom(dur=3.0, amp=1.0):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 32 + 40 * np.exp(-t / .15)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dur / 3)) * amp

def noise_sweep(dur, lo, hi, rev=False, amp=.4):
    n = int(SR * dur); x = np.random.default_rng(2).normal(0, 1, n)
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    y = signal.lfilter(b, a, x) * np.linspace(0, 1, n) ** 2 * amp
    return y[::-1] if rev else y

def tone(dur, f, harm=(1, .5, .3, .2, .12, .08), vib=0.0, att=.3, rel=.5, slide=0.0):
    n = int(SR * dur); t = np.arange(n) / SR
    ff = f * (1 + slide * np.minimum(t / .6, 1)) * (1 + vib * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    x = sum(h * np.sin(ph * (k + 1)) for k, h in enumerate(harm))
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel)
    return x * np.clip(e, 0, 1)

def choir(dur, notes=(73.4, 110, 146.8, 174.6, 220), amp=.25, att=2.0):
    x = sum(tone(dur, f * (1 + d), harm=(1, .7, .5, .35, .25, .18, .12, .08), vib=.004, att=att, rel=1.0)
            for f in notes for d in (-.004, .004))
    b, a = signal.butter(2, [300 / (SR / 2), 1400 / (SR / 2)], "band")  # "aa" formant region
    return (signal.lfilter(b, a, x) * 1.6 + x * .25) * amp / len(notes)

def build_score():
    mus = np.zeros(int(SR * T) + SR)
    def put(x, at, g=1.0):
        i = int(at * SR); j = min(len(mus), i + len(x)); mus[i:j] += x[:j - i] * g
    put(boom(3, .9), .3)
    put(tone(4.4, 146.8, harm=(1, .6, .45, .3, .2, .15, .1), vib=.006, att=.6, rel=1.2, slide=.03) * .35, .6)  # conch
    put(choir(7.6, amp=.12, att=3), 1.0)
    put(noise_sweep(.45, 400, 6000, amp=.6), 4.55)
    put(drum(45, 180, .6, 1.2), 5.0); put(boom(2, .7), 5.0)
    put(choir(14.5, amp=.18), 7.6)
    for k in range(14): put(drum(50, 110, .3, .55), 8.0 + k * 1.0)  # slow nagada heartbeat
    put(choir(14.2, notes=(73.4, 110, 146.8, 185, 220, 293.7), amp=.24), 21.9)
    for s in S:
        if 22 <= s["t0"] < 36: put(drum(55, 160, .4, 1.0), s["t0"])
    bpm = np.linspace(120, 150, 28)
    t = 22.0
    for b in bpm:
        put(drum(90, 220, .12, .35), t + .25); t += 60 / b / 1
        if t > 36: break
    put(tone(14, 110, harm=(1, .8, .7, .6, .5, .4, .3, .2), att=10, rel=.3) * .08, 22)  # brass swell
    put(choir(16, notes=(73.4, 110, 146.8, 174.6, 220, 293.7, 349.2), amp=.32, att=.5), 36)
    t = 36.0
    while t < 51.8:
        put(drum(60, 170, .18, .5), t); t += .2
    for s in S:
        if 36 <= s["t0"] < 52: put(drum(42, 200, .5, 1.1), s["t0"]); put(noise_sweep(.18, 800, 7000, amp=.25), max(0, s["t0"] - .18))
    put(noise_sweep(2.0, 300, 9000, amp=.5), 49.8)
    mus[int(52.0 * SR):int(54.5 * SR)] = 0  # THE SILENCE
    put(noise_sweep(2.4, 100, 600, amp=.05) [::-1] * 0 + np.random.default_rng(5).normal(0, .015, int(2.4 * SR)), 52.05)  # wind
    put(drum(45, 70, .25, .6), 52.7); put(drum(45, 70, .25, .5), 53.6)
    put(boom(4.5, 1.4), 54.5); put(drum(38, 220, .9, 1.4), 54.5)
    put(choir(13.4, notes=(55, 73.4, 110, 146.8, 185, 220, 293.7, 370), amp=.42, att=.05), 54.5)
    n = int(3.5 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * np.cumsum(300 + 900 * (tt / 3.5) ** 2) / SR) * .12 * (tt / 3.5), 58.5)  # rising tone
    put(noise_sweep(.12, 100, 8000, amp=1.5)[::-1], 62.0); put(boom(3, 1.3), 62.0); put(drum(35, 250, .8, 1.3), 62.0)
    put(drum(40, 200, .7, 1.4), 68.0)
    put(tone(5.5, 587.3, harm=(1, .15, .05), vib=.008, att=.4, rel=2.0) * .22 +
        np.random.default_rng(9).normal(0, .01, int(5.5 * SR)), 68.7)  # bansuri
    # reverb
    ir_n = int(SR * 1.8); ir = np.random.default_rng(4).normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR / .45)
    ir /= np.sqrt((ir ** 2).sum())
    wet = signal.fftconvolve(mus, ir)[:len(mus)]
    mus = mus * .8 + wet * .35
    mus[int(52.0 * SR):int(52.6 * SR)] *= np.linspace(0, 1, int(.6 * SR)) ** 4  # keep the vacuum clean
    return mus[:int(SR * T)]

def load_vo():
    vo = np.zeros(int(SR * T))
    at = {"v1": 9.0, "v2": 22.6, "v3": 55.0, "v4": 68.8}
    for k, t0 in at.items():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "vo", k + ".mp3"), "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).astype(np.float64)
        i = int(t0 * SR); vo[i:i + len(x)] += x[:len(vo) - i]
    return vo, at

def wav(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    from scipy.io import wavfile
    wavfile.write(path, SR, (st * 32767).astype(np.int16))

def mix():
    mus = build_score()
    vo, _ = load_vo()
    venv = np.convolve(np.abs(vo), np.ones(int(.25 * SR)) / (.25 * SR), "same")
    duck = 1 - .6 * np.clip(venv / (venv.max() + 1e-9) * 6, 0, 1)
    mus = mus / (np.abs(mus).max() + 1e-9) * .8
    m = mus * duck + vo / (np.abs(vo).max() + 1e-9) * .85
    m[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
    m = m / (np.abs(m).max() + 1e-9) * .95
    wav(os.path.join(HERE, "music.wav"), mus); wav(os.path.join(HERE, "vo.wav"), vo / (np.abs(vo).max() + 1e-9) * .85)
    wav(os.path.join(HERE, "mix.wav"), m)

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    only = sys.argv[1:]  # optional shot ids to (re)render
    with open(os.path.join(HERE, "timeline.json"), "w") as f:
        json.dump({"fps": FPS, "size": [W, H], "duration": T, "shots": S}, f, indent=1)
    for s in S:
        if only and s["id"] not in only and "all" not in only and "audio" not in only: continue
        if "audio" in only: break
        encode_shot(s); print(s["id"], s["kind"], s["t0"], s["t1"], flush=True)
    mix(); print("audio ok", flush=True)
    lst = os.path.join(HERE, "shots", "concat.txt")
    with open(lst, "w") as f:
        for s in S: f.write(f"file '{s['id']}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i",
                    os.path.join(HERE, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", os.path.join(HERE, "trailer_75s_v1.mp4")], check=True)
    # contact sheet
    th = [Image.open(os.path.join(HERE, "shots", s["id"] + "_thumb.jpg")) for s in S]
    cols = 8; rows = math.ceil(len(th) / cols)
    sheet = Image.new("RGB", (cols * 384, rows * 246), (12, 10, 8)); d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(FONT2, 18)
    for i, (im, s) in enumerate(zip(th, S)):
        x, y = (i % cols) * 384, (i // cols) * 246
        sheet.paste(im, (x, y)); d.text((x + 6, y + 220), f"{s['id']} {s['t0']:.1f}s {s.get('note','')[:34]}", font=fnt, fill=(220, 200, 160))
    sheet.save(os.path.join(HERE, "contact_sheet.jpg"), quality=88)
    print("done")
