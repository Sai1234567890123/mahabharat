"""CON-0052 Macro War-Elephant Shoulder Grip: shoulder-mounted 35 mm macro view of a Pandava warrior's fist clenched on
a knotted hemp girth rope against the cracked, wrinkled hide and bronze shoulder plate of a charging war-elephant,
the dusty Kurukshetra field 3.5 m below. Photoreal AI Epic Cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Macro War-Elephant Shoulder Grip"
CHECKLIST = [
    dict(item="Colossal wrinkled war-elephant shoulder hide & bronze armor plate", src="description / assets", tags=["elephant"], min=0.25),
    dict(item="Knotted hemp harness rope anchored across the elephant shoulder", src="description", tags=["rope"], min=0.02),
    dict(item="Pandava warrior hand & forearm gripping the rope in macro", src="description / assets", tags=["hand"], min=0.05),
    dict(item="Overcast dusty Kurukshetra field far below & flying grit", src="lighting / vfx", tags=["dust"], min=0.02),
    dict(item="Shoulder-mounted 35 mm macro camera with shaking recoil roll", src="camera", cam=dict(lens_min=28, lens_max=45, dof=True)),
    dict(item="Overcast dust bounce & tactile skin/hide micro-speculars", src="lighting", visual=True),
    dict(item="Raw small-vs-colossal kinetic weight and dizzying altitude", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: soft overcast light with no blown areas; the hide now reads as dark cracked, wrinkled elephant skin with dusty ridges and the twisted hemp rope has real strands, but the primitive fist is smooth and doll-like (back of hand reads as a ball) and the skin has no pores",
    6: "partial: the hide wall dwarfs the clenched fist and crimson-cuffed bronze-bracer forearm thrust in from the shoulder-cam corner with a tilted roll; the drop to the field is only a soft grey blur at left (soldiers and dust lost in DOF) and there is no motion blur, so altitude and kinetic force stay mild",
}

C = (2.6, 2.2, 3.0)      # elephant flank ellipsoid centre
R = (2.6, 3.6, 1.7)      # radii


def surf(y, z, off=0.0):
    """point on the flank's outer (-X) surface at (y, z), pushed `off` along the outward normal"""
    from mathutils import Vector
    u = ((y - C[1]) / R[1]) ** 2 + ((z - C[2]) / R[2]) ** 2
    x = C[0] - R[0] * math.sqrt(max(0.0, 1 - u))
    p = Vector((x, y, z))
    n = Vector(((x - C[0]) / R[0] ** 2, (y - C[1]) / R[1] ** 2, (z - C[2]) / R[2] ** 2)).normalized()
    return p + n * off, n


def fist(k, skin_m, nail_m, bracer_m, wrap_m, rr, name="pandava_fist"):
    """Clenched fist around a rope along local Z (radius rr), viewer at local -Y; arm leaves toward -Y/-X/-Z."""
    import _agent1 as a1
    from mathutils import Vector
    up = Vector((0, 0, 1))
    P = []
    for i, (z, fr) in enumerate(((0.032, 0.0105), (0.011, 0.011), (-0.010, 0.0105), (-0.030, 0.0092))):
        pts, rad = [], []
        Rk = rr + 0.028
        pts.append(Vector((-Rk * math.sin(math.radians(70)), -Rk * math.cos(math.radians(70)), z))); rad.append(fr * 1.15)
        for th in range(100, 300, 25):
            Rr = rr + fr * 0.95
            pts.append(Vector((-Rr * math.sin(math.radians(th)), -Rr * math.cos(math.radians(th)), z - 0.002 * (th - 100) / 50)))
            rad.append(fr * (1.0 - 0.18 * (th - 100) / 200))
        P.append(a1._tube(k, pts, rad, skin_m, Vector((0, 0, 1)), f"{name}_f{i}", seg=12))
        P.append(k.sphere(f"{name}_knuck{i}", fr * 1.25, tuple(pts[0] + Vector((0, 0, 0))), skin_m, seg=12))
    # back of hand: flattened ellipsoid from knuckle line toward the wrist
    kn = Vector((-(rr + 0.03) * math.sin(math.radians(70)), -(rr + 0.03) * math.cos(math.radians(70)), 0.0))
    wr = Vector((-0.085, -0.085, -0.035))
    mid = (kn + wr) / 2
    d = (wr - kn)
    back = k.sphere(f"{name}_back", 1.0, tuple(mid), skin_m, seg=24)
    back.data.transform(__import__("mathutils").Matrix.Diagonal((0.017, d.length * 0.66, 0.042, 1.0)))
    back.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
    P.append(back)
    # thumb wrapping across the near side
    tpts = [Vector(p) for p in ((-0.07, -0.07, -0.05), (-0.045, -0.06, -0.052), (-0.015, -(rr + 0.012), -0.05), (0.018, -(rr + 0.006), -0.046))]
    P.append(a1._tube(k, tpts, [0.016, 0.0135, 0.012, 0.0105], skin_m, up, f"{name}_thumb", seg=12))
    # forearm toward the camera, bronze bracer + crimson cloth wrap
    fa = [Vector(p) for p in ((-0.09, -0.09, -0.04), (-0.15, -0.22, -0.12), (-0.24, -0.42, -0.24), (-0.32, -0.62, -0.36))]
    P.append(a1._tube(k, fa, [0.03, 0.036, 0.044, 0.05], skin_m, Vector((1, 0, 0)), f"{name}_forearm", seg=18))
    br = [fa[0].lerp(fa[1], 0.55), fa[1], fa[1].lerp(fa[2], 0.6)]
    P.append(a1._tube(k, br, [0.037, 0.041, 0.047], bracer_m, Vector((1, 0, 0)), f"{name}_bracer", seg=18))
    cuff = [fa[0].lerp(fa[1], 0.05), fa[0].lerp(fa[1], 0.45)]
    P.append(a1._tube(k, cuff, [0.034, 0.038], wrap_m, Vector((1, 0, 0)), f"{name}_cuff", seg=18))
    wrp = [fa[2].lerp(fa[3], 0.2), fa[3]]
    P.append(a1._tube(k, wrp, [0.054, 0.058], wrap_m, Vector((1, 0, 0)), f"{name}_wrap", seg=18))
    return P


