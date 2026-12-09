#!/usr/bin/env python3
"""Key-frame iteration loop: Nano Banana 3 paints, Gemini 4 Neon judges and rewrites, repeat (teaser task 4: key frames).

Per take of a shot:
  1. PAINT   gemini-nano-banana-3 (2K, 16:9) gets the shot's 3D layout, the approved character sheets of its cast and two of
             sai's own concept paintings, plus: bible global style + passports word for word + shot card + the current fix note.
  2. JUDGE   gemini-4-neon sees the new frame next to the layout and the sheets, scores it against the shot card, the passports
             and the house rules, and writes a better fix note for the next take.
  3. KEEP    the best-scoring take of every shot is copied to <out>/best/<shot>.jpg.
Shots are worked round-robin (weakest best score first) until --minutes have passed, every shot has --min-takes takes, or the
cost cap is hit. Cost is estimated from list prices and the usage numbers the API returns, and the loop stops BEFORE a call
that could cross --cap-inr.

Only our own layouts, sheets and sai's own concept paintings are ever sent. No film or TV frame is ever attached.
Project: cs-project-07zg2j2c only (enforced). Needs `gcloud auth application-default login` on the machine that runs it.

  python studio/tools/iterate_keyframes.py --dry-run
  python studio/tools/iterate_keyframes.py --minutes 135 --cap-inr 1300
  python studio/tools/iterate_keyframes.py --sheets-only      # rebuild contact sheets from an existing run
"""
import argparse, base64, datetime, io, json, pathlib, re, shutil, subprocess, sys, time, urllib.error, urllib.request

STUDIO = pathlib.Path(__file__).resolve().parents[1]
EP = "episodes/ep01_arjuna_vs_karna"
PROJECT = "cs-project-07zg2j2c"
PAINT_MODEL = "gemini-nano-banana-3"
JUDGE_MODEL = "gemini-4-neon"
# Gemini 4 judges only, in sai's order. Neon and Carbon answer 403 on this billing account most of the time, Argon works,
# Hydrogen is often rate-limited (429). gemini-3.1-pro-preview is the last resort only if all four refuse. All priced at Neon rates.
JUDGE_CHAIN = [JUDGE_MODEL, "gemini-4-argon", "gemini-4-carbon", "gemini-4-hydrogen", "gemini-3.1-pro-preview"]
USD_INR = 90.0                                   # conservative rate for the cap
PAINT_USD = {"1K": 0.0336, "2K": 0.0504, "4K": 0.113}
NEON_IN_USD, NEON_OUT_USD = 3.0 / 1e6, 15.0 / 1e6

SHEETS = {"@arjuna": "cast/arjuna/sheet.png", "@arjuna_bare": "cast/arjuna_bare/sheet_v4.png",
          "@karna": "cast/karna/sheet.png", "@krishna": "cast/krishna/sheet.png"}
PASSPORT = {"@arjuna": "cast/arjuna/passport.md", "@arjuna_bare": "cast/arjuna_bare/passport.md",
            "@karna": "cast/karna/passport.md", "@krishna": "cast/krishna/passport.md", "@shalya": "cast/shalya/passport.md"}
# sai's own concept paintings, for look only (never composition)
LOOK = {"karna": ["refs/concept/concept_46.jpeg", "refs/concept/concept_37.jpeg"],
        "arjuna": ["refs/concept/concept_05.jpeg", "refs/concept/concept_06.jpeg"],
        "wide": ["refs/concept/concept_42.jpeg", "refs/concept/concept_06.jpeg"],
        "sky": ["refs/concept/concept_42.jpeg", "refs/concept/concept_34.jpeg"]}
SHALYA_SHOTS = {"A02", "A06", "A16"}              # Shalya is visible at the reins in these layouts

HOUSE_RULES = (
    "House rules: NO parasol, canopy or awning on any chariot. Jewellery exactly as each passport says and nothing more: Karna has bare "
    "earlobes, no earring and no forehead mark; crownless Arjuna has bare ears and a plain forehead; only Krishna wears a tilak. "
    "Nothing strapped on Karna's back (no shield, no disc). Krishna has blue skin and yellow silk. "
    "Arjuna's banner is green with a gold ape; Karna's banner is gold. Arjuna's horses are four white horses, Karna's four dun horses. "
    "No gore, no blood pools. No text, no labels, no borders, no split-screen unless the card asks for one, no mannequins, no 3D-render look, "
    "no real actor likeness.")

