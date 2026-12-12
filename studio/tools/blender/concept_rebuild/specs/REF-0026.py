"""REF-0026 rebuild (9:16): colour-coded divine astra moodboard as one clean 3D shot. Low-angle on a cracked, gold-
glowing battlefield under slate storm clouds: Krishna (rig, whole texture tinted blue, see VISUAL) raises the blue
Sudarshana chakra, which throws concentric cyan rings; a golden gada crackling with gold lightning is planted in the
foreground; behind him four colour-coded astra pillars (gold, crimson fire, cyan, white scripture light) climb into a
violet-white cosmic spiral vortex. No AI morphing look, no watermark; true 3D assets only (blender_tasks)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colour-coded astras: blue chakra, gold gada, sky pillars"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue Krishna raising the Sudarshana chakra, centred", src="middle_beats / mahabharata_application", tags=["krishna"], min=0.03, where="center"),
    dict(item="Chakra throwing concentric cyan energy rings", src="middle_beats / vfx_elements", tags=["chakra"], min=0.006),
    dict(item="Ornate golden gada crackling with lightning", src="start_beats / blender_tasks", tags=["gada"], min=0.008),
    dict(item="Colour-coded vertical astra light pillars (gold, crimson, cyan, white)", src="end_beats / vfx_elements", tags=["pillars"], min=0.015),
    dict(item="Glowing gold fissures in the cracked earth", src="start_beats / vfx_elements", tags=["cracks"], min=0.004, where="bottom"),
    dict(item="Cosmic spiral vortex in a storm sky", src="end_beats / atmosphere", tags=["vortex"], min=0.03, where="upper_half"),
    dict(item="Low-angle heroic framing with an upward sky tilt", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Storm slate, lightning gold, crimson-orange, electric cyan, violet-white glare; overdriven emissive light", src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: slate night, gold cracks and gada, crimson/gold/cyan/white pillars, cyan chakra rings and a violet-white spiral all read; storm clouds are lost in the dark sky and Krishna blue is a whole-texture tint (no skin material)"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(26)
    GOLD, CRIM, CYAN, WHITE, VIO = (1.0, 0.72, 0.2), (1.0, 0.18, 0.05), (0.15, 0.8, 1.0), (0.95, 0.92, 1.0), (0.75, 0.55, 1.0)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.06), horizon=(0.09, 0.09, 0.12), ground=(0.03, 0.03, 0.035), strength=1.0)
    k.tag(k.ground(c1=(0.07, 0.065, 0.06), c2=(0.16, 0.14, 0.12), scale=0.3, bump=0.8), "ground")
    k.sun(azimuth=200, elevation=25, color=(0.6, 0.65, 0.9), strength=0.6)
    gm = k.emission("crack_gold", (1.0, 0.65, 0.15), 4.0)
    k.tag(A.cracks(k, (0, 1.0, 0), n=11, r=9, m=gm, z=0.02, seed=4, width=0.05), "cracks")
    k.light("POINT", (0, -0.5, 0.4), color=GOLD, energy=200, size=1.0)

    # storm clouds and the cosmic vortex
    k.tag(A.cloud_cards(k, (0, 66, 40), (70, 10, 14), 16, r=(10, 22), c1=(0.07, 0.07, 0.11), c2=(0.22, 0.22, 0.3),
                        strength=0.7, seed=2, squash=0.5)[0], "clouds")
    vc = Vector((0, 60, 48))
    V = []
    for arm_i in range(4):
        pts, ws = [], []
        for i in range(40):
            t = i / 39
            a = arm_i * math.pi / 2 + t * 3.2 * math.pi
            r = 1.5 + 17 * t
            pts.append(tuple(vc + Vector((math.cos(a) * r, 0.0, math.sin(a) * r))))
            ws.append(0.25 + 1.4 * (1 - t) * t * 4)
        V.append(k.ribbon(f"vortex_arm{arm_i}", pts, ws, k.emission(f"vortex_m{arm_i}", VIO if arm_i % 2 else (0.55, 0.5, 1.0), 3.0 * (1 - 0.0)),
                          up=(0, 1, 0)))
    core = k.sphere("vortex_core", 2.2, tuple(vc), k.emission("vortex_core_m", WHITE, 4.0), seg=20)
    halo = k.sphere("vortex_halo", 12.0, tuple(vc + Vector((0, 4, 0))), k.glow_falloff("vortex_halo_m", VIO, 0.8, 2.5), seg=24, scale=(1.5, 0.2, 1.2))
    halo.visible_shadow = False
    k.tag(halo, "vortex_glow")
    for o in V:
        o.visible_shadow = False
        k.tag(o, "vortex")
    k.tag(core, "vortex")
    k.tag(A.bolt(k, (-22, 55, 60), (-14, 55, 18), k.emission("sky_bolt", (0.9, 0.85, 1.0), 10.0), width=0.5, jag=0.12, seed=3,
                 branches=4, name="sky_lightning"), "lightning")

    # four colour-coded astra pillars converging on the vortex
    for j, (x, col) in enumerate(((-16, GOLD), (-6, CRIM), (7, CYAN), (17, WHITE))):
        base = Vector((x, 38, 0))
        top = vc + Vector((x * 0.15, 0, 0))
        d = top - base
        p = k.cyl(f"pillar{j}", 0.7, d.length, (0, 0, 0), k.emission(f"pillar_m{j}", col, 8.0), seg=12)
        p.location = base
        p.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        k.tag(p, "pillars")
        g = k.cyl(f"pillar_glow{j}", 2.2, d.length, (0, 0, 0), k.glow_falloff(f"pillar_g{j}", col, 1.2, 2.0), seg=16)
        g.location = base
        g.rotation_euler = p.rotation_euler
        g.visible_shadow = False
        k.tag(g, "pillar_glow")
        k.light("POINT", tuple(base + Vector((0, -2, 1.5))), color=col, energy=1500, size=1.5)

    # golden gada planted in the foreground, crackling
    gold = k.mat("gada_gold", (1.0, 0.7, 0.25), 0.25, metal=1.0)
    gd = A.gada(k, (1.0, -0.4, 0.0), 1.5, gold, dir=(-0.12, 0.05, 1.0), name="gada")
    gd = gd[0] if isinstance(gd, (list, tuple)) else gd
    k.tag(gd, "gada")
    head = Vector((1.0 - 0.17, -0.33, 1.4))
    bm = k.emission("gada_bolt", (1.0, 0.85, 0.35), 14.0)
    for j in range(4):
        a = j * math.pi / 2 + 0.4
        k.tag(A.bolt(k, tuple(head), tuple(head + Vector((math.cos(a) * 0.6, 0, math.sin(a) * 0.6 + 0.2))), bm, width=0.025,
                     jag=0.2, segs=8, seed=10 + j, branches=1, name=f"gada_bolt{j}"), "gada_fx")
    k.light("POINT", tuple(head + Vector((0, -0.4, 0.1))), color=GOLD, energy=80, size=0.2)

    # Krishna with the chakra overhead
    h = k.hero("krishna", (0, 1.5, 0), face=0, pose_name="arms_raised", tag_name="krishna")
    A.tint_hero(h, (0.15, 0.35, 0.95), fac=0.55)
    import bpy
    bpy.context.view_layer.update()
    hd = A.bone_pt(h, ["head"], "tail") or Vector((0, 1.5, 1.8))
    cl = Vector((hd.x, hd.y, hd.z + 0.5))
    cam = (0.3, -2.6, 0.8)
    ch = A.chakra(k, tuple(cl), 0.3, k.mat("chakra_gold", (1.0, 0.75, 0.3), 0.25, metal=1.0), k.emission("chakra_glow", CYAN, 12.0),
                  face_to=cam)
    for o in (ch if isinstance(ch, (list, tuple)) else [ch]):
        k.tag(o, "chakra")
    for i, R in enumerate((0.6, 1.0, 1.45)):
        r = k.torus(f"chakra_ring{i}", R, 0.03, (0, 0, 0), k.emission(f"chakra_ring_m{i}", CYAN, 9.0 - 2 * i), seg=96, minor=6)
        r.location = cl
        r.rotation_euler = (Vector(cam) - cl).to_track_quat("Z", "Y").to_euler()
        r.visible_shadow = False
        k.tag(r, "chakra")
    k.light("POINT", tuple(cl + Vector((0, -0.6, 0))), color=CYAN, energy=250, size=0.3)
    k.light("SPOT", (2.2, -2.2, 3.5), color=(1.0, 0.8, 0.6), energy=500, size=0.5, target=(0, 1.5, 1.2), spot=30)

    k.camera(cam, (0, 6, 3.4), lens=24)
    k.post(mist=(25, 120, (0.1, 0.09, 0.14), 0.3), bloom=0.8, bloom_threshold=1.0, vignette=0.35, saturation=1.15, contrast=12)
