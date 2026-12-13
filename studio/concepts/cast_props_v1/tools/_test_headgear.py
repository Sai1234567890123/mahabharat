"""Visual test for headgear.py and motifs.py. Writes PNGs to /tmp/hgtest/.

python3 tools/_test_headgear.py
"""
import os
import sys

import cairosvg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from headgear import headgear, crest_svg, shade  # noqa: E402
import motifs  # noqa: E402

OUT = "/tmp/hgtest"
SKIN = "#B57A52"
HAIR = "#1E1410"
PX = 6  # pixels per cm

CASES = {
    "crown_tall": [{"color": "#D9A21B", "accent": "#B3122E", "crest": "none", "feather": True},
                   {"color": "#D9A21B", "accent": "#2D7D5A", "crest": "jewel"}],
    "crown_flame": [{"color": "#D9A21B", "accent": "#1F4FA8", "crest": "none"},
                    {"color": "#C9CDD2", "accent": "#B3122E", "crest": "sun_disc"}],
    "crown_low": [{"color": "#D9A21B", "accent": "#B3122E", "crest": "none"},
                  {"color": "#D9A21B", "accent": "#B3122E", "crest": "lotus", "feather": True}],
    "diadem": [{"color": "#D9A21B", "accent": "#2D7D5A", "crest": "none"},
               {"color": "#C9CDD2", "accent": "#1F4FA8", "crest": "crescent"}],
    "turban": [{"color": "#F2EFE6", "accent": "#D9A21B", "crest": "palm"},
               {"color": "#8E1B2B", "accent": "#D9A21B", "crest": "plume", "feather": True}],
    "jata_crescent": [{"color": "#3A2A1E", "accent": "#8A5A2B", "crest": "none"},
                      {"color": "#6E6A60", "accent": "#D9A21B", "crest": "none"}],
    "cobra_hood": [{"color": "#2F5B3A", "accent": "#D8C38A", "crest": "none"},
                   {"color": "#E8E4D8", "accent": "#C9A86A", "crest": "jewel"}],
    "helmet": [{"color": "#7C8590", "accent": "#D9A21B", "crest": "plume"},
               {"color": "#A66A2E", "accent": "#D9A21B", "crest": "none"}],
    "veil": [{"color": "#E9D8C0", "accent": "#D9A21B", "crest": "none"},
             {"color": "#B23A5A", "accent": "#D9A21B", "crest": "none"}],
    "hood_cloth": [{"color": "#C98A3A", "accent": "#6B3A1A", "crest": "none"}],
    "flower_wreath": [{"color": "#F2C230", "accent": "#C0392B", "crest": "none"},
                      {"color": "#F4F0E6", "accent": "#D9A21B", "crest": "lotus"}],
    "none": [{"crest": "none", "feather": True}],
}


def head(view, cx, cy, r, bald=False):
    o = []
    # neck and shoulders
    o.append(f'<path d="M {cx - r * 0.42} {cy + r * 0.7} L {cx - r * 0.45} {cy + r * 1.5} Q {cx - r * 2.2} {cy + r * 1.6} {cx - r * 2.4} {cy + r * 2.6} '
             f'L {cx + r * 2.4} {cy + r * 2.6} Q {cx + r * 2.2} {cy + r * 1.6} {cx + r * 0.45} {cy + r * 1.5} L {cx + r * 0.42} {cy + r * 0.7} Z" '
             f'fill="{shade(SKIN, -0.1)}" stroke="{shade(SKIN, -0.5)}" stroke-width="0.15"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SKIN}" stroke="{shade(SKIN, -0.5)}" stroke-width="0.15"/>')
    if view == "front":
        o.append(f'<path d="M {cx - r} {cy - 0.1 * r} C {cx - r * 1.05} {cy - r * 0.9} {cx + r * 1.05} {cy - r * 0.9} {cx + r} {cy - 0.1 * r} '
                 f'Q {cx} {cy - r * 0.55} {cx - r} {cy - 0.1 * r} Z" fill="{HAIR}"/>')
        for s in (-1, 1):
            o.append(f'<ellipse cx="{cx + s * r * 0.38}" cy="{cy + r * 0.08}" rx="{r * 0.14}" ry="{r * 0.07}" fill="#FFFFFF" stroke="#222" stroke-width="0.12"/>')
            o.append(f'<circle cx="{cx + s * r * 0.38}" cy="{cy + r * 0.08}" r="{r * 0.055}" fill="#2A1A10"/>')
            o.append(f'<path d="M {cx + s * r * 0.55} {cy - r * 0.08} Q {cx + s * r * 0.38} {cy - r * 0.16} {cx + s * r * 0.2} {cy - r * 0.07}" stroke="{HAIR}" stroke-width="0.3" fill="none"/>')
        o.append(f'<path d="M {cx} {cy + r * 0.1} L {cx - r * 0.08} {cy + r * 0.42} L {cx + r * 0.06} {cy + r * 0.45}" stroke="{shade(SKIN, -0.4)}" stroke-width="0.15" fill="none"/>')
        o.append(f'<path d="M {cx - r * 0.2} {cy + r * 0.64} Q {cx} {cy + r * 0.72} {cx + r * 0.2} {cy + r * 0.64}" stroke="#7A2E2E" stroke-width="0.25" fill="none"/>')
    elif view == "side":
        o.append(f'<path d="M {cx - r} {cy + 0.3 * r} C {cx - r * 1.1} {cy - r * 0.9} {cx + r * 0.6} {cy - r * 1.1} {cx + r * 0.85} {cy - r * 0.45} '
                 f'Q {cx} {cy - r * 0.4} {cx - r * 0.35} {cy + r * 0.25} Z" fill="{HAIR}"/>')
        o.append(f'<path d="M {cx + r * 0.93} {cy - r * 0.05} L {cx + r * 1.18} {cy + r * 0.38} L {cx + r * 0.95} {cy + r * 0.45}" fill="{SKIN}" stroke="{shade(SKIN, -0.5)}" stroke-width="0.15"/>')
        o.append(f'<ellipse cx="{cx + r * 0.62}" cy="{cy + r * 0.08}" rx="{r * 0.09}" ry="{r * 0.06}" fill="#FFFFFF" stroke="#222" stroke-width="0.12"/>')
        o.append(f'<ellipse cx="{cx - r * 0.05}" cy="{cy + r * 0.1}" rx="{r * 0.13}" ry="{r * 0.2}" fill="{shade(SKIN, -0.1)}" stroke="{shade(SKIN, -0.5)}" stroke-width="0.12"/>')
    else:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.98}" fill="{HAIR}"/>')
    return "".join(o)


