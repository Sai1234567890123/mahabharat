"""3-minute storyboard animatic: storyboard.json -> shots/*.mp4, music.wav, vo.wav, trailer_3min_animatic_v1.mp4,
contact_sheet.jpg. Reuses the finishing, grade, title and synth code of ../ep01_arjuna_vs_karna/trailer_75s/build_trailer.py.
python build_3min.py [all|audio|TR001 ...]
"""
import importlib.util, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bt", os.path.join(H, "..", "ep01_arjuna_vs_karna", "trailer_75s", "build_trailer.py"))
bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
W, Hh, FPS, SR = bt.W, bt.H, bt.FPS, bt.SR
SB = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))
SH = SB["shots"]; T = SB["duration"]
FR = os.path.join(H, "frames"); OUTS = r"D:\mahabharat_trailer_3min\shots"; os.makedirs(OUTS, exist_ok=True)  # D: keeps C: above 12 GB
REN = os.path.join(H, "..", "ep01_arjuna_vs_karna", "renders")

ACT_GRADE = {"0": "dawn", "1": "neutral", "2": "sabha", "3": "neutral", "4": "war", "5": "war", "6": "eclipse", "7": "neutral"}
def grade_for(x):
    s = x["shot"].lower()
    if any(k in s for k in ("night", "torch", "lamps")): return "night"
    if "blood-red" in s: return "blood"
    if "silence" in s: return "silence"
    if "fire" in s and x["act"].startswith(("1", "2")): return "fire"
    if "krishna" in x["chars"] and x["act"][0] in "0456": return "neutral"  # keep Krishna blue (bible palette)
    return ACT_GRADE[x["act"][0]]

def motion_for(x):
    c = x["cam"].lower(); d = x["dur"]
    if "crane up" in c or "tilt up" in c or "push up" in c: return (.5, .62, 1.12), (.5, .42, 1.12)
    if "crane down" in c: return (.5, .4, 1.12), (.5, .6, 1.12)
    if "whip" in c or "tracking" in c or "track" in c: return (.42, .5, 1.15), (.58, .5, 1.15)
    if "orbit" in c or "rotate" in c: return (.45, .5, 1.1), (.55, .48, 1.18)
    if "push" in c or "speed ramp" in c: return (.5, .5, 1.0), (.5, .47, 1.0 + min(.25, .06 * d))
    if "locked" in c or "static" in c: return (.5, .5, 1.02), (.5, .5, 1.05)
    return (.5, .5, 1.02), (.5, .49, 1.1)

def src_path(x):
    s = x["src"]
    if s == "new": return os.path.join(FR, f"{x['id']}_v1.png")
    if s.startswith("A") and len(s) == 3: return bt.kf(s)
    return None

def placeholder(x):
    im = Image.new("RGB", (W, Hh), (24, 20, 18)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(bt.FONT2, 40)
    words, lines, cur = x["shot"].split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) > 70: lines.append(cur); cur = ""
        cur += w_ + " "
    lines.append(cur)
    d.text((160, 300), f"{x['id']}  (frame pending)", font=f, fill=(200, 160, 90))
    for i, l in enumerate(lines[:6]): d.text((160, 380 + i * 54), l, font=f, fill=(210, 200, 185))
    return im

