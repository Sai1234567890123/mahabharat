"""City / fort gate (pol) for Hastinapur and the Kuru forts, matching the Wall_Straight modules.

  FortGate_Sand   15 m wide x 6 m deep: central gate block (7 m wide, walk at 7.5 m) with a 4.0 x 5.6 m
                  trabeate opening on stepped corbels, iron-studded teak double doors (closed, set 1 m in),
                  ashlar faces, string course, lotus-bud merlon parapets, a jharokha-style window gallery over
                  the gate, and two round flanking bastions (r 2.5 m) each crowned by a small chhatri.
                  Wall_Straight modules (walk 5.0 m) butt into the bastion backs at x = +-7.5.

    python3 gen_fortgate.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402
import gen_fort as F  # noqa: E402
import gen_kiosks as K  # noqa: E402


def _new(before):
    return [o for o in ipk.bpy.context.scene.objects if o.name not in before]


def drum(name, cx, cy, R0, R1, H, st, tr):
    nc = 10
    for c in range(nc):
        z0, z1 = H * c / nc, H * (c + 1) / nc - 0.012
        r0 = R0 + (R1 - R0) * c / nc
        r1 = R0 + (R1 - R0) * (c + 1) / nc
        m = st if c % 3 else "sandstone_md"
        ob = A.rlathe(f"{name}d{c}", [(0, z0), (r0, z0), (r0 + 0.012, z0 + 0.02), (r1 + 0.012, z1 - 0.02), (r1, z1),
                                      (0, z1)], m, loc=(cx, cy, 0), segs=40, angle=20)
        ipk.smooth(ob, 20)
    A.rlathe(f"{name}pl", [(0, 0), (R0 + 0.3, 0), (R0 + 0.3, 0.4), (R0 + 0.15, 0.55), (0, 0.55)], st, loc=(cx, cy, 0),
             segs=40, angle=20)
    A.rlathe(f"{name}st", [(0, H - 0.5), (R1 + 0.05, H - 0.5), (R1 + 0.25, H - 0.25), (R1 + 0.27, H), (0, H)], tr,
             loc=(cx, cy, 0), segs=40, angle=20)
    Rp = R1 + 0.27
    pw = A.ring_wall(f"{name}pw", Rp - 0.45, Rp, H, H + 0.6, 0, 2 * math.pi, st, segs=40)
    pw.location = (cx, cy, 0)
    pc = A.ring_wall(f"{name}pc", Rp - 0.49, Rp + 0.04, H + 0.6, H + 0.68, 0, 2 * math.pi, tr, segs=40)
    pc.location = (cx, cy, 0)
    nm = 18
    for i in range(nm):
        a = 2 * math.pi * (i + 0.5) / nm
        F.merlon(f"{name}m{i}", cx + (Rp - 0.22) * math.cos(a), cy + (Rp - 0.22) * math.sin(a), H + 0.68, 0.58, 0.8, 0.4,
                 st, rot_z=a + math.pi / 2)
    for lvl, z in enumerate((2.0, 4.3)):
        for i in range(5):
            a = -math.pi / 2 + (i - 2) * 0.7 + 0.35 * lvl
            r = R0 + (R1 - R0) * (z / H) + 0.005
            ipk.box(f"{name}sl{lvl}{i}", (0.12, 0.03, 0.8), (cx + r * math.cos(a), cy + r * math.sin(a), z), "lacquer_blk",
                    rot=(0, 0, a + math.pi / 2))
    return H + 0.68


def gate(v):
    st, tr = "sandstone", "sandstone_lt"
    rng = random.Random(31)
    mats = ["sandstone"] * 5 + ["sandstone_md"] * 4 + ["sandstone_lt"]
    GW, GD, H = 7.0, 6.0, 7.5     # gate block width, depth, walk height
    ox, oz = 2.0, 5.6             # opening half-width, height
    yf, yb = -GD / 2, GD / 2
    # piers and the block over the opening (cores inset 0.25 for the ashlar skins)
    for sx in (-1, 1):
        xc = sx * (ox + (GW / 2 - ox) / 2)
        ipk.box(f"pier{sx}", (GW / 2 - ox - 0.02, GD - 0.5, H - 0.42), (xc, 0, 0), "sandstone_md")
        F.ashlar_face(f"apf{sx}", min(sx * ox, sx * GW / 2), max(sx * ox, sx * GW / 2), 0, H - 0.4, yf, rng, mats)
        F.ashlar_face(f"apb{sx}", min(sx * ox, sx * GW / 2), max(sx * ox, sx * GW / 2), 0, H - 0.4, yb, rng, mats, sign=1)
        # passage side walls (inside the opening)
        ipk.box(f"pw{sx}", (0.1, GD - 0.5, oz), (sx * (ox - 0.05 + 0.0), 0, 0), "sandstone_md")
    ipk.box("over", (2 * ox, GD - 0.5, H - 0.42 - oz), (0, 0, oz), "sandstone_md")
    F.ashlar_face("aof", -ox, ox, oz + 0.6, H - 0.4, yf, rng, mats)
    F.ashlar_face("aob", -ox, ox, oz, H - 0.4, yb, rng, mats, sign=1)
    # lintel and stepped corbels framing the opening (front)
    ipk.box("lint", (2 * ox + 0.6, 0.5, 0.6), (0, yf - 0.0, oz), tr, bevel=0.02)
    for sx in (-1, 1):
        for j in range(4):
            w = 0.25 + 0.12 * j
            ipk.box(f"cor{sx}{j}", (w, 0.45, 0.16), (sx * (ox - w / 2 + 0.02), yf + 0.0, oz - 0.64 + 0.16 * j), tr,
                    bevel=0.015)
        ipk.box(f"jamb{sx}", (0.3, 0.45, oz - 0.64), (sx * (ox - 0.13), yf, 0), tr, bevel=0.015)
    # passage ceiling (dark soffit) so the opening does not show the sky
    ipk.box("soffit", (2 * ox - 0.2, GD - 0.6, 0.05), (0, 0, oz - 0.05), "sandstone_md")
    # doors: two teak leaves with iron studs and straps, closed, 1 m inside the front face
    yd = yf + 1.0
    for sx in (-1, 1):
        x0 = sx * (ox - 0.26) / 2
        ipk.box(f"door{sx}", (ox - 0.28, 0.14, oz - 0.66), (x0, yd, 0.02), "teak", bevel=0.01)
        for k in range(4):
            ipk.box(f"strap{sx}{k}", (ox - 0.3, 0.03, 0.12), (x0, yd - 0.08, 0.5 + k * 1.3), "iron")
        for i in range(4):
            for k in range(7):
                ipk.cyl(f"stud{sx}{i}{k}", 0.05, 0.14, (x0 - (ox - 0.28) / 2 + 0.3 + i * (ox - 0.88) / 3, yd - 0.07,
                                                       0.85 + k * 0.62), "iron", segs=6, r2=0.0,
                        rot=(math.pi / 2, 0, 0))
    # string course and window gallery above the lintel: three small windows with eaves
    A.moulding_run("strF", GW, [(0.0, H - 0.4), (0.08, H - 0.38), (0.14, H - 0.3), (0.14, H - 0.12), (0.06, H - 0.06),
                                (0.0, H)], tr, loc=(0, yf, 0))
    for i, x in enumerate((-1.6, 0.0, 1.6)):
        ipk.box(f"win{i}", (0.7, 0.04, 0.9), (x, yf - 0.02, oz + 0.85), "lacquer_blk")
        ipk.box(f"wf{i}", (0.9, 0.1, 0.08), (x, yf - 0.05, oz + 1.75), tr)
        ipk.box(f"ws{i}", (0.95, 0.3, 0.08), (x, yf - 0.15, oz + 0.77), tr)
        ipk.extrude_profile(f"we{i}", [(0.0, 0.0), (0.4, -0.15), (0.4, -0.1), (0.0, 0.1)], 1.1, st,
                            loc=(x, yf, oz + 1.9), rot=(0, 0, -math.pi / 2))
        for sx in (-1, 1):
            ipk.box(f"wc{i}{sx}", (0.08, 0.08, 0.95), (x + sx * 0.42, yf - 0.1, oz + 0.82), tr)
    # walk slab and parapets front and back
    ipk.box("walk", (GW, GD - 0.02, 0.44), (0, 0, H - 0.42), st)
    F.parapet("ppf", -GW / 2, GW / 2, yf - 0.02, H, st, tr)
    F.parapet("ppb", -GW / 2, GW / 2, yb + 0.02, H, st, tr, sign=1)
    # flanking bastions, each with a chhatri on top
    for sx in (-1, 1):
        cx = sx * (GW / 2 + 1.5)
        top = drum(f"b{sx}", cx, -0.8, 2.7, 2.45, H, st, tr)
        # deck inside the bastion parapet
        A.rlathe(f"bdeck{sx}", [(0, H - 0.02), (2.2, H - 0.02), (2.2, H + 0.04), (0, H + 0.04)], st, loc=(cx, -0.8, 0),
                 segs=40)
        before = {o.name for o in ipk.bpy.context.scene.objects}
        K.chhatri_parts({"scheme": "sandstone", "n": 4, "ap": 1.5})
        for o in _new(before):
            o.location = (o.location.x * 0.62 + cx, o.location.y * 0.62 - 0.8, o.location.z * 0.62 + H + 0.04)
            o.scale = (o.scale.x * 0.62, o.scale.y * 0.62, o.scale.z * 0.62)
        del top
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_FortGate_Sand": (gate, {"name": "IPK_Arch_FortGate_Sand"},
                               "City / fort gate (pol) 15 m wide x 6 m deep: gate block with a 4.0 x 5.6 m trabeate opening on stepped corbels, closed iron-studded teak doors with straps, ashlar faces, window gallery with small eaves over the gate, string course, lotus-bud merlon parapets (walk 7.5 m), two round battered flanking bastions with arrow slits and merlon rings, each crowned by a small chhatri. Wall_Straight modules (walk 5.0 m) butt in at x = +-7.5. Red-buff sandstone."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
