"""Render one example of every prop type (main, alt, held) plus all real specs to /tmp/proptest/*.png.
Usage: python3 tools/_test_props.py [--types-only] [--specs-only] [--only type1,type2]"""
import glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairosvg
import props

OUTDIR = "/tmp/proptest"
CREAM = "#F4ECDD"
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXAMPLES = {
    "bow": {"params": {"body": "#4A2E1C", "metal": "#D9A21B", "accent": "#8E2A22", "ornament": "ape"}},
    "longbow": {"params": {"body": "#8A6234", "ornament": "rings"}},
    "arrow": {"params": {"ornament": "band"}},
    "quiver": {"params": {"body": "#6B3F22", "ornament": "filigree", "count": 10}},
    "mace": {"params": {"body": "#C9A23A", "ornament": "gems"}},
    "sword": {"params": {"ornament": "serpent"}},
    "spear": {"params": {"ornament": "band"}},
    "trident": {"params": {"ornament": "rings"}},
    "axe": {"params": {"ornament": "sun"}},
    "discus": {"params": {"ornament": "sun", "count": 8}},
    "conch": {"params": {"ornament": "band"}},
    "chariot": {"params": {"emblem": "ape", "horses": "#F2EFE6", "count": 4}, "length_m": 7.0},
    "banner": {"params": {"emblem": "palm", "cloth": "#2F4F8F"}},
    "umbrella": {"params": {"ornament": "lotus"}},
    "flute": {"params": {"ornament": "peacock"}},
    "crown": {"params": {"ornament": "peacock"}},
    "vessel": {"params": {"ornament": "sun"}},
    "kamandalu": {"params": {"ornament": "band"}},
    "garland": {"params": {"ornament": "lotus"}},
    "shield": {"params": {"ornament": "lion"}},
    "plough": {"params": {"ornament": "palm"}},
    "noose": {"params": {"ornament": "serpent"}},
    "staff": {"params": {"ornament": "serpent"}},
    "vajra": {"params": {"ornament": "gems"}},
    "lotus": {"params": {}},
    "dice": {"params": {}},
    "rosary": {"params": {"ornament": "band"}},
    "pot": {"params": {"ornament": "lotus"}},
    "lamp": {"params": {}},
    "fan": {"params": {}},
    "jewel": {"params": {"body": "#E2A72E", "ornament": "sun"}},
    "book": {"params": {"ornament": "lotus"}},
    "chain": {"params": {}},
    "club": {"params": {"ornament": "band"}},
}


def panel(svg, bb, x, y, w, h, pad=12):
    x0, y0, x1, y1 = bb
    pw, ph = max(x1 - x0, 1e-3), max(y1 - y0, 1e-3)
    s = min((w - 2 * pad) / pw, (h - 2 * pad) / ph)
    tx = x + w / 2 - (x0 + pw / 2) * s
    ty = y + h / 2 - (y0 + ph / 2) * s
    box = '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#D8CBB0"/>' % (x, y, w, h)
    bbr = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#E0B0B0" stroke-dasharray="4 4"/>' % (
        tx + x0 * s, ty + y0 * s, pw * s, ph * s)
    return box + bbr + '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>' % (tx, ty, s, svg)


def sheet(spec, name, PW=1500, PH=700):
    parts = []
    xs = [0, 650, 1080]
    ws = [650, 430, 420]
    for i, view in enumerate(("main", "alt", "held")):
        svg, bb = props.render_prop(spec, view, "t%d" % i)
        if svg:
            parts.append(panel(svg, bb, xs[i], 30, ws[i], PH - 30))
        lab = "%s  %s  bbox=%s" % (name, view, None if not bb else "(%.0f,%.0f,%.0f,%.0f)" % tuple(bb))
        parts.append('<text x="%d" y="20" font-size="14" font-family="sans-serif" fill="#553">%s</text>' % (xs[i] + 6, lab))
        if view == "held" and svg:
            # grip marker
            x0, y0, x1, y1 = bb
            pw, ph = max(x1 - x0, 1e-3), max(y1 - y0, 1e-3)
            s = min((ws[i] - 24) / pw, (PH - 30 - 24) / ph)
            tx = xs[i] + ws[i] / 2 - (x0 + pw / 2) * s
            ty = 30 + (PH - 30) / 2 - (y0 + ph / 2) * s
            parts.append('<circle cx="%.1f" cy="%.1f" r="5" fill="none" stroke="#00A" stroke-width="2"/>' % (tx, ty))
    doc = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="%s"/>%s</svg>' % (
        PW, PH, CREAM, "".join(parts))
    return doc


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    args = sys.argv[1:]
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    t0 = time.time()
    n = 0
    if "--specs-only" not in args:
        for typ in props.TYPES:
            if only and typ not in only:
                continue
            spec = dict(EXAMPLES.get(typ, {}))
            spec["type"] = typ
            spec["id"] = "example_" + typ
            cairosvg.svg2png(bytestring=sheet(spec, typ).encode(), write_to=os.path.join(OUTDIR, "type_%s.png" % typ))
            n += 1
        # robustness: unknown values never crash
        for bad in ({"type": "nonsense"}, {"type": "bow", "params": {"ornament": "xyz", "body": "red", "count": "x"}},
                    {"type": "chariot", "params": {"emblem": "dragon", "count": 99}}, {}, {"type": "banner", "length_m": "?"}):
            for v in ("main", "alt", "held", "weird"):
                svg, bb = props.render_prop(bad, v, "bad")
                assert svg is None or (isinstance(svg, str) and len(bb) == 4), bad
    if "--types-only" not in args:
        for f in sorted(glob.glob(os.path.join(W, "specs/props/*.json"))):
            try:
                spec = json.load(open(f))
            except Exception as e:
                print("bad json", f, e)
                continue
            if only and spec.get("type") not in only:
                continue
            cairosvg.svg2png(bytestring=sheet(spec, spec.get("id", "?")).encode(),
                             write_to=os.path.join(OUTDIR, "spec_%s.png" % os.path.basename(f)[:-5]), output_width=750)
            n += 1
    print("rendered %d sheets in %.1fs -> %s" % (n, time.time() - t0, OUTDIR))


if __name__ == "__main__":
    main()