def yantra(t, dur):
    im = Image.new("RGB", (W, Hh), (4, 3, 2)); d = ImageDraw.Draw(im)
    cx, cy, R = W // 2, Hh // 2, 330
    k = min(1.0, t / (dur * .7))
    shrink = 1.0 if t < dur * .8 else max(0.02, 1 - (t - dur * .8) / (dur * .2))
    gold = (225, 175, 80)
    def P(a, r): return (cx + r * shrink * math.cos(a), cy + r * shrink * math.sin(a))
    n = int(16 * k)
    for i in range(n):  # lotus petals
        a = i * 2 * math.pi / 16
        d.line([P(a - .18, R * .78), P(a, R * 1.0), P(a + .18, R * .78)], fill=gold, width=3)
    for r in (.78, .72):
        if k > .2: d.ellipse([cx - R * r * shrink, cy - R * r * shrink, cx + R * r * shrink, cy + R * r * shrink], outline=gold, width=3)
    tris = [(-1, .62), (-1, .45), (-1, .30), (-1, .16), (1, .66), (1, .50), (1, .36), (1, .22), (1, .10)]
    for j, (sgn, r) in enumerate(tris[:int(len(tris) * k)]):
        rr = R * r * 1.1; a0 = -math.pi / 2 if sgn < 0 else math.pi / 2
        pts = [P(a0 + q * 2 * math.pi / 3, rr) for q in range(3)]
        d.polygon(pts, outline=gold, width=3)
    if t >= dur * .8:
        g = int(255 * (t - dur * .8) / (dur * .2)); d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 230, 170))
    return np.asarray(im)

def render(x):
    n = int(round(x["dur"] * FPS)); src = x["src"]; g = grade_for(x)
    img = None
    p = src_path(x)
    if p:
        img = Image.open(p).convert("RGB") if os.path.exists(p) else placeholder(x)
        if os.path.exists(p): img = Image.fromarray(bt.grade(np.asarray(img), g))
    r0, r1 = motion_for(x)
    vf = None
    if src.startswith("vid:"):
        tmp = os.path.join(H, "_vid"); os.makedirs(tmp, exist_ok=True)
        for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-t", f"{x['dur']*.45+.2:.2f}", "-i", os.path.join(REN, src[4:]),
                        "-vf", f"scale={W}:{Hh}", "-q:v", "3", os.path.join(tmp, "f_%04d.jpg")], check=True)
        vf = sorted(os.path.join(tmp, f) for f in os.listdir(tmp))
    prev = None
    if src == "impact":
        k = SH.index(x) - 1
        while k >= 0 and not (src_path(SH[k]) and os.path.exists(src_path(SH[k]))): k -= 1
        if k >= 0: prev = np.asarray(bt.crop_at(Image.open(src_path(SH[k])).convert("RGB"), .5, .5, 1.25))
    for i in range(n):
        u = i / max(1, n - 1); e = bt.ease(u); t = i / FPS
        if img is not None:
            cx, cy, z = [a + (b - a) * e for a, b in zip(r0, r1)]
            if x["act"].startswith("5") and x["dur"] < 1.6: cx += .004 * math.sin(i * 2.1); cy += .004 * math.cos(i * 2.7)
            fr = np.asarray(bt.crop_at(img, cx, cy, z))
        elif vf:
            fr = bt.grade(np.asarray(Image.open(vf[min(len(vf) - 1, int(i * .45))]).convert("RGB")), "silence")
        elif src == "impact":
            base = prev if prev is not None else np.full((Hh, W, 3), 128, np.uint8)
            col = {"Red": (200, 30, 20), "Gold": (255, 190, 70)}
            c = next((v for k, v in col.items() if k in x["shot"]), None)
            if "Negative" in x["shot"]: fr = 255 - base
            elif c and i % 2 == 0: fr = np.clip(np.full_like(base, 0) + np.array(c), 0, 255).astype(np.uint8)
            elif "Whiteout" in x["shot"]: fr = np.full_like(base, int(255 * (1 - .3 * u)))
            else: fr = np.full_like(base, 250) if i % 2 == 0 else 255 - base
        elif src == "black": fr = np.zeros((Hh, W, 3), np.uint8)
        elif src == "yantra": fr = yantra(t, x["dur"])
        elif src.startswith("card:"):
            parts = src[5:].split("|")
            fr = bt.text_card(parts[0], parts[1] if len(parts) > 1 else "", t, x["dur"], small=parts[0] != "MAHABHARATA")
        if "place card" in x["tags"] and t > .6:
            im2 = Image.fromarray(np.ascontiguousarray(fr)); d = ImageDraw.Draw(im2)
            a = min(1, (t - .6) / .5)
            d.text((W - 520, Hh - bt.BAR - 110), "THE FIELD OF DHARMA", font=ImageFont.truetype(bt.FONT2, 26), fill=tuple(int(v * a) for v in (200, 180, 140)))
            d.text((W - 520, Hh - bt.BAR - 80), "KURUKSHETRA", font=ImageFont.truetype(bt.FONT, 54), fill=tuple(int(v * a) for v in (235, 200, 120)))
            fr = np.asarray(im2)
        if i == 0 and src not in ("impact", "black") and not src.startswith("card"): pass
        dust = x["act"].startswith(("4", "5")) and src not in ("impact", "black")
        out = bt.finish(np.ascontiguousarray(fr), int(x["t0"] * FPS) + i, dust=dust) if src != "impact" else fr.copy()
        if src == "impact": out[:bt.BAR] = 0; out[Hh - bt.BAR:] = 0
        prev = fr if src != "impact" else prev
        yield out

