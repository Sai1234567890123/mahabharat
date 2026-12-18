"""Colour models per lighting beat (study 026: anime colour design).
Plain Python 3, no installs. For each character part gives base, lit, shadow and highlight colours
for each sc01 beat in sc01/colour_script.md, then writes JSON and an SVG swatch sheet.

  python colour_models.py --out-dir out

Base colours below are PROPOSALS read from the passport text (no hex codes exist there yet); sai picks.
Maths: lit = base x key tint x key strength; shadow = base x shadow tint; highlight = lit mixed toward key.
"""
import argparse, json, os

def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def tohex(c):
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02X}" for v in c)
def mul(a, b, k=1.0):
    return tuple(x * y * k for x, y in zip(a, b))
def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))

# proposals from studio/cast/*/passport.md descriptions
PARTS = {
    "vyasa": {"skin": "#7A4A2E", "beard": "#5B5550", "uttariya": "#8A5A2B", "antariya": "#C07A2C", "ash_marks": "#D8D2C4"},
    "ganesha": {"skin": "#C0563A", "dhoti": "#D88A3A", "gold": "#D9A21B", "tusk": "#F2EAD6", "upavita": "#EDE6D6"},
    "brahma": {"skin": "#D9B26A", "hair": "#EEEAE0", "uttariya": "#E8D3A0", "dhoti": "#F1ECE0", "gold": "#D9A21B"},
}
# beats from sc01/colour_script.md: key colour, key strength, shadow colour, highlight mix
BEATS = {
    "1_blue_dawn":       {"shots": "S01-S02", "key": "#FFC27A", "k": 0.85, "shadow": "#7F93B8", "hi": 0.25},
    "2_gold_visitation": {"shots": "S03-S05", "key": "#FFE9A8", "k": 1.10, "shadow": "#3E5A86", "hi": 0.40},
    "4_ganesha_arrives": {"shots": "S06-S07", "key": "#E8792E", "k": 1.05, "shadow": "#3E5A86", "hi": 0.30},
    "5_the_work":        {"shots": "S08-S10", "key": "#FFC27A", "k": 1.00, "shadow": "#3E5A86", "hi": 0.30},
    "6_the_lamp":        {"shots": "S11-S12", "key": "#FFB02E", "k": 1.15, "shadow": "#14110E", "hi": 0.45},
}
WHO = {"1_blue_dawn": ["vyasa"], "2_gold_visitation": ["vyasa", "brahma"], "4_ganesha_arrives": ["vyasa", "ganesha"],
       "5_the_work": ["vyasa", "ganesha"], "6_the_lamp": ["vyasa", "ganesha"]}


def build():
    out = {}
    for beat, b in BEATS.items():
        key, sh = hx(b["key"]), hx(b["shadow"])
        for ch in WHO[beat]:
            for part, base in PARTS[ch].items():
                c = hx(base)
                lit = mul(c, key, b["k"])
                shadow = mul(c, mix(sh, (1, 1, 1), 0.35))       # shadows lean blue, keep some local colour
                hi = mix(lit, key, b["hi"])
                out.setdefault(beat, {}).setdefault(ch, {})[part] = {
                    "base": base, "lit": tohex(lit), "shadow": tohex(shadow), "highlight": tohex(hi)}
    return out


def svg(models, path):
    W, sw, rows = 760, 26, []
    y = 20
    for beat, chars in models.items():
        rows.append(f'<text x="10" y="{y}" font-size="14" font-family="sans-serif">{beat} ({BEATS[beat]["shots"]})</text>')
        y += 8
        for ch, parts in chars.items():
            x = 10
            rows.append(f'<text x="{x}" y="{y + 18}" font-size="11" font-family="sans-serif">{ch}</text>')
            x = 70
            for part, c in parts.items():
                for i, k in enumerate(("highlight", "lit", "shadow")):
                    rows.append(f'<rect x="{x + i * sw}" y="{y}" width="{sw}" height="{sw}" fill="{c[k]}"/>')
                rows.append(f'<text x="{x}" y="{y + sw + 10}" font-size="9" font-family="sans-serif">{part}</text>')
                x += 3 * sw + 10
            y += sw + 18
        y += 14
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" style="background:#fff">' + "".join(rows) + "</svg>"


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--out-dir", default=".")
    o = p.parse_args()
    os.makedirs(o.out_dir, exist_ok=True)
    m = build()
    with open(os.path.join(o.out_dir, "sc01_colour_models.json"), "w") as f:
        json.dump(m, f, indent=1)
    with open(os.path.join(o.out_dir, "sc01_colour_models.svg"), "w") as f:
        f.write(svg(m, None))
    n = sum(len(p) for c in m.values() for p in c.values())
    print(f"[026] {len(m)} beats, {n} part models -> {o.out_dir}")
