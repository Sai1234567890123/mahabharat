"""REF-0262 Bhima vs Duryodhana mace-clash pre-vis board: low side-profile 9:16 wide on a stark white page. Two
solid-black fighter silhouettes clash gadas on the crest of a black hill that fills the lower frame; jagged crimson
impact spikes burst from the mace heads, red tracking rings mark Bhima's shoulder/chest torsion, a broad grey
motion-smear arc trails his overhead swing, and black dust-shockwave plumes kick off the crest. Behind the hill a
grey 3D perspective ground grid recedes to the horizon. Pure black / white / red, unlit (all emission)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gada Clash Pre-vis on the Black Hill"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two black fighter silhouettes clashing maces (Bhima vs Duryodhana)", src="end_beats / mahabharata_application",
         tags=["fighters"], min=0.02),
    dict(item="Black hill silhouette filling the lower frame", src="end_beats", tags=["hill"], min=0.2, where="bottom"),
    dict(item="Jagged red impact spikes at the clash", src="end_beats / vfx_elements", tags=["impact"], min=0.006),
    dict(item="Red tracking rings marking shoulder/chest torsion", src="end_beats / vfx_elements", tags=["rings"], min=0.002),
    dict(item="Broad curved motion-smear arc", src="vfx_elements / animation_style", tags=["smear"], min=0.006),
    dict(item="3D perspective ground grid receding behind", src="art_style / blender_tasks", tags=["grid"], min=0.02),
    dict(item="Stark unlit black-and-white silhouette with pure red accents", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "pass: unlit pure white page, solid black hill and fighter silhouettes, grey grid and smear, red only on the impact spikes and tracking rings",
}
# Bhima / Duryodhana = primitive silhouettes (no rigs for them); the ink pass gives the fighters a slight dark-red edge


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(262)
    k.render_setup(samples=8, style="anime", exposure=0.0)
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "None"
    except TypeError:
        pass
    k.world_sky(zenith=(1.0, 1.0, 1.0), horizon=(1.0, 1.0, 1.0), ground=(1.0, 1.0, 1.0), strength=1.0)
    ink = k.emission("ink", (0.008, 0.008, 0.01), 1.0)
    red = k.emission("red", (0.85, 0.02, 0.03), 1.0)
    grey = k.emission("grid_grey", (0.55, 0.55, 0.56), 1.0)
    paper = k.emission("paper", (0.96, 0.96, 0.95), 1.0)
    cam = Vector((0.9, -9.5, 2.9))
    # black hill: displaced dome whose crest sits at z=0 under the fighters
    hill = A4.rock_mass(k, "hill", (0.6, 0.6, -24.0), (40.0, 7.0, 24.0), ink, disp=0.15, size=2.5, seed=2)
    k.tag(hill, "hill")
    # paper ground and perspective grid behind the hill
    k.plane("paper_floor", 600, 600, (0, 0, -7.0), paper)
    G = []
    for i in range(-40, 41):
        G.append(k.box(f"gx{i}", (0.3, 400, 0.02), (i * 4.0, 200, -6.97), grey))
    for j in range(0, 80):
        G.append(k.box(f"gy{j}", (400, 0.3, 0.02), (0, 14 + j * 4.0, -6.96), grey))
    k.tag(k.join(G, "grid"), "grid")
    # fighters: primitive silhouettes in side profile (no Bhima / Duryodhana rig)
    bh = {"pelvis": (0.0, 0, 1.0), "chest": (0.12, 0, 1.45), "head": (0.22, 0, 1.78),
          "sL": (0.1, 0.17, 1.52), "eL": (0.02, 0.18, 1.95), "hL": (0.24, 0.1, 2.22),
          "sR": (0.1, -0.17, 1.52), "eR": (0.0, -0.18, 1.94), "hR": (0.22, -0.1, 2.24),
          "pL": (0.02, 0.12, 0.98), "kL": (0.42, 0.12, 0.58), "fL": (0.6, 0.12, 0.02),
          "pR": (-0.02, -0.12, 0.98), "kR": (-0.32, -0.12, 0.52), "fR": (-0.66, -0.12, 0.06)}
    du = {"pelvis": (0.0, 0, 0.92), "chest": (-0.08, 0, 1.38), "head": (-0.14, 0, 1.7),
          "sL": (-0.06, 0.17, 1.45), "eL": (-0.3, 0.18, 1.6), "hL": (-0.42, 0.1, 1.9),
          "sR": (-0.06, -0.17, 1.45), "eR": (-0.28, -0.18, 1.56), "hR": (-0.4, -0.1, 1.84),
          "pL": (0.0, 0.12, 0.9), "kL": (-0.38, 0.12, 0.5), "fL": (-0.5, 0.12, 0.02),
          "pR": (0.0, -0.12, 0.9), "kR": (0.35, -0.12, 0.48), "fR": (0.62, -0.12, 0.04)}
    bx, dx, z0 = -0.4, 2.1, 0.35
    f1 = A4.figure(k, bh, ink, name="bhima", muscle=1.35)
    f1.location = (bx, 0, z0)
    f2 = A4.figure(k, du, ink, name="duryodhana", muscle=1.15)
    f2.location = (dx, 0, z0)
    clash = Vector((0.95, 0, 3.08))
    m1 = A2.mace((bx + 0.23, 0, z0 + 2.23), tuple(clash + Vector((-0.25, 0, -0.05))), m=ink, name="gada_bhima")
    m2 = A2.mace((dx - 0.41, 0, z0 + 1.87), tuple(clash + Vector((0.28, 0, -0.1))), m=ink, name="gada_dury")
    crowns = [k.cyl("crown_b", 0.1, 0.12, (bx + 0.22, 0, z0 + 1.88), ink, seg=8, r2=0.05),
              k.cyl("crown_d", 0.1, 0.14, (dx - 0.14, 0, z0 + 1.8), ink, seg=8, r2=0.04)]
    k.tag([f1, f2, m1, m2] + crowns, "fighters")
    # jagged red impact spikes + a red-rimmed flash core
    sp = A3.starburst(k, tuple(clash + Vector((0, -0.3, 0))), 16, r=(0.5, 1.5), w=0.12, m=red, cam=tuple(cam), seed=3)
    sp2 = A3.starburst(k, (bx + 0.3, -0.3, 0.3), 9, r=(0.4, 1.1), w=0.1, m=red, cam=tuple(cam), seed=5, name="footburst")
    k.tag([sp, sp2], "impact")
    # red tracking / pivot rings on Bhima's shoulder and chest (thin, face the camera)
    R = []
    for i, (p, r) in enumerate((((bx + 0.12, -0.35, z0 + 1.5), 0.32), ((bx + 0.02, -0.35, z0 + 1.0), 0.42),
                                ((dx - 0.08, -0.35, z0 + 1.4), 0.3))):
        R.append(k.torus(f"ring{i}", r, 0.018, p, red, rot=(90, 0, 0), seg=48, minor=4))
    k.tag(R, "rings")
    # broad grey smear arc trailing Bhima's overhead swing (from behind his back over the top to the clash)
    sm = A2.arc_points((bx + 0.2, -0.25, z0 + 1.9), 1.0, 175, 30, n=26, plane="XZ")
    ws = [0.02 + 0.5 * max(0.0, math.sin(math.pi * i / 26)) ** 0.8 for i in range(27)]
    smear = k.ribbon("smear", sm, ws, k.emission("smear_m", (0.5, 0.5, 0.52), 1.0), up=(0, -1, 0))
    for i, (a0, a1, rr) in enumerate(((170, 40, 1.25), (165, 50, 1.4))):
        pts = A2.arc_points((bx + 0.2, -0.26, z0 + 1.9), rr, a0, a1, n=20, plane="XZ")
        k.tag(k.ribbon(f"speed{i}", pts, [0.012] * 21, ink, up=(0, -1, 0)), "smear")
    k.tag(smear, "smear")
    # black dust-shockwave plumes kicking off the crest
    D = []
    for i in range(16):
        s = 1 if i % 2 else -1
        x = (bx + dx) / 2 + s * rnd.uniform(2.6, 5.0)
        D.append(k.sphere(f"plume{i}", rnd.uniform(0.25, 0.6), (x, rnd.uniform(0.2, 0.8), rnd.uniform(0.0, 0.4)), ink, seg=10,
                          scale=(1.6, 1.0, 0.8)))
    for i in range(12):
        a = math.radians(rnd.uniform(10, 170))
        p0 = Vector(((bx + dx) / 2 + math.cos(a) * 1.4, -0.2, max(0.0, math.sin(a) * 0.3)))
        p1 = p0 + Vector((math.cos(a) * rnd.uniform(1.0, 2.2), 0, math.sin(a) * rnd.uniform(0.5, 1.2)))
        D.append(k.ribbon(f"dustline{i}", [p0, p1], [0.06, 0.0], ink, up=(0, -1, 0)))
    k.tag(D, "dust")
    k.camera(tuple(cam), (0.9, 0.0, 1.0), lens=38)
    k.post(ink=0.6, contrast=2)