LAST = [None]
def encode(x):
    path = os.path.join(OUTS, x["id"] + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{Hh}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-threads", "2", path],
                         stdin=subprocess.PIPE)
    mid = None; n = int(round(x["dur"] * FPS)); i = 0
    for fr in render(x):
        if i == n // 2: mid = fr
        p.stdin.write(fr.tobytes()); i += 1
    p.stdin.close(); p.wait()
    if mid is not None: Image.fromarray(mid).resize((384, 216)).save(os.path.join(OUTS, x["id"] + "_thumb.jpg"), quality=85)

# ---------------- audio
VO_LINES = []  # (time, key, text, pitch)
for x in SH:
    if x["vo"]: VO_LINES.append((x["t0"] + .3, x["id"], x["vo"], "-12Hz"))
    if "Partha, wait" in x["sound"]: VO_LINES.append((x["t0"] + .4, x["id"] + "k", "Partha... wait.", "-4Hz"))

def make_vo():
    os.makedirs(os.path.join(H, "vo"), exist_ok=True)
    vo = np.zeros(int(SR * T))
    for t0, k, text, pitch in VO_LINES:
        mp = os.path.join(H, "vo", k + ".mp3")
        if not os.path.exists(mp):
            subprocess.run([sys.executable, "-m", "edge_tts", "--voice", "en-IN-PrabhatNeural", "--rate=-18%", f"--pitch={pitch}",
                            "--text", text, "--write-media", mp], check=True, capture_output=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).astype(np.float64); i = int(t0 * SR); vo[i:i + len(a)] += a[:len(vo) - i]
    return vo