def cell(hg, view, x0, y0, w, h, uid):
    r = 11.5
    cx, cy = x0 + w / 2, y0 + h * 0.52
    b, f = headgear(hg, view, (cx, cy), r, uid)
    return b + head(view, cx, cy, r) + f


def sheet(name, rows):
    W, H = 52, 84
    parts = []
    for ri, hg in enumerate(rows):
        for ci, view in enumerate(("front", "side", "back")):
            x0, y0 = ci * W, ri * H
            parts.append(f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="#F3E9D2" stroke="#C8B89A" stroke-width="0.2"/>')
            parts.append(cell(hg, view, x0, y0, W, H, f"u{name}{ri}{ci}"))
            label = f"{hg['type']} / {hg.get('crest', 'none')}{' +feather' if hg.get('feather') else ''} / {view}"
            parts.append(f'<text x="{x0 + 1.5}" y="{y0 + 3.5}" font-family="DejaVu Sans" font-size="2.2" fill="#3A2A1A">{label}</text>')
    Wt, Ht = 3 * W, len(rows) * H
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wt * PX}" height="{Ht * PX}" viewBox="0 0 {Wt} {Ht}">'
           + "".join(parts) + "</svg>")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, f"hg_{name}.png"))


def crests():
    kinds = ["palm", "peacock_feather", "jewel", "sun_disc", "crescent", "lotus", "plume"]
    parts = []
    for i, k in enumerate(kinds):
        x = 12 + i * 22
        parts.append(f'<line x1="{x - 8}" y1="40" x2="{x + 8}" y2="40" stroke="#888" stroke-width="0.2"/>')
        parts.append(crest_svg(k, x, 40, 11, "#D9A21B", "#B3122E", f"c{i}"))
        parts.append(f'<text x="{x - 8}" y="45" font-family="DejaVu Sans" font-size="2" fill="#333">{k}</text>')
    W = 12 + len(kinds) * 22
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * 8}" height="{50 * 8}" viewBox="0 0 {W} 50">'
           f'<rect width="{W}" height="50" fill="#F3E9D2"/>' + "".join(parts) + "</svg>")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, "crests.png"))


def borders():
    kinds = ["plain", "stripes", "checks", "floral_border", "temple_border", "dots", "lotus", "filigree"]
    combos = [("#8E1B2B", "#D9A21B"), ("#F2EFE6", "#D9A21B"), ("#1F3F7A", "#E8C25A")]
    parts, defs = [], []
    for i, k in enumerate(kinds):
        for j, (c, a) in enumerate(combos):
            d, ref = motifs.border_band(k, c, a, f"b{i}{j}")
            defs.append(d)
            x, y = 2 + j * 44, 4 + i * 14
            parts.append(f'<rect x="{x}" y="{y}" width="40" height="9" fill="{ref}" stroke="#333" stroke-width="0.1"/>')
        parts.append(f'<text x="2" y="{3.3 + i * 14}" font-family="DejaVu Sans" font-size="2" fill="#333">{k}</text>')
    y = 4 + len(kinds) * 14
    parts.append(motifs.ornament_medallion(10, y + 8, 6, "#D9A21B", "#B3122E", "m1"))
    parts.append(motifs.ornament_medallion(28, y + 8, 4, "#C9CDD2", "#1F4FA8", "m2"))
    parts.append(motifs.filigree_strip(40, y + 3, 90, 5, "#D9A21B", "f1"))
    parts.append(motifs.filigree_strip(40, y + 10, 90, 3, "#C9CDD2", "f2"))
    W, H = 136, y + 18
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * 8}" height="{H * 8}" viewBox="0 0 {W} {H}">'
           f'<defs>{"".join(defs)}</defs><rect width="{W}" height="{H}" fill="#F3E9D2"/>' + "".join(parts) + "</svg>")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, "borders.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for t, rows in CASES.items():
        if only and t not in only and "all" not in only:
            continue
        sheet(t, [dict(r, type=t) for r in rows])
    if not only or "crests" in only or "all" in only:
        crests()
    if not only or "borders" in only or "all" in only:
        borders()
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