LAYOUT_RULE = (
    "IMAGE 1 is a rough 3D layout of this exact shot. Keep its camera angle, lens, horizon, composition, screen direction and the position "
    "and pose of every figure, chariot, horse, banner and the sun. Do NOT copy its look: blocky mannequins, flat colours and plain models "
    "are placeholders. Repaint everything as a finished, beautiful painting with carved gold detail as in the reference paintings.")

JUDGE = """You are the art director of an animated Mahabharata series. Judge IMAGE 1, a candidate key frame, for shot {sid}.
IMAGE 2 is the shot's 3D layout (composition truth). The remaining images are the approved character sheets: {sheets}.

Shot card:
{card}

Character passports (word for word, the costume truth):
{passports}

{rules}

Target look: {style}

Score 0-100 each: composition (matches the layout and the card's camera), fidelity (faces, crowns, armour, colours match the sheets
and passports), rules (house rules obeyed, nothing extra, no anatomy errors, right count of horses/arrows), beauty (painterly, lit,
cinematic, would stop a viewer scrolling), overall (weighted: composition 25, fidelity 25, rules 20, beauty 30; any hard rule break caps
overall at 60). Then write `fix_note`: 3 to 6 short imperative sentences for the painter that keep what works and fix the worst
problems, written as positive descriptions of what to paint (no reference to "image 1" or to previous takes). Under 120 words.

Answer with JSON only:
{{"composition":0,"fidelity":0,"rules":0,"beauty":0,"overall":0,"problems":["..."],"keep":["..."],"fix_note":"..."}}"""

# --------------------------------------------------------------------------------------------------------------------------- api
def token():
    gcloud = shutil.which("gcloud") or shutil.which("gcloud.cmd") or "gcloud"
    return subprocess.run([gcloud, "auth", "application-default", "print-access-token"],
                          capture_output=True, text=True, check=True).stdout.strip()

def mime(p):
    return "image/png" if str(p).lower().endswith(".png") else "image/jpeg"

def img_part(data, m):
    return {"inline_data": {"mime_type": m, "data": base64.b64encode(data).decode()}}