def act_t(prefix): return min(x["t0"] for x in SH if x["act"].startswith(prefix))
def score():
    mus = np.zeros(int(SR * T) + SR * 2)
    def put(a, at, g=1.0):
        i = int(at * SR); j = min(len(mus), i + len(a)); mus[i:j] += a[:j - i] * g
    a1, a2, a3, a4, a5, a6, a7 = (act_t(str(k)) for k in range(1, 8))
    find = lambda w: [x for x in SH if w in x["shot"]]
    # act 0
    put(bt.tone(5.5, 146.8, harm=(1, .6, .45, .3, .2, .15, .1), vib=.006, att=.8, rel=1.5, slide=.03) * .35, .4)
    put(bt.boom(3, .8), 3.0); put(bt.choir(a1 - 2, amp=.10, att=4), 2.0)
    put(bt.boom(2, 1.0), find("Negative flash")[0]["t0"])
    # act 1: tanpura-like drone + heartbeat + soft choir
    put(bt.choir(a2 - a1 + 1, notes=(73.4, 110, 146.8, 220), amp=.16, att=3), a1)
    t = a1
    while t < a2: put(bt.drum(50, 100, .3, .35), t); t += 1.5
    for x in SH:
        if x["act"].startswith("1"): put(bt.tone(1.5, 880, harm=(1, .3, .1), att=.005, rel=1.4) * .05, x["t0"])
    # act 2: darker, faster heartbeat
    put(bt.choir(a3 - a2 + 1, notes=(61.7, 92.5, 123.5, 146.8, 185), amp=.2, att=2), a2)
    t = a2
    while t < a3: put(bt.drum(45, 90, .28, .45), t); t += 1.0
    for x in find("dice"): [put(bt.drum(400, 900, .03, .25), x["t0"] + k * .23) for k in range(5)]
    for x in SH:
        if x["src"] == "impact" and x["act"].startswith("2"): put(bt.drum(40, 200, .6, 1.2), x["t0"]); put(bt.boom(2, .8), x["t0"])
    # act 3
    put(bt.choir(a4 - a3, notes=(73.4, 110, 146.8, 185, 220, 293.7), amp=.24, att=1.5), a3)
    for x in find("divine form blazes"): put(bt.boom(3, 1.0), x["t0"]); put(bt.noise_sweep(.4, 300, 8000, amp=.4), x["t0"] - .4)
    # act 4: drums build, conch roll, time-stop silence, cosmic drop
    stop = find("time stops")[0] if find("time stops") else None
    cosmic = find("cosmic form")[0]
    t = a4; bpm = 110
    while t < (stop["t0"] if stop else cosmic["t0"]):
        put(bt.drum(55, 150, .35, .8), t); t += 60 / bpm; bpm = min(150, bpm + 1.5)
    pitches = [130.8, 146.8, 164.8, 110, 174.6, 196]
    for k, x in enumerate([x for x in SH if "conch" in x["tags"] and x["act"].startswith("4")]):
        put(bt.tone(x["dur"] + .6, pitches[k % 6], harm=(1, .6, .45, .3, .2, .15, .1), vib=.005, att=.08, rel=.4, slide=.02) * .3, x["t0"])
    if stop: mus[int(stop["t0"] * SR):int(stop["t1"] * SR)] *= 0
    put(bt.boom(5, 1.5), cosmic["t0"]); put(bt.drum(38, 220, .9, 1.4), cosmic["t0"])
    put(bt.choir(cosmic["dur"] + 1, notes=(55, 73.4, 110, 146.8, 185, 220, 293.7, 370), amp=.45, att=.05), cosmic["t0"])
    # act 5: war percussion, hits on cuts, then silence
    sil = [x for x in SH if "silence" in x["tags"]]
    s0 = sil[0]["t0"] if sil else a6
    put(bt.choir(s0 - a5, notes=(73.4, 110, 146.8, 174.6, 220, 293.7, 349.2), amp=.32, att=.4), a5)
    t = a5
    while t < s0 - .1: put(bt.drum(60, 170, .18, .5), t); t += .2
    for x in SH:
        if a5 <= x["t0"] < s0:
            put(bt.drum(42, 200, .5, 1.0), x["t0"]); put(bt.noise_sweep(.18, 800, 7000, amp=.22), max(0, x["t0"] - .18))
    put(bt.noise_sweep(2.0, 300, 9000, amp=.45), s0 - 2.0)
    mus[int(s0 * SR):int(a6 * SR)] = 0
    put(np.random.default_rng(5).normal(0, .015, int((a6 - s0) * SR)), s0 + .05)
    put(bt.drum(45, 70, .25, .6), s0 + .7); put(bt.drum(45, 70, .25, .5), s0 + 1.9); put(bt.drum(45, 70, .25, .5), s0 + 3.2)
    # act 6
    put(bt.choir(4, notes=(73.4, 110, 146.8), amp=.12, att=1), a6)
    anj = find("Anjalika")[0]; n = int(anj["dur"] * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * np.cumsum(300 + 900 * (tt / anj["dur"]) ** 2) / SR) * .12 * (tt / anj["dur"]), anj["t0"])
    put(bt.noise_sweep(.12, 100, 8000, amp=1.5)[::-1], anj["t1"]); put(bt.boom(3, 1.3), anj["t1"]); put(bt.drum(35, 250, .8, 1.3), anj["t1"])
    put(bt.choir(a7 - anj["t1"] - 1, notes=(61.7, 92.5, 123.5, 185), amp=.22, att=2), anj["t1"] + 1)
    for x in find("flute in hand"): put(bt.tone(x["dur"] + 1, 587.3, harm=(1, .15, .05), vib=.008, att=.4, rel=1.5) * .2, x["t0"] + .3)
    # act 7
    put(bt.drum(40, 200, .7, 1.4), a7)
    for x in find("burning arrow"): put(bt.noise_sweep(x["dur"], 200, 3000, amp=.3), x["t0"])
    title = [x for x in SH if x["src"] == "card:MAHABHARATA"][0]
    put(bt.boom(4, 1.4), title["t0"]); put(bt.drum(38, 220, .9, 1.5), title["t0"])
    put(bt.choir(title["dur"], notes=(55, 73.4, 110, 146.8, 185, 220, 293.7), amp=.4, att=.05), title["t0"])
    put(bt.tone(5, 587.3, harm=(1, .15, .05), vib=.008, att=.4, rel=2) * .2, title["t1"] + .2)
    ir_n = int(SR * 1.8); ir = np.random.default_rng(4).normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR / .45); ir /= np.sqrt((ir ** 2).sum())
    from scipy import signal
    mus = mus * .8 + signal.fftconvolve(mus, ir)[:len(mus)] * .35
    for zone in ([stop] if stop else []):
        mus[int(zone["t0"] * SR):int(zone["t1"] * SR)] *= np.linspace(0, 1, int(zone["t1"] * SR) - int(zone["t0"] * SR)) ** 6
    return mus[:int(SR * T)]

