"""Test renders for figure.py: 8 inline specs plus every real spec in specs/characters, 3 views each.
Writes /tmp/figtest/<name>.png (front, side, back side by side, same scale, ground line)."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figure  # noqa: E402
import cairosvg  # noqa: E402

OUT = '/tmp/figtest'
os.makedirs(OUT, exist_ok=True)

J = {"metal": "#D9A21B"}
SPECS = {
    'archer': {"kind": "human", "sex": "male", "age": 30, "height_cm": 185, "build": "heroic", "skin": "#7A4A2C",
               "hair": {"style": "shoulder", "color": "#1A1210"}, "beard": {"style": "moustache", "color": "#1A1210"},
               "headgear": {"type": "crown_tall", "color": "#D9A21B", "accent": "#D9A21B", "crest": "sun_disc"},
               "mark": {"type": "tilak_u", "color": "#F2EFE6"},
               "upper": {"type": "cuirass", "color": "#D9A21B", "accent": "#C8901A"},
               "uttariya": {"type": "none"}, "lower": {"type": "dhoti_long", "color": "#E08A1E", "border": "#1A1A1A", "pattern": "plain"},
               "girdle": {"type": "gold_belt", "color": "#D9A21B"},
               "jewellery": dict(J, collar="broad", earrings="kundala", armlets=True, bracelets="wide", anklets=False, necklace="none"),
               "feet": "sandals", "held": {"right": None, "left": "karna_bow"}, "extras": ["quiver"], "pose": "holds_weapon_low"},
    'regent': {"kind": "human", "sex": "male", "age": 78, "height_cm": 192, "build": "heroic", "skin": "#9A6440",
               "hair": {"style": "shoulder", "color": "#EDEBE4"}, "beard": {"style": "long", "color": "#EDEBE4"},
               "headgear": {"type": "turban", "color": "#F2EFE6", "accent": "#D9A21B", "crest": "palm"},
               "mark": {"type": "vertical_line", "color": "#F2EFE6"},
               "upper": {"type": "bare"}, "uttariya": {"type": "left_shoulder", "color": "#F2EFE6", "border": "#D9A21B"},
               "lower": {"type": "dhoti_long", "color": "#F2EFE6", "border": "#D9A21B"}, "girdle": {"type": "sash", "color": "#D9A21B"},
               "jewellery": dict(J, collar="broad", earrings="studs", armlets=True, bracelets="wide"), "feet": "bare",
               "held": {"right": None, "left": None}, "pose": "hands_folded"},
    'queen': {"kind": "human", "sex": "female", "age": 24, "height_cm": 163, "build": "slim", "skin": "#5A3420",
              "hair": {"style": "long_loose", "color": "#120C0A"}, "beard": {"style": "none"},
              "headgear": {"type": "diadem", "color": "#D9A21B", "accent": "#D9A21B", "crest": "jewel"},
              "mark": {"type": "bindi", "color": "#C8102E"},
              "upper": {"type": "breast_band", "color": "#8E1B2E", "accent": "#D9A21B"},
              "uttariya": {"type": "left_shoulder", "color": "#B8324A", "border": "#D9A21B"},
              "lower": {"type": "antariya_pleated", "color": "#8E1B2E", "border": "#D9A21B", "pattern": "temple_border"},
              "girdle": {"type": "plaque_girdle", "color": "#D9A21B"},
              "jewellery": dict(J, collar="layered", earrings="hoops", armlets=True, bracelets="stacked", anklets=True, necklace="pearls"),
              "feet": "bare", "held": {}, "pose": "namaste"},
    'deity': {"kind": "deity", "sex": "male", "age": 30, "height_cm": 182, "build": "athletic", "skin": "#8A8FC8",
              "hair": {"style": "curly_long", "color": "#15101A"}, "beard": {"style": "none"},
              "headgear": {"type": "crown_flame", "color": "#D9A21B", "accent": "#D9A21B", "crest": "peacock_feather"},
              "mark": {"type": "tilak_u", "color": "#F2EFE6"},
              "upper": {"type": "bare"}, "uttariya": {"type": "both_shoulders", "color": "#E7B21C", "border": "#8E1B2E"},
              "lower": {"type": "dhoti_long", "color": "#9E1B32", "border": "#D9A21B", "pattern": "dots"},
              "girdle": {"type": "sash", "color": "#E7B21C"},
              "jewellery": dict(J, collar="broad", earrings="studs", armlets=True, bracelets="wide", necklace="kaustubha", garland="vaijayanti"),
              "feet": "bare", "held": {"right": "flute"}, "extras": ["halo"], "pose": "blessing"},
    'child': {"kind": "child", "sex": "male", "age": 6, "skin": "#A0683E",
              "hair": {"style": "top_knot", "color": "#1A1210"}, "headgear": {"type": "none"}, "mark": {"type": "none"},
              "upper": {"type": "bare"}, "lower": {"type": "dhoti_short", "color": "#F0C24A", "border": "#B0302A"},
              "girdle": {"type": "rope", "color": "#B0302A"}, "jewellery": dict(J, collar="thin", bracelets="thin", anklets=True),
              "feet": "bare", "held": {}, "pose": "stand"},
    'sage': {"kind": "sage", "sex": "male", "age": 90, "height_cm": 170, "build": "elder_frail", "skin": "#8A5A3A",
             "hair": {"style": "jata", "color": "#BDB6AA"}, "beard": {"style": "long_white_sage", "color": "#E6E2DA"},
             "headgear": {"type": "none"}, "mark": {"type": "tripundra", "color": "#ECE8E0"},
             "upper": {"type": "deerskin", "color": "#A8774A"}, "uttariya": {"type": "none"},
             "lower": {"type": "bark_skirt", "color": "#7A5636", "border": "#5A3A20"}, "girdle": {"type": "rope", "color": "#C8B48A"},
             "jewellery": {"metal": "#8A5A30", "necklace": "rudraksha", "sacred_thread": True}, "feet": "bare",
             "held": {"right": "staff"}, "extras": ["water_pot"], "pose": "staff"},
    'rakshasa': {"kind": "rakshasa", "sex": "male", "age": 35, "height_cm": 260, "build": "heavy", "skin": "#4A3A44",
                 "hair": {"style": "wild", "color": "#2A1A12"}, "beard": {"style": "full", "color": "#2A1A12"},
                 "headgear": {"type": "helmet", "color": "#6A6A6A", "accent": "#B08A3A"}, "mark": {"type": "ash", "color": "#D8D2C8"},
                 "upper": {"type": "skins_rough", "color": "#6A4A2A"}, "lower": {"type": "tiger_skin", "color": "#D88A2A", "border": "#3A2A1A"},
                 "girdle": {"type": "plaque_girdle", "color": "#9A7A3A"},
                 "jewellery": {"metal": "#9A7A3A", "collar": "thin", "earrings": "hoops", "armlets": True, "bracelets": "wide", "anklets": True},
                 "feet": "wrapped", "held": {"right": "club"}, "extras": ["fangs", "tusks"], "pose": "weapon_shoulder"},
    'veiled': {"kind": "human", "sex": "female", "age": 55, "height_cm": 158, "build": "petite", "skin": "#B07A52",
               "hair": {"style": "bun", "color": "#3A2A22"}, "headgear": {"type": "none"}, "mark": {"type": "bindi", "color": "#C8102E"},
               "upper": {"type": "shawl_wrap", "color": "#E9E2D0", "accent": "#6A7A8A"},
               "uttariya": {"type": "over_head", "color": "#F2EFE6", "border": "#6A7A8A"},
               "lower": {"type": "skirt_long", "color": "#E9E2D0", "border": "#6A7A8A", "pattern": "stripes"},
               "girdle": {"type": "none"}, "jewellery": {"metal": "#C9CDD2", "earrings": "studs", "bracelets": "thin"},
               "feet": "sandals", "held": {}, "extras": ["blindfold"], "pose": "hands_folded"},
    'broken': {"kind": "zzz", "sex": None, "age": "old", "height_cm": "tall", "build": "weird", "skin": "notacolour",
               "hair": "x", "beard": {"style": "zzz"}, "headgear": {"type": "zzz", "crest": "q"}, "upper": {"type": "?"},
               "lower": None, "jewellery": {"collar": "q", "earrings": 5}, "pose": "dance", "extras": "nope", "held": None},
    'armour_women': {"kind": "human", "sex": "female", "age": 20, "height_cm": 168, "build": "athletic", "skin": "#C08A5E",
                     "hair": {"style": "braid", "color": "#1A1210"}, "headgear": {"type": "cobra_hood", "color": "#3E6B4A"},
                     "upper": {"type": "kancuka_armour", "color": "#5A6A7A", "accent": "#C9CDD2"},
                     "uttariya": {"type": "waist_tied", "color": "#2E5E9A", "border": "#C9CDD2"},
                     "lower": {"type": "skirt_long", "color": "#2E5E9A", "border": "#C9CDD2", "pattern": "checks"},
                     "jewellery": {"metal": "#C9CDD2", "earrings": "serpent", "collar": "thin"}, "pose": "weapon_shoulder", "held": {"right": "sword"}},
}


def sheet(name, spec, scale=3.2):
    h = figure.anchors(spec, 'front')['height']
    tall = h * 1.25
    cell = tall * 0.7
    W, Hh = cell * 3, tall
    parts = []
    for i, v in enumerate(('front', 'side', 'back')):
        frag = figure.render_figure(spec, v, uid='%s%d' % (name.replace('-', '_'), i))
        a = figure.anchors(spec, v)
        cx = cell * (i + 0.5)
        gy = tall * 0.93
        marks = ''
        for k in ('hand_r', 'hand_l'):
            x, y = a[k]
            ang = a[k + '_angle']
            col = '#D02020' if k == 'hand_r' else '#2050D0'
            marks += '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (x, y, h * 0.012, col, h * 0.003)
            import math
            dx, dy = math.sin(math.radians(ang)) * h * 0.08, -math.cos(math.radians(ang)) * h * 0.08
            marks += '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" opacity="0.6"/>' % (x, y, x + dx, y + dy, col, h * 0.003)
        hx, hy = a['head_center']
        marks += '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#20A040" stroke-width="%s" opacity="0.5"/>' % (hx, hy, a['head_r'], h * 0.002)
        parts.append('<g transform="translate(%s,%s)">%s%s</g>' % (cx, gy, frag, marks))
        parts.append('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#6A5030">%s</text>' % (cx, tall * 0.985, h * 0.035, v))
    gl = '<line x1="0" y1="%s" x2="%s" y2="%s" stroke="#C8B89A" stroke-width="%s"/>' % (tall * 0.93, W, tall * 0.93, h * 0.003)
    top = '<line x1="0" y1="%s" x2="%s" y2="%s" stroke="#D8C8AA" stroke-dasharray="4,4" stroke-width="%s"/>' % (tall * 0.93 - h, W, tall * 0.93 - h, h * 0.002)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %s %s"><rect width="100%%" height="100%%" fill="#F3EAD6"/>%s%s%s</svg>' % (
        W * scale, Hh * scale, W, Hh, gl, top, ''.join(parts))
    path = os.path.join(OUT, name + '.png')
    target_h = 900
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_height=target_h, output_width=int(target_h * W / Hh))
    return path


def main():
    only = sys.argv[1:]
    for n, s in SPECS.items():
        if only and n not in only:
            continue
        print(sheet(n, s))
    real = sorted(glob.glob(os.path.join(HERE, '..', 'specs', 'characters', '*.json')))
    for p in real:
        n = 'real_' + os.path.splitext(os.path.basename(p))[0]
        if only and n not in only:
            continue
        try:
            s = json.load(open(p))
            print(sheet(n, s))
        except Exception as e:
            print('FAIL', p, e)


if __name__ == '__main__':
    main()