_tok = {"t": None, "at": 0}
def post(model, body, tries=5):
    if time.time() - _tok["at"] > 1800:
        _tok.update(t=token(), at=time.time())
    url = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/{model}:generateContent"
    for i in range(tries):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
            "Authorization": f"Bearer {_tok['t']}", "Content-Type": "application/json", "x-goog-user-project": PROJECT})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:800]
            # 403 "eligible paid billing account" from gemini-4-neon is intermittent on this account: retry it too
            if e.code in (403, 429, 500, 502, 503, 504) and i < tries - 1:
                wait = 20 * (2 ** i); print(f"  {model} HTTP {e.code}, waiting {wait}s"); time.sleep(wait); continue
            if e.code == 401 and i < tries - 1:
                _tok.update(t=token(), at=time.time()); continue
            raise RuntimeError(f"{model} HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            if i < tries - 1:
                time.sleep(15); continue
            raise

# ------------------------------------------------------------------------------------------------------------------- prompts
def style():
    return re.search(r"## Global style prompt.*?\n\n> (.+?)\n", (STUDIO / "bible.md").read_text(encoding="utf-8"), re.S).group(1).strip()

def descriptor(path):
    m = re.search(r"## Descriptor.*?\n\n(.+?)\n", (STUDIO / path).read_text(encoding="utf-8"), re.S)
    return m.group(1).strip() if m else ""

def cast_of(card):
    cast = [c for c in card["chars"] if c in SHEETS]
    if card["id"] == "A02":
        cast = []                                   # figures are ~5% of frame height: sheets would make the model enlarge them
    return cast

def passports_of(card):
    names = [c for c in card["chars"] if c in PASSPORT]
    if card["id"] in SHALYA_SHOTS:
        names.append("@shalya")
    return [(n, descriptor(PASSPORT[n])) for n in names if (STUDIO / PASSPORT[n]).exists()]

def look_of(card):
    c = card["chars"]
    if card["id"] in ("A08", "A12", "A18", "A21"): return LOOK["sky"]
    if card["id"] == "A02": return LOOK["wide"]
    if "@karna" in c and not any(x.startswith("@arjuna") for x in c): return LOOK["karna"]
    return LOOK["arjuna"]

def card_text(card):
    return (f"Camera: {card['camera']}\nAction: {card['action']}\nFrame: {card['frame']}\nBeat: {card['beat']}  Grade: {card.get('grade','')}")

def base_note(sid):
    """The hand-written frame notes from gen_frames.py, where a shot has one, are the starting fix note."""
    try:
        sys.path.insert(0, str(STUDIO / "tools"))
        import gen_frames
        r = gen_frames.SHOTS.get(sid)
        if r:
            return (r.get("frame", "") + " " + r["note"]).strip()
    except Exception as e:
        print("  (gen_frames notes not loaded:", e, ")")
    return ""

def build(card, fix_note):
    sid = card["id"]
    cast = cast_of(card)
    refs = [f"{EP}/layout/{sid}.jpg"] + [SHEETS[c] for c in cast] + look_of(card)
    lines = [style(), "", LAYOUT_RULE]
    n = 2
    for c in cast:
        lines.append(f"IMAGE {n} is the approved character sheet of {c[1:].replace('_', ' ')}: same face, same body, same costume, no additions.")
        n += 1
    lines.append(f"IMAGES {n} and {n + 1} are reference paintings for painting style, light, dust, armour and chariot detail only. Do not copy their composition.")
    lines.append("")
    for name, d in passports_of(card):
        lines.append(d)
    lines += ["", f"SHOT {sid}. Camera: {card['camera']}. {card['frame']}"]
    if fix_note:
        lines += ["", "Art director's notes for this frame: " + fix_note]
    lines += ["", HOUSE_RULES, "One single finished frame, 16:9, cinematic, breathtaking light."]
    return refs, "\n".join(lines)

# ------------------------------------------------------------------------------------------------------------------- steps
def paint(card, fix_note, size):
    refs, prompt = build(card, fix_note)
    parts = [img_part((STUDIO / r).read_bytes(), mime(r)) for r in refs] + [{"text": prompt}]
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9", "imageSize": size}}}
    res = post(PAINT_MODEL, body)
    imgs = [p for c in res.get("candidates", []) for p in c.get("content", {}).get("parts", []) if "inlineData" in p]
    if not imgs:
        raise RuntimeError("no image returned: " + json.dumps(res)[:600])
    return base64.b64decode(imgs[0]["inlineData"]["data"]), prompt, refs, res.get("usageMetadata", {})

def judge(card, frame_png):
    sid = card["id"]
    cast = cast_of(card) or [c for c in card["chars"] if c in SHEETS]
    pp = "\n".join(f"{n}: {d}" for n, d in passports_of(card)) or "(no named character in frame)"
    text = JUDGE.format(sid=sid, sheets=", ".join(c[1:] for c in cast) or "none", card=card_text(card), passports=pp,
                        rules=HOUSE_RULES, style=style())
    parts = [img_part(frame_png, "image/png"), img_part((STUDIO / f"{EP}/layout/{sid}.jpg").read_bytes(), "image/jpeg")]
    parts += [img_part((STUDIO / SHEETS[c]).read_bytes(), mime(SHEETS[c])) for c in cast] + [{"text": text}]
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 4096}}
    res = used = None
    for i, m in enumerate(JUDGE_CHAIN):
        try:
            res, used = post(m, body, tries=1 if i == 0 else 3), m
            break
        except RuntimeError as e:
            if not any(f"HTTP {c}" in str(e) for c in (403, 404, 429)) or i == len(JUDGE_CHAIN) - 1:
                raise
            print(f"  {m} refused ({str(e)[len(m) + 1:len(m) + 10].strip()}), trying {JUDGE_CHAIN[i + 1]}")
    u = res.get("usageMetadata", {})
    txt = "".join(p.get("text", "") for c in res.get("candidates", []) for p in c.get("content", {}).get("parts", []))
    m = re.search(r"\{.*\}", txt, re.S)
    v = json.loads(m.group(0)) if m else {"overall": 0, "problems": ["judge gave no JSON"], "fix_note": ""}
    usd = u.get("promptTokenCount", 0) * NEON_IN_USD + (u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)) * NEON_OUT_USD
    v["judge_model"] = used
    return v, usd