def mix():
    mus = score(); vo = make_vo()
    venv = np.convolve(np.abs(vo), np.ones(int(.25 * SR)) / (.25 * SR), "same")
    duck = 1 - .6 * np.clip(venv / (venv.max() + 1e-9) * 6, 0, 1)
    mus = mus / (np.abs(mus).max() + 1e-9) * .8
    m = mus * duck + vo / (np.abs(vo).max() + 1e-9) * .85
    m[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); m = m / (np.abs(m).max() + 1e-9) * .95
    bt.wav(os.path.join(H, "music.wav"), mus); bt.wav(os.path.join(H, "vo.wav"), vo / (np.abs(vo).max() + 1e-9) * .85)
    bt.wav(os.path.join(H, "mix.wav"), m)

if __name__ == "__main__":
    arg = sys.argv[1:] or ["all"]
    if arg != ["audio"]:
        for x in SH:
            if "all" in arg or x["id"] in arg:
                p = src_path(x); state = "frame" if (p and os.path.exists(p)) else "other"
                mk = os.path.join(OUTS, x["id"] + ".state"); mp4 = os.path.join(OUTS, x["id"] + ".mp4")
                if "force" not in arg and os.path.exists(mp4) and os.path.exists(mk) and open(mk).read() == state: continue
                for k in range(3):
                    try: encode(x); break
                    except MemoryError: import time, gc; gc.collect(); time.sleep(60)
                open(mk, "w").write(state); print(x["id"], flush=True)
    mix()
    lst = os.path.join(OUTS, "concat.txt")
    open(lst, "w").write("".join(f"file '{x['id']}.mp4'\n" for x in SH))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(H, "mix.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
                    os.path.join(H, "trailer_3min_animatic_v1.mp4")], check=True)
    th = [os.path.join(OUTS, x["id"] + "_thumb.jpg") for x in SH]
    cols = 8; rows = math.ceil(len(th) / cols)
    sheet = Image.new("RGB", (cols * 384, rows * 246), (12, 10, 8)); d = ImageDraw.Draw(sheet); fnt = ImageFont.truetype(bt.FONT2, 18)
    for i, (p, x) in enumerate(zip(th, SH)):
        if os.path.exists(p): sheet.paste(Image.open(p), ((i % cols) * 384, (i // cols) * 246))
        d.text(((i % cols) * 384 + 6, (i // cols) * 246 + 220), f"{x['id']} {x['t0']:.1f}s {x['shot'][:36]}", font=fnt, fill=(220, 200, 160))
    sheet.save(os.path.join(H, "contact_sheet.jpg"), quality=88)
    print("done")
