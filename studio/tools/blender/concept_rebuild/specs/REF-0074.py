"""REF-0074 (reel: war-elephant charge smashed down in a sunset desert battle, golden slash arcs, dust shockwave) as a
Mahabharata frame: Bhagadatta's war elephant Supratika charges out of the golden dust at Kurukshetra, and Bhima (the
Karna rig standing in, no Bhima rig) braces in the foreground with his golden gada swung high, a curved golden slash
ribbon trailing the blow. A radial dust shockwave rolls out from the elephant's feet, crimson embers drift, the two
armies clash as silhouettes in the haze behind. Warm amber sunset rim light through thick dust, low heroic Dutch
angle. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima braces against Supratika's charge in the golden dust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armoured war elephant (Supratika) charging, huge in frame", src="start_beats / mahabharata_application",
         tags=["elephant"], min=0.08),
    dict(item="Bhima braced with his golden gada swung high", src="mahabharata_application / blender_tasks",
         tags=["bhima"], min=0.03),
    dict(item="Curved golden slash ribbon on the weapon arc", src="vfx_elements / art_style", tags=["slash"],
         min=0.004),
    dict(item="Radial ground dust shockwave and swirling battle dust", src="vfx_elements / atmosphere",
         tags=["dust"], min=0.03),
    dict(item="Drifting crimson battle embers", src="vfx_elements / palette", tags=["embers"], min=0.001),
    dict(item="Armies clashing in the hazy distance", src="start_beats / shot_scale", tags=["army"], min=0.005),
    dict(item="Low heroic angle emphasising elephant scale, Dutch tilt", src="camera_angle",
         cam=dict(pitch_min=5, z_max=1.5)),
    dict(item="Warm golden-amber sunset rim light through thick dust; gold, terracotta, charcoal, ochre sky",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: warm amber sunset haze, burnished gold gada and terracotta sand read well with crimson embers; dust is a uniform ochre fog rather than swirling storm and the slash ribbon reads pale cream, not orange-white; charcoal armour only on the elephant",
}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent1 as A
    rnd = random.Random(74)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.3, 0.16), horizon=(1.0, 0.62, 0.3), ground=(0.3, 0.18, 0.1), strength=1.2,
                sun_dir=(0.25, 1.0, 0.12), sun_color=(1.0, 0.7, 0.35), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=165, elevation=9, color=(1.0, 0.66, 0.32), strength=4.5, angle=3)
    k.ground(c1=(0.3, 0.17, 0.09), c2=(0.45, 0.27, 0.14), scale=0.5, bump=0.2)

    # Supratika: war elephant charging toward the hero / camera
    eloc = Vector((1.9, 3.6, 0))
    ele = k.kit("krk_war_elephant", tuple(eloc), face=-30, scale=1.15)
    k.tag(ele, "elephant")
    # Bhagadatta: a dark rider silhouette in the howdah
    rider = k.kit("krk_kaurava_soldier", tuple(eloc + Vector((0.0, 0.6, 4.1))), face=-30, scale=0.8)
    k.tag(rider, "elephant")

    # Bhima: braced, gada high over his right shoulder, facing the elephant
    h = k.hero("karna", (-0.75, -3.7, 0), face=140, pose_name="braced", tag_name="bhima")
    for s in "LR":
        arm(h, s, (0.35, 0.05, 0.9), (-0.35, 0.15, 0.92), (-0.35, 0.25, 0.9))
    h.fingers("L", 85)
    h.fingers("R", 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((-1.4, -1.2, 2.3))
    gold = k.mat("gada_gold", (0.85, 0.6, 0.18), 0.3, 1.0)
    fwd = Vector((0.64, 0.77, 0))
    gd = A.gada(k, tuple(hand), 1.6, gold, dir=tuple((Vector((0, 0, 1)) - fwd * 0.55).normalized()))
    k.tag(gd, "bhima")

    # golden slash ribbon: the arc the gada will travel, from behind his head down toward the elephant
    head_end = Vector(hand) + (Vector((0, 0, 1)) - fwd * 0.55).normalized() * 1.4
    pts, ws = [], []
    for i in range(17):
        t = i / 16
        a = math.radians(-20 + 150 * t)
        p = Vector(hand) + fwd * (math.sin(a) * 1.6) + Vector((0, 0, math.cos(a) * 1.6)) + Vector((0.25, -0.2, 0)) * t
        pts.append(p)
        ws.append(0.02 + 0.42 * math.sin(math.pi * t) ** 0.7)
    sl = k.ribbon("slash", pts, ws, k.glow_falloff("slash_m", (1.0, 0.72, 0.25), 1.5, 0.7), up=(0, -1, 0))
    sl.visible_shadow = False
    k.tag(sl, "slash")
    core = k.ribbon("slash_core", pts[3:14], [w * 0.25 for w in ws[3:14]], k.emission("slash_core_m", (1.0, 0.9, 0.7), 4.0),
                    up=(0, -1, 0))
    core.visible_shadow = False
    k.tag(core, "slash")

    # dust: radial shockwave ring of puffs around the elephant's feet + rolling banks behind
    dust_m = k.glow_falloff("dust_m", (0.85, 0.5, 0.25), 1.0, 1.6)
    D = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.1, 0.1)
        r = rnd.uniform(2.8, 3.6)
        D.append(k.sphere(f"puff{i}", rnd.uniform(0.45, 0.8), tuple(eloc + Vector((math.cos(a) * r, math.sin(a) * r, 0.15))),
                          dust_m, seg=16, scale=(1.4, 1.4, 0.7)))
    for i in range(10):
        D.append(k.sphere(f"bank{i}", rnd.uniform(2.5, 4.0), (rnd.uniform(-10, 12), rnd.uniform(14, 20), 0.5), dust_m,
                          seg=16, scale=(1.6, 1.0, 0.8)))
    dd = k.join(D, "dust")
    dd.visible_shadow = False
    k.tag(dd, "dust")
    ring = k.torus("shock_ring", 3.0, 0.05, tuple(eloc + Vector((0, 0, 0.05))), k.emission("ring_m", (1.0, 0.75, 0.4), 2.5),
                   seg=96, minor=6)
    ring.visible_shadow = False
    k.tag(ring, "dust")

    # embers + splinters
    em = A.embers(k, (0.3, 0.0, 2.2), (3.5, 4.0, 2.0), n=220, color=(1.0, 0.3, 0.06), strength=8.0, seed=4,
                  length=(0.08, 0.22), width=(0.025, 0.045))
    k.tag(em, "embers")

    # armies clashing far behind in the dust
    sil = k.silhouette_mat() if hasattr(k, "silhouette_mat") else None
    army = k.soldier_line(-14, 14, 22, 26, kind="krk_kaurava_soldier", m=sil, seed=2, face=10)
    army += k.soldier_line(-12, 12, 20, 18, kind="krk_pandava_archer", m=sil, seed=3, face=190)
    army.append(k.kit("krk_war_elephant", (-9, 26, 0), face=40, m=sil))
    for o in army:
        k.tag(o, "army")

    # warm fill on the near faces so the subjects are not pure silhouettes
    k.light("AREA", (-4.0, -6.0, 3.0), color=(1.0, 0.72, 0.45), energy=900, size=4.0, target=(0, 2, 2))

    k.camera((-0.2, -7.6, 0.7), (0.15, 1.5, 2.75), lens=24, roll=-7)
    k.post(mist=(14.0, 50.0, (0.95, 0.6, 0.32), 0.4), bloom=0.6, saturation=1.1, contrast=10, vignette=0.35,
           tint=(1.0, 0.75, 0.5, 0.12))