# ------------------------------------------------------------------------------------------------------------------- sheets
def contact_sheets(out):
    from PIL import Image, ImageDraw, ImageFont
    led = json.loads((out / "ledger.json").read_text())
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
    best = led["best"]
    ids = sorted(best)
    # 1. best frame of every shot, 4 across, in shot order = the colour script
    W, H, cols = 640, 360, 4
    rows = (len(ids) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * (H + 34)), (14, 12, 10))
    d = ImageDraw.Draw(sheet)
    for i, sid in enumerate(ids):
        im = Image.open(out / best[sid]["file"]).convert("RGB").resize((W, H), Image.LANCZOS)
        x, y = (i % cols) * W, (i // cols) * (H + 34)
        sheet.paste(im, (x, y))
        d.text((x + 8, y + H + 6), f"{sid}  take {best[sid]['take']}  score {best[sid]['overall']}", fill=(235, 220, 190), font=font)
    sheet.save(out / "contact_best_all.jpg", quality=90)
    # 2. colour script strip: one thin row, shot order
    sw, sh = 240, 135
    strip = Image.new("RGB", (sw * len(ids), sh))
    for i, sid in enumerate(ids):
        strip.paste(Image.open(out / best[sid]["file"]).convert("RGB").resize((sw, sh), Image.LANCZOS), (i * sw, 0))
    strip.save(out / "colour_script_strip.jpg", quality=90)
    # 3. per-shot progression: every take of a shot with its score
    for sid in ids:
        takes = [t for t in led["takes"] if t["shot"] == sid]
        cols = min(4, len(takes)); rows = (len(takes) + cols - 1) // cols
        W2, H2 = 480, 270
        s = Image.new("RGB", (cols * W2, rows * (H2 + 30)), (14, 12, 10)); d2 = ImageDraw.Draw(s)
        for i, t in enumerate(takes):
            x, y = (i % cols) * W2, (i // cols) * (H2 + 30)
            s.paste(Image.open(out / t["file"]).convert("RGB").resize((W2, H2), Image.LANCZOS), (x, y))
            d2.text((x + 6, y + H2 + 5), f"take {t['take']}  {t['overall']}", fill=(235, 220, 190), font=font)
        s.save(out / f"progress_{sid}.jpg", quality=85)
    print("contact sheets written to", out)

# ------------------------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=PROJECT)
    ap.add_argument("--only", default="", help="comma list of shot ids; default all 22")
    ap.add_argument("--minutes", type=float, default=135)
    ap.add_argument("--min-takes", type=int, default=3)
    ap.add_argument("--max-takes", type=int, default=8)
    ap.add_argument("--cap-inr", type=float, default=1300)
    ap.add_argument("--size", default="2K", choices=list(PAINT_USD))
    ap.add_argument("--out", default=f"{EP}/keyframes_nb3")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--sheets-only", action="store_true")
    a = ap.parse_args()
    if a.project != PROJECT:
        sys.exit(f"refusing: image generation runs on {PROJECT} only")
    out = STUDIO / a.out; (out / "takes").mkdir(parents=True, exist_ok=True); (out / "best").mkdir(exist_ok=True)
    if a.sheets_only:
        contact_sheets(out); return
    cards = {s["id"]: s for s in json.loads((STUDIO / EP / "shots.json").read_text(encoding="utf-8"))["shots"]}
    ids = [s for s in (a.only.split(",") if a.only else sorted(cards))]
    lp = out / "ledger.json"
    led = json.loads(lp.read_text()) if lp.exists() else {"takes": [], "best": {}, "notes": {}, "spent_usd": 0.0}
    for sid in ids:
        led["notes"].setdefault(sid, base_note(sid))
    if a.dry_run:
        for sid in ids:
            refs, p = build(cards[sid], led["notes"][sid])
            miss = [r for r in refs if not (STUDIO / r).exists()]
            print(f"--- {sid} refs={refs} missing={miss}\n{p}\n")
        print("estimated cost per take: about", round((PAINT_USD[a.size] + 0.05) * USD_INR, 1), "INR"); return
    t0 = time.time(); per_take_guard = (PAINT_USD[a.size] + 0.12) * USD_INR
    def ntakes(s): return sum(1 for t in led["takes"] if t["shot"] == s)
    while True:
        mins = (time.time() - t0) / 60
        spent_inr = led["spent_usd"] * USD_INR
        open_ = [s for s in ids if ntakes(s) < a.max_takes]
        if not open_:
            print("every shot reached --max-takes"); break
        if spent_inr + per_take_guard > a.cap_inr:
            print(f"cost cap reached: about Rs {spent_inr:.0f} spent"); break
        if mins >= a.minutes and all(ntakes(s) >= a.min_takes for s in ids):
            print(f"time budget reached: {mins:.0f} min"); break
        # least-taken first, then weakest best score
        sid = min(open_, key=lambda s: (min(ntakes(s), a.min_takes), led["best"].get(s, {}).get("overall", -1)))
        card, take = cards[sid], ntakes(sid) + 1
        print(f"[{mins:5.1f} min | Rs {spent_inr:6.0f}] {sid} take {take}")
        try:
            png, prompt, refs, _ = paint(card, led["notes"][sid], a.size)
            led["spent_usd"] += PAINT_USD[a.size]
            v, jusd = judge(card, png)
            led["spent_usd"] += jusd
        except Exception as e:
            print("  error:", str(e)[:400]); led.setdefault("errors", []).append({"shot": sid, "err": str(e)[:400]})
            lp.write_text(json.dumps(led, indent=1))
            if len(led["errors"]) > 25: print("too many errors, stopping"); break
            time.sleep(10); continue
        name = f"takes/{sid}_t{take:02d}.png"
        (out / name).write_bytes(png)
        rec = {"shot": sid, "take": take, "file": name, "overall": v.get("overall", 0),
               "scores": {k: v.get(k) for k in ("composition", "fidelity", "rules", "beauty")},
               "problems": v.get("problems", []), "keep": v.get("keep", []), "note_used": led["notes"][sid],
               "judge": v.get("judge_model", JUDGE_MODEL),
               "time": datetime.datetime.now().isoformat(timespec="seconds")}
        led["takes"].append(rec)
        print(f"  overall {rec['overall']}  {rec['scores']}  problems: {'; '.join(rec['problems'])[:200]}")
        if rec["overall"] > led["best"].get(sid, {}).get("overall", -1):
            from PIL import Image
            Image.open(io.BytesIO(png)).convert("RGB").save(out / f"best/{sid}.jpg", quality=92)
            led["best"][sid] = {**rec, "file": f"best/{sid}.jpg", "take_file": name}
            # the next take builds on the best take's notes plus the judge's fixes
        if v.get("fix_note"):
            led["notes"][sid] = v["fix_note"] if rec["overall"] >= led["best"][sid]["overall"] else \
                (led["best"][sid]["note_used"] + " " + v["fix_note"])[-900:]
        (out / f"takes/{sid}_t{take:02d}.prompt.txt").write_text(prompt, encoding="utf-8")
        lp.write_text(json.dumps(led, indent=1))
    lp.write_text(json.dumps(led, indent=1))
    with open(STUDIO / "log.md", "a", encoding="utf-8") as f:
        f.write(f"| {datetime.date.today()} | {a.out} | {PAINT_MODEL} + {JUDGE_MODEL} | key-frame loop, {len(led['takes'])} takes, "
                f"{len(led['best'])} shots | about Rs {led['spent_usd'] * USD_INR:.0f} | pending review |\n")
    contact_sheets(out)
    print(f"done: {len(led['takes'])} takes, about Rs {led['spent_usd'] * USD_INR:.0f}, {(time.time() - t0) / 60:.0f} min")

if __name__ == "__main__":
    main()
