"""Visual test for special.py: each extra on a placeholder body in front/side/back.

python3 tools/_test_special.py [outdir]   (default /tmp/sptest)
Writes <extra>.png (three views) and _all.png (contact sheet of every extra).
"""
import os
import sys

import cairosvg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from special import KNOWN_EXTRAS, special_layers  # noqa: E402

H = 172.0
R = 11.5
SKIN = "#B07850"


def anchors(view):
    hc = (0.0, -H + R + 1.0)
    if view == "front":
        sl, sr, hl, hr = (21, -141), (-21, -141), (25, -86), (-25, -86)
    elif view == "back":
        sl, sr, hl, hr = (-21, -141), (21, -141), (-25, -86), (25, -86)
    else:
        sl, sr, hl, hr = (1, -141), (-1, -141), (4, -86), (-3, -87)
    return {"head_center": hc, "head_r": R, "neck": (0, -146), "shoulder_l": sl, "shoulder_r": sr,
            "hand_l": hl, "hand_r": hr, "hip": (0, -92), "height": H}


def body(view, a, skin):
    hx, hy = a["head_center"]
    s = []
    if view == "side":
        torso = "M-9,-145 L10,-142 L12,-118 L8,-92 L-8,-92 L-11,-118 Z"
    else:
        torso = "M-21,-143 L21,-143 L16,-110 L14,-92 L-14,-92 L-16,-110 Z"
    s.append(f'<path d="{torso}" fill="{skin}" stroke="#3A2418" stroke-width="0.6"/>')
    s.append('<path d="M-14,-92 L14,-92 L16,-50 L10,-50 L10,0 L2,0 L0,-50 L-2,0 L-10,0 L-10,-50 L-16,-50 Z" fill="#E9DFC8" '
             'stroke="#3A2418" stroke-width="0.6"/>')
    for sk, hk in (("shoulder_l", "hand_l"), ("shoulder_r", "hand_r")):
        S, Hd = a[sk], a[hk]
        s.append(f'<line x1="{S[0]}" y1="{S[1]}" x2="{Hd[0]}" y2="{Hd[1]}" stroke="#3A2418" stroke-width="6.6" stroke-linecap="round"/>')
        s.append(f'<line x1="{S[0]}" y1="{S[1]}" x2="{Hd[0]}" y2="{Hd[1]}" stroke="{skin}" stroke-width="5.4" stroke-linecap="round"/>')
        s.append(f'<circle cx="{Hd[0]}" cy="{Hd[1]}" r="3.2" fill="{skin}" stroke="#3A2418" stroke-width="0.5"/>')
    s.append(f'<rect x="-4" y="-150" width="8" height="8" fill="{skin}"/>')
    s.append(f'<circle cx="{hx}" cy="{hy}" r="{R}" fill="{skin}" stroke="#3A2418" stroke-width="0.6"/>')
    if view == "front":
        for ex in (-4, 4):
            s.append(f'<ellipse cx="{ex}" cy="{hy - 0.6}" rx="1.8" ry="1" fill="#2A1810"/>')
        s.append(f'<path d="M-3,{hy + 6} Q0,{hy + 7.5} 3,{hy + 6}" fill="none" stroke="#5A2A1A" stroke-width="0.5"/>')
    elif view == "side":
        s.append(f'<ellipse cx="{hx + 7}" cy="{hy - 0.6}" rx="1.2" ry="1" fill="#2A1810"/>')
        s.append(f'<path d="M{hx + 10},{hy - 2} L{hx + 12.5},{hy + 2} L{hx + 10.5},{hy + 2.5}" fill="{skin}" stroke="#3A2418" stroke-width="0.4"/>')
    s.append(f'<path d="M{hx - R},{hy - 2} Q{hx},{hy - R * 1.5} {hx + R},{hy - 2}" fill="#2A1C14"/>')
    return "".join(s)


SPEC_BASE = {
    "tag": "test", "skin": SKIN, "hair": {"style": "long_loose", "color": "#2A1C14"},
    "beard": {"style": "short", "color": "#E8E6E0"},
    "headgear": {"type": "crown_tall", "color": "#D9A21B", "accent": "#A8322A"},
    "mark": {"type": "tilak_u", "color": "#F2E6CC"},
    "jewellery": {"metal": "#D9A21B"}, "held": {"right": None, "left": None, "back": None},
}

PER_EXTRA = {
    "elephant_head": {"skin": "#C8603C", "tag": "ganesha"},
    "monkey_face": {"skin": "#A9532A", "hair": {"style": "wild", "color": "#D9542A"}},
    "tail": {"skin": "#A9532A", "hair": {"style": "wild", "color": "#D9542A"}},
    "blindfold": {"skin": "#C89A72"},
    "third_eye": {"skin": "#D3CEC4", "tag": "shiva"},
    "crescent_moon": {"skin": "#D3CEC4"},
    "ash_body": {"skin": "#7A5038"},
    "cobra_hoods_7": {"headgear": {"type": "cobra_hood", "color": "#F0EEE6", "accent": "#3F5A9E"}, "skin": "#F3EEE2"},
    "sun_rays": {"skin": "#D7A552"},
    "flames": {"skin": "#C98236"},
    "river_waves": {"skin": "#F1E6D4"},
}


def render(extras, spec_over, path, views=("front", "side", "back"), scale=3.0):
    panels = []
    W = 200
    for i, v in enumerate(views):
        spec = dict(SPEC_BASE)
        spec.update(spec_over)
        spec["extras"] = extras
        a = anchors(v)
        b, f = special_layers(spec, v, a, f"t{i}")
        panels.append(f'<g transform="translate({i * W + W / 2} 0)">{b}{body(v, a, spec["skin"])}{f}'
                      f'<text x="0" y="22" font-size="7" text-anchor="middle" fill="#5A4030" font-family="sans-serif">'
                      f'{" + ".join(extras)} / {v}</text></g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -250 {W * len(views)} 280" '
           f'width="{int(W * len(views) * scale)}" height="{int(280 * scale)}">'
           f'<rect x="0" y="-250" width="{W * len(views)}" height="280" fill="#F4ECD8"/>{"".join(panels)}</svg>')
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path)
    return svg


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sptest"
    os.makedirs(out, exist_ok=True)
    for x in KNOWN_EXTRAS:
        render([x], PER_EXTRA.get(x, {}), os.path.join(out, f"{x}.png"))
    # combinations seen in the cast
    render(["elephant_head", "extra_arms_4", "lotus_seat"], PER_EXTRA["elephant_head"], os.path.join(out, "_combo_ganesha.png"))
    render(["third_eye", "crescent_moon", "ash_body", "rosary", "water_pot"], PER_EXTRA["third_eye"],
           os.path.join(out, "_combo_shiva.png"))
    render(["monkey_face", "tail"], PER_EXTRA["monkey_face"], os.path.join(out, "_combo_hanuman.png"))
    render(["halo", "quiver", "shield"], {}, os.path.join(out, "_combo_warrior.png"))
    # contact sheet: every extra, front view only
    from PIL import Image
    tiles = []
    for x in KNOWN_EXTRAS:
        p = os.path.join(out, f"_f_{x}.png")
        render([x], PER_EXTRA.get(x, {}), p, views=("front",), scale=1.2)
        tiles.append(Image.open(p))
    cols = 6
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * cols, h * ((len(tiles) + cols - 1) // cols)), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * w, (i // cols) * h))
    sheet.save(os.path.join(out, "_all.png"))
    for t in os.listdir(out):
        if t.startswith("_f_"):
            os.remove(os.path.join(out, t))
    print("wrote", out)


if __name__ == "__main__":
    main()