def build(k):
    import _agent5 as a5
    from mathutils import Matrix, Vector
    k.render_setup(samples=20, style="photoreal", exposure=-0.4)
    k.world_sky(zenith=(0.36, 0.38, 0.40), horizon=(0.60, 0.57, 0.52), ground=(0.30, 0.27, 0.23), strength=0.65)
    k.sun(azimuth=200, elevation=55, color=(0.92, 0.93, 0.95), strength=0.9, angle=25.0)

    # --- Colossal war-elephant flank and shoulder
    hide_m = a5.elephant_skin_mat("elephant_hide", base=(0.12, 0.11, 0.10), crack=(0.03, 0.026, 0.025), dust=(0.30, 0.26, 0.21), scale=22.0, wrinkle=28.0, bump=0.45, dust_amount=0.35)
    flank = k.sphere("elephant_flank", 1.0, C, hide_m, seg=128)
    flank.data.transform(Matrix.Diagonal((R[0], R[1], R[2], 1.0)))
    k.displace(flank, 0.03, 0.5, seed=52)
    k.tag(flank, "elephant")
    # bronze shoulder plate with rivets, lying on the hide above-left of the grip, crimson caparison edge below it
    bronze = a5.aged_bronze_mat("plate_bronze", ao_dist=0.03, verd_amount=0.35, hammer=30.0)
    plate_parts = []
    for i, (y, z) in enumerate(((0.25, 3.9), (0.45, 4.05), (0.7, 4.15))):
        p, n = surf(y + 0.0, z, 0.06)
        b = k.box(f"shoulder_plate{i}", (0.05, 0.6, 0.42), tuple(p), bronze)
        b.rotation_euler = n.to_track_quat("X", "Z").to_euler()
        plate_parts.append(b)
        for j in range(4):
            q, _ = surf(y - 0.22 + j * 0.15, z - 0.17, 0.095)
            plate_parts.append(k.sphere(f"rivet{i}_{j}", 0.022, tuple(q), bronze, seg=12))
    cloth_m = k.mat_noise("caparison_crimson", (0.30, 0.03, 0.03), (0.48, 0.07, 0.05), scale=40.0, rough=0.9, bump=0.4)
    gold_m = k.mat("zari_gold", (0.55, 0.38, 0.12), rough=0.4, metal=0.9)
    cap_pts, cap_w = [], []
    for j in range(9):
        y = -0.4 + j * 0.22
        p, n = surf(y, 3.62 + 0.06 * math.sin(j), 0.05)
        cap_pts.append(tuple(p)); cap_w.append(0.14)
    cap = k.ribbon("caparison_edge", cap_pts, cap_w, cloth_m, up=(-1, 0, 0))
    zari = k.ribbon("caparison_zari", [(x - 0.004, y, z - 0.07) for x, y, z in cap_pts], [0.025] * 9, gold_m, up=(-1, 0, 0))
    for o in plate_parts + [cap, zari]:
        k.tag(o, "elephant")

    # --- knotted hemp girth rope running down the flank, pulled ~6 cm off the hide at the grip
    rope_m = k.mat_noise("hemp_rope", (0.16, 0.10, 0.05), (0.33, 0.24, 0.13), scale=60.0, rough=0.92, bump=0.8)
    rr = 0.026
    pts = []
    for z, off in ((4.6, 0.05), (4.1, 0.05), (3.6, 0.07), (3.25, 0.1), (2.9, 0.08), (2.4, 0.05), (1.9, 0.05)):
        p, n = surf(1.0 + (4.6 - z) * 0.08, z, off)
        pts.append(p)
    rope = a5.twisted_rope(k, "girth_rope", pts, rr, rope_m, twist=0.09)
    k.tag(rope, "rope")
    for i, z in enumerate((3.75, 2.75)):
        p, n = surf(1.0 + (4.6 - z) * 0.08, z, 0.075 if z > 3 else 0.065)
        kn = k.torus(f"rope_knot{i}", 0.032, 0.022, tuple(p), rope_m, seg=20, minor=10)
        kn.rotation_euler = (math.radians(70), 0, math.radians(20))
        k.tag(kn, "rope")

    # --- Pandava fist clenched on the rope at z ~3.25
    gz = 3.25
    gp, gn = surf(1.0 + (4.6 - gz) * 0.08, gz, 0.1)
    t = (pts[2] - pts[4]).normalized()                       # rope tangent (up)
    cam_loc = Vector((-0.36, 0.72, 3.38))
    toward = (cam_loc - gp); toward -= t * toward.dot(t); toward.normalize()
    ly = -toward
    lx = ly.cross(t).normalized()
    M = Matrix((lx, ly, t)).transposed().to_4x4()
    M.translation = gp
    skin_m = k.mat_noise("warrior_skin", (0.16, 0.075, 0.04), (0.24, 0.12, 0.065), scale=90.0, rough=0.45, bump=0.25)
    nail_m = k.mat("nail", (0.30, 0.18, 0.13), rough=0.35)
    wrap_m = k.mat_noise("crimson_wrap", (0.35, 0.03, 0.03), (0.5, 0.06, 0.05), scale=50.0, rough=0.85, bump=0.5)
    parts = fist(k, skin_m, nail_m, bronze, wrap_m, rr)
    hand = k.join(parts, "pandava_fist")
    hand.data.transform(M)
    k.tag(hand, "hand")

    # --- dusty battlefield 3.5 m below: ground, soldiers, dust banks, flying grit
    k.ground(c1=(0.17, 0.14, 0.10), c2=(0.30, 0.25, 0.19), scale=0.15)
    sil = k.silhouette_mat("far_soldiers", (0.12, 0.10, 0.08))
    for i, (y, n) in enumerate(((12.0, 8), (17.0, 10), (23.0, 12))):
        k.soldier_line(-14.0, -3.0, y, n, kind="krk_kaurava_soldier", m=sil, seed=52 + i, face=200, tag_name="dust")
    dust_m = k.glow_falloff("battle_dust", (0.55, 0.50, 0.43), 0.6, 1.6)
    for i, (x, y, z, s) in enumerate(((-5, 9, 1.2, 4.0), (-2.5, 14, 2.0, 5.0), (-9, 5, 1.0, 3.0))):
        d = k.sphere(f"dust_cloud{i}", 1.0, (x, y, z), dust_m, seg=16, scale=(s, s * 0.8, s * 0.55))
        d.visible_shadow = False
        k.tag(d, "dust")
    k.tag(k.motes((-0.2, 0.9, 3.3), (0.45, 0.5, 0.45), n=160, r=(0.0015, 0.004), color=(0.5, 0.45, 0.38), strength=0.6,
                  seed=52, name="flying_grit"), "dust")

    fill = k.light("AREA", (-1.6, -0.6, 4.2), color=(0.85, 0.87, 0.9), energy=60, size=3.0, target=tuple(gp))
    fill.visible_camera = False
    bounce = k.light("AREA", (-1.2, 0.6, 2.2), color=(0.75, 0.66, 0.52), energy=60, size=2.0, target=tuple(gp))
    bounce.visible_camera = False

    k.camera(tuple(cam_loc), tuple(gp + Vector((-0.1, 0.1, -0.06))), lens=35, roll=-14, dof_target=tuple(gp), fstop=2.8)
    k.post(mist=(4, 30, (0.6, 0.56, 0.5), 0.45), bloom=0.15, vignette=0.4, contrast=12, saturation=0.9)
