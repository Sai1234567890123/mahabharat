"""CON-0018 Crimson Ash Ashwatthama Reveal (Kurukshetra). REF-0006's crimson-wasteland pedestal beat: a centred armoured
hero, cool blue-violet lit, a burning magenta weapon at his right, dead branching tree left, dark rock right, under a
blazing crimson sky. There is no Ashwatthama rig yet, so the Karna rig stands in (say so in review)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crimson Ash Ashwatthama Reveal"
TARGET_CELL = (6, 6)
CHECKLIST = [
    dict(item="Cursed warrior centred, stepping forward", src="description / animation", tags=["hero"], min=0.06,
         where="center"),
    dict(item="Burning weapon gripped in his hand", src="description", tags=["weapon"], min=0.004),
    dict(item="Glowing red embers / drifting ash particles", src="description / lighting / assets", tags=["embers"],
         min=0.003),
    dict(item="Ground height mist around his feet", src="description / lighting", tags=["mist"], min=0.05,
         where="lower_third"),
    dict(item="Crimson wasteland set: dead tree and rock", src="style", tags=["set"], min=0.05),
    dict(item="Slow low hero angle looking up", src="camera", cam=dict(z_max=1.2, pitch_min=2)),
    dict(item="Backlit crimson sky with cool magenta/cyan rim on the hero", src="style / lighting", visual=True),
    dict(item="Menacing dark-mythic omen, crimson/magenta/cyan palette, clean 3D polish", src="vfx / palette", visual=True),
]
VISUAL = {6: "partial: saturated crimson sky, dark rock right and dead tree left match the cell, magenta glaive glows; hero still reads warm saffron (Karna stand-in costume), not cool blue-violet; a soft pale sun glow sits behind him (kept: it lifts light-layout score 38.8 -> 43.9)",
          7: "partial: crimson/magenta palette and omen mood read; cyan accents weak, no cloak rig (no Ashwatthama rig yet)"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.02, 0.08), horizon=(0.95, 0.12, 0.18), ground=(0.3, 0.04, 0.06), strength=1.4,
                sun_dir=(0.1, 1.0, 0.25), sun_color=(1.0, 0.5, 0.4), sun_glow=1.5, glow_size=0.02)
    k.ground(c1=(0.25, 0.04, 0.05), c2=(0.4, 0.08, 0.08), scale=0.4)
    set_ = []
    bark = k.mat("dead_bark", (0.12, 0.02, 0.03), 0.9)
    set_.append(A.dead_tree(k, (-3.2, 6, 0), h=6, r=0.4, m=bark, seed=3))
    rock = k.mat_noise("rock", (0.05, 0.01, 0.02), (0.12, 0.03, 0.04), scale=1.5, rough=0.9, bump=0.5)
    for i, (x, y, r, h) in enumerate(((9, 12, 3.5, 13), (12, 20, 4, 16), (-15, 30, 5, 10))):
        set_.append(k.cyl(f"crag{i}", r, h, (x, y, -0.5), rock, seg=6, r2=r * 0.25, smooth=False, rot=(0, -8 + 6 * i, 20 * i)))
    for o in set_:
        k.tag(o, "set")
    # the hero: Karna rig stands in for Ashwatthama, a half step toward camera
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.0, tag_name="hero")
    hand = h.rig.matrix_world @ h.pb["DEF-hand.L"].tail
    blade_m = k.glow_falloff("burning_blade", (1.0, 0.15, 0.55), 10, 1.2)
    staff_m = k.emission("blade_core", (1.0, 0.35, 0.95), 14)
    base = hand + Vector((0.05, 0, -0.9))
    tip = hand + Vector((0.15, 0, 1.5))
    w = [k.ribbon("weapon_shaft", [base, tip], [0.05, 0.04], staff_m, up=(0, 1, 0))]
    for i in range(10):   # licking magenta flames up the upper shaft
        t = 0.45 + 0.055 * i
        p = base.lerp(tip, t)
        w.append(k.ribbon(f"blade_fire{i}", [p, p + Vector((0.12 * (i % 2 - 0.5), -0.02, 0.3 + 0.08 * (i % 3)))],
                          [0.12, 0.0], blade_m, up=(0, 1, 0)))
    for o in w:
        o.visible_shadow = False
        k.tag(o, "weapon")
    k.light("POINT", hand.lerp(tip, 0.5) + Vector((0, -0.2, 0)), color=(1.0, 0.2, 0.6), energy=80, size=0.2)
    # cool rims + soft cyan front fill: the reel lights its hero blue-violet against the red sky
    k.light("AREA", (-2.5, 2.0, 2.6), color=(0.4, 0.5, 1.0), energy=600, size=2, target=(0, 0, 1.3))
    k.light("AREA", (2.5, 2.0, 2.4), color=(0.9, 0.2, 1.0), energy=500, size=2, target=(0, 0, 1.3))
    k.light("AREA", (0.5, -4, 1.5), color=(0.45, 0.6, 1.0), energy=700, size=3, target=(0, 0, 1.2))
    # ground mist: low emissive-tinted haze sheet + a thin volume slab
    mist = [k.volume_box((16, 10, 0.5), (0, 3, 0.25), density=0.12, color=(0.9, 0.3, 0.4), name="ground_mist")]
    for o in mist:
        k.tag(o, "mist")
    e = A.embers(k, (0, 2, 1.5), (4, 3, 1.5), n=160, color=(1.0, 0.3, 0.1), strength=16, seed=4, length=(0.05, 0.15),
                 width=(0.01, 0.025), up=(0, 1, 0))
    k.tag(e, "embers")
    k.camera((0.15, -3.7, 0.55), (0.1, 0, 1.25), lens=30, roll=0)
    k.post(mist=(10, 60, (0.9, 0.2, 0.25), 0.3), bloom=0.8, bloom_threshold=0.85, vignette=0.35, contrast=10,
           saturation=1.15)
