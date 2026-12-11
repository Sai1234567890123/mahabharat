"""Palanquins: royal palki (enclosed carved cabin, curved dome roof, finials, curtains, two carrying poles)
and the bridal doli (open canopy, fringe, marigold garlands). Real scale: palki cabin about 2.2 m long,
poles 4.5 m. Rests on its short feet; poles run along Y (front -Y).

    python3 gen_palki.py [out_dir] [--only IPK_Veh_Palki_Royal] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, Vector, rod, turned_post, lotus_bud, rosette, band  # noqa


def poles(v, z, x, L, mat, trim):
    out = []
    for s in (-1, 1):
        out.append(ipk.smooth(rod(f"pole{s}", (s * x, -L / 2, z), (s * x, L / 2, z), v.get("pole_r", 0.045), mat, segs=12)))
        for e in (-1, 1):
            cap = ipk.lathe(f"polecap{s}{e}", [(0, 0), (0.05, 0), (0.06, 0.04), (0.045, 0.08), (0.055, 0.11),
                                              (0.03, 0.16), (0, 0.19)], trim, segs=12)
            cap.location = (s * x, e * L / 2, z)
            cap.rotation_euler = vlib.rot_to((0, e, 0))
            out.append(ipk.smooth(cap))
            for k in (0.25, 0.6):
                y = e * (L / 2 - k)
                out.append(band(f"poleband{s}{e}{k}", (s * x, y, z), (s * x, y + 1, z), v.get("pole_r", 0.045) * 1.1, trim))
    return out


def curtain(name, x, y0, y1, ztop, zbot, folds, material, bunch=1.0):
    """Curtain panel in the plane x = const, hanging from a rod, folds along Y, gathered toward y0."""
    def f(u, w):
        yy = y0 + (y1 - y0) * u
        amp = 0.035 * (1.2 - 0.6 * u) * bunch
        xx = x + amp * math.sin(u * folds * 2 * math.pi)
        # gathered (tied back) near the bottom: pull toward y0
        tie = w ** 2 * 0.35 * u
        yy = yy - (y1 - y0) * tie
        return (xx, yy, ztop - (ztop - zbot) * w)
    return vlib.cloth_grid(name, f, folds * 6, 8, material, thick=0.006)


def palki_royal(v):
    m = v["mat"]
    hx, hy = v["cw"] / 2, v["cl"] / 2
    zf0, zf1 = 0.30, 0.50          # floor box
    ztop = zf1 + v["ch"]           # top of the walls
    parts = []
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(turned_post(f"foot{sx}{sy}", zf0, 0.05, m["wood"], segs=10, loc=(sx * (hx - 0.08), sy * (hy - 0.12), 0),
                                     style="vase"))
    parts.append(ipk.box("floor", (2 * hx, 2 * hy, zf1 - zf0), (0, 0, zf0), m["wood"], bevel=0.01))
    for z in (zf0 - 0.01, zf1 - 0.03):
        parts.append(ipk.box(f"mould{z:.2f}", (2 * hx + 0.04, 2 * hy + 0.04, 0.04), (0, 0, z), m["trim"], bevel=0.008))
    # rosettes on the base band
    for s in (-1, 1):
        for k in range(7):
            y = -hy + 0.2 + k * (2 * hy - 0.4) / 6
            parts.append(rosette(f"bros{s}{k}", 0.055, (s * (hx + 0.005), y, (zf0 + zf1) / 2), normal=(s, 0, 0), material=m["trim"]))
    # corner posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(turned_post(f"post{sx}{sy}", ztop - zf1, 0.045, m["trim"], segs=12, loc=(sx * (hx - 0.04), sy * (hy - 0.04), zf1)))
    # lower walls (long sides) and full end walls
    zw = zf1 + 0.42
    for s in (-1, 1):
        parts.append(ipk.box(f"lwall{s}", (0.04, 2 * hy - 0.1, zw - zf1), (s * (hx - 0.03), 0, zf1), m["wood"]))
        for k in range(4):
            y = -hy + 0.32 + k * (2 * hy - 0.64) / 3
            parts.append(ipk.box(f"lpan{s}{k}", (0.012, 0.36, 0.26), (s * (hx - 0.005), y, zf1 + 0.08), m["panel"]))
            parts.append(rosette(f"lros{s}{k}", 0.07, (s * (hx + 0.004), y, zf1 + 0.21), normal=(s, 0, 0), material=m["trim"]))
        # end wall
        parts.append(ipk.box(f"ewall{s}", (2 * hx - 0.1, 0.04, ztop - zf1), (0, s * (hy - 0.03), zf1), m["wood"]))
        for zc, hh in ((zf1 + 0.06, 0.32), (zf1 + 0.46, 0.66)):
            parts.append(ipk.box(f"epan{s}{zc:.2f}", (2 * hx - 0.3, 0.012, hh), (0, s * (hy - 0.005), zc), m["panel"]))
        parts.append(rosette(f"eros{s}", 0.13, (0, s * (hy + 0.006), zf1 + 0.79), normal=(0, s, 0), material=m["trim"]))
        # small window (jharokha) frame on the end wall
        for dz in (0.55, 1.03):
            parts.append(ipk.box(f"ewin{s}{dz}", (0.5, 0.03, 0.03), (0, s * (hy + 0.0), zf1 + dz), m["trim"]))
        # rails and curtain rod on the long-side openings
        parts.append(ipk.smooth(rod(f"sillrail{s}", (s * (hx - 0.02), -hy + 0.05, zw), (s * (hx - 0.02), hy - 0.05, zw), 0.025, m["trim"], segs=8)))
        parts.append(rod(f"crod{s}", (s * (hx - 0.05), -hy + 0.05, ztop - 0.06), (s * (hx - 0.05), hy - 0.05, ztop - 0.06), 0.012, m["trim"], segs=6))
        # curtains: two panels per side gathered toward the posts, opening in the middle
        cx = s * (hx - 0.05)
        parts.append(curtain(f"curA{s}", cx, -hy + 0.06, -0.12, ztop - 0.06, zw + 0.02, 4, m["curtain"]))
        parts.append(curtain(f"curB{s}", cx, hy - 0.06, 0.12, ztop - 0.06, zw + 0.02, 4, m["curtain"]))
        # small balusters under the sill
    # top frame / cornice beam
    parts.append(ipk.box("topbeam", (2 * hx + 0.04, 2 * hy + 0.04, 0.08), (0, 0, ztop), m["wood"], bevel=0.01))
    # chhajja (overhanging eave), slightly sloped
    eave = vlib.rect_dome("eave", hx + 0.16, hy + 0.16, 0.10, ztop + 0.06,
                          [(1.0, 0.0), (1.0, 0.25), (0.86, 1.0)], m["roof"], segs=48, power=6.0)
    parts.append(eave)
    parts.append(vlib.fringe("eavefringe", vlib.superellipse_pts(hx + 0.155, hy + 0.155, 72, 6.0, ztop + 0.06), 0.09,
                             "fringe_gold", tooth=0.045))
    # dome
    zd = ztop + 0.16
    dome = vlib.rect_dome("dome", hx * 0.98, hy * 0.98, v["dome_h"], zd,
                          [(1.0, 0.0), (1.05, 0.12), (1.04, 0.28), (0.92, 0.50), (0.70, 0.72), (0.42, 0.88),
                           (0.15, 0.98), (0.0, 1.0)], m["roof"], segs=48, power=3.0)
    parts.append(dome)
    # gold ribs following the dome
    prof = [(1.0, 0.0), (1.05, 0.12), (1.04, 0.28), (0.92, 0.50), (0.70, 0.72), (0.42, 0.88), (0.15, 0.98)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        c, sn = math.cos(a), math.sin(a)
        ex = hx * 0.98 * math.copysign(abs(c) ** (2 / 3.0), c)
        ey = hy * 0.98 * math.copysign(abs(sn) ** (2 / 3.0), sn)
        pts = [(ex * s * 1.012, ey * s * 1.012, zd + v["dome_h"] * t) for s, t in prof]
        parts.append(ipk.smooth(ipk.tube(f"rib{i}", pts, 0.016, m["trim"], segs=6)))
    parts.append(ipk.smooth(ipk.torus("domering", 1, 0.02, loc=(0, 0, zd + 0.03), material=m["trim"], segs=48, rsegs=6)))
    parts[-1].scale = (hx * 1.03, hy * 1.03, 1)
    # finial: inverted lotus, kalash, spike
    zt = zd + v["dome_h"] - 0.02
    parts.append(ipk.smooth(ipk.lathe("finial", [(0, 0), (0.14, 0), (0.10, 0.05), (0.06, 0.08), (0.10, 0.14),
                                                 (0.11, 0.20), (0.07, 0.27), (0.04, 0.29), (0.06, 0.32), (0.02, 0.36),
                                                 (0.012, 0.55), (0, 0.6)], m["trim"], segs=16, loc=(0, 0, zt))))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(lotus_bud(f"cfin{sx}{sy}", 0.05, (sx * (hx + 0.06), sy * (hy + 0.06), ztop + 0.14), m["trim"]))
    # interior: cushion and bolster
    parts.append(ipk.box("cushion", (2 * hx - 0.16, 2 * hy - 0.2, 0.12), (0, 0, zf1), m["cushion"], bevel=0.04))
    b = ipk.smooth(ipk.cyl("bolster", 0.10, 2 * hx - 0.25, material=m["cushion"], segs=16))
    b.location = (-(hx - 0.125), hy - 0.28, zf1 + 0.22)
    b.rotation_euler = (0, math.pi / 2, 0)
    parts.append(b)
    # carrying poles and brackets
    pz = zf1 + 0.30
    px = hx + 0.12
    parts += poles(v, pz, px, v["pole_L"], m["pole"], m["trim"])
    for s in (-1, 1):
        for sy in (-1, 1):
            y = sy * (hy - 0.35)
            parts.append(ipk.box(f"brk{s}{sy}", (0.16, 0.06, 0.05), (s * (hx + 0.06), y, pz - 0.025), m["trim"]))
            parts.append(ipk.box(f"brkv{s}{sy}", (0.03, 0.06, 0.16), (s * (px + 0.0), y, pz - 0.13), m["trim"]))
    return vlib.join_static(v["name"], parts)


def doli(v):
    m = v["mat"]
    hx, hy = v["cw"] / 2, v["cl"] / 2
    zf0, zf1 = 0.22, 0.38
    ztop = zf1 + v["ch"]
    parts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(turned_post(f"foot{sx}{sy}", zf0, 0.04, m["wood"], segs=10, loc=(sx * (hx - 0.07), sy * (hy - 0.1), 0)))
            parts.append(turned_post(f"post{sx}{sy}", ztop - zf1, 0.03, m["post"], segs=10, loc=(sx * (hx - 0.03), sy * (hy - 0.03), zf1)))
    parts.append(ipk.box("floor", (2 * hx, 2 * hy, zf1 - zf0), (0, 0, zf0), m["wood"], bevel=0.01))
    parts.append(ipk.box("mould", (2 * hx + 0.03, 2 * hy + 0.03, 0.035), (0, 0, zf1 - 0.03), m["trim"], bevel=0.006))
    for s in (-1, 1):
        for k in range(5):
            y = -hy + 0.15 + k * (2 * hy - 0.3) / 4
            parts.append(rosette(f"bros{s}{k}", 0.045, (s * (hx + 0.004), y, (zf0 + zf1) / 2), normal=(s, 0, 0), material=m["trim"]))
    # low rail with small balusters
    rail = [(-hx + 0.03, -hy + 0.03), (hx - 0.03, -hy + 0.03), (hx - 0.03, hy - 0.03), (-hx + 0.03, hy - 0.03)]
    rz = zf1 + 0.22
    parts.append(ipk.smooth(ipk.tube("rail", [(x, y, rz) for x, y in rail] + [(rail[0][0], rail[0][1], rz)], 0.018, m["trim"], segs=8)))
    for k in range(4):
        a, b = rail[k], rail[(k + 1) % 4]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = int(L / 0.14)
        for i in range(1, n):
            t = i / n
            parts.append(turned_post(f"bal{k}{i}", 0.22, 0.012, m["trim"], segs=8,
                                     loc=(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, zf1), style="vase"))
    # canopy frame and silk canopy
    parts.append(ipk.box("topframe", (2 * hx + 0.02, 2 * hy + 0.02, 0.05), (0, 0, ztop), m["wood"], bevel=0.008))
    can = vlib.rect_dome("canopy", hx + 0.10, hy + 0.10, v["dome_h"], ztop + 0.04,
                         [(1.0, 0.0), (1.0, 0.05), (0.93, 0.35), (0.70, 0.70), (0.35, 0.93), (0.0, 1.0)],
                         m["canopy"], segs=48, power=4.0)
    parts.append(can)
    parts.append(vlib.fringe("fringe", vlib.superellipse_pts(hx + 0.10, hy + 0.10, 64, 4.0, ztop + 0.045), 0.10,
                             "fringe_gold", tooth=0.04))
    parts.append(ipk.smooth(ipk.lathe("finial", [(0, 0), (0.07, 0), (0.05, 0.04), (0.07, 0.08), (0.045, 0.14),
                                                 (0.02, 0.16), (0.008, 0.32), (0, 0.34)], m["trim"], segs=12,
                                      loc=(0, 0, ztop + 0.04 + v["dome_h"] - 0.01))))
    # marigold garlands swagging between the posts, and hanging strands at the corners
    corners = [(-hx + 0.03, -hy + 0.03), (hx - 0.03, -hy + 0.03), (hx - 0.03, hy - 0.03), (-hx + 0.03, hy - 0.03)]
    gz = ztop - 0.04
    pts = [(x, y, gz) for x, y in corners] + [(corners[0][0], corners[0][1], gz)]
    parts += vlib.garland("garl", pts, r=0.03, sag=0.16, n=16)
    for x, y in corners:
        for i in range(8):
            parts.append(ipk.sphere(f"gstr{x:.1f}{y:.1f}{i}", 0.027, loc=(x * 1.03, y * 1.01, gz - 0.06 - i * 0.05),
                                    material="flower_mari" if i % 3 else "silk_red", segs=8, rings=5))
    # cushion, bolster
    parts.append(ipk.box("cushion", (2 * hx - 0.12, 2 * hy - 0.12, 0.10), (0, 0, zf1), m["cushion"], bevel=0.035))
    b = ipk.smooth(ipk.cyl("bolster", 0.085, 2 * hx - 0.2, material=m["cushion"], segs=16))
    b.location = (-(hx - 0.1), hy - 0.2, zf1 + 0.18)
    b.rotation_euler = (0, math.pi / 2, 0)
    parts.append(b)
    # poles
    pz = zf1 + 0.26
    px = hx + 0.10
    parts += poles(v, pz, px, v["pole_L"], m["pole"], m["trim"])
    for s in (-1, 1):
        for sy in (-1, 1):
            y = sy * (hy - 0.22)
            parts.append(ipk.box(f"brk{s}{sy}", (0.14, 0.05, 0.04), (s * (hx + 0.05), y, pz - 0.02), m["trim"]))
    return vlib.join_static(v["name"], parts)


ROYAL = dict(name="IPK_Veh_Palki_Royal", cw=1.10, cl=2.20, ch=1.35, dome_h=0.80, pole_L=4.5, pole_r=0.05,
             mat=dict(wood="teak_dark", trim="gold", panel="enamel_blk", roof="enamel_blk", curtain="silk_red",
                      cushion="silk_saffron", pole="teak_dark"))
DOLI = dict(name="IPK_Veh_Doli_Bridal", cw=0.95, cl=1.50, ch=1.05, dome_h=0.42, pole_L=3.8, pole_r=0.042,
            mat=dict(wood="lacquer_red", trim="gold", post="gold", canopy="silk_pink", cushion="silk_red",
                     pole="lacquer_red"))
TRAVEL = dict(name="IPK_Veh_Palki_Travel", cw=1.00, cl=2.0, ch=1.25, dome_h=0.55, pole_L=4.3, pole_r=0.045,
              mat=dict(wood="teak", trim="brass", panel="wicker", roof="leather", curtain="cotton",
                       cushion="cotton", pole="bamboo"))

BUILDERS = {
    "IPK_Veh_Palki_Royal": (palki_royal, ROYAL,
                            "Royal palki: enclosed teak cabin 2.2 m long with gold posts, enamel panels and rosettes, "
                            "red silk curtains tied back, black-enamel bulb dome with gold ribs and kalash finial, "
                            "gold-fringed eave, two 4.5 m carrying poles, rests on four feet."),
    "IPK_Veh_Palki_Travel": (palki_royal, TRAVEL,
                             "Everyday travel palki (same cabin generator): teak and wicker, cotton curtains, low leather-covered "
                             "dome, bamboo poles 4.3 m, brass fittings."),
    "IPK_Veh_Doli_Bridal": (doli, DOLI,
                            "Bridal doli: open red-lacquer car 1.5 m long with gold balustrade, pink silk canopy "
                            "with gold fringe, marigold garlands, cushion and bolster, poles 3.8 m."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
