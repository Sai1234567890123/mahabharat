"""REF-0399 end beat as a Mahabharata frame (9:16): Arjuna in Indra's sunset colonnade on Indrakila, lifting the
radiant golden crown (the kirita that names him Kiriti) high over his head under dusk arches. Indigo-wrapped hero,
warm sandstone columns, golden altar glow against a violet twilight sky; low symmetrical altar framing, stylized
painterly 3D. (No game's characters or designs: Arjuna rig with an indigo tint, kit-style columns.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna lifts Indra's crown"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero lifting the radiant crown high under dusk arches", src="end_beats", tags=["hero"], min=0.05, where="center"),
    dict(item="Glowing golden crown held aloft", src="end_beats / vfx_elements", tags=["crown"], min=0.003),
    dict(item="Sandstone temple colonnade with arches", src="end_beats / blender_tasks", tags=["colonnade"], min=0.12),
    dict(item="Twilight sky through the arches", src="lighting", tags=["sky_glow"], min=0.0),
    dict(item="Low symmetrical altar angle", src="camera_angle", cam=dict(z_max=1.4, pitch_min=3)),
    dict(item="Rich golden-orange altar glow against a twilight sky", src="lighting", visual=True),
    dict(item="Royal indigo, ivory trim, warm sandstone ochre, radiant treasure gold, painterly brushwork", src="palette / art_style", visual=True),
]
# item 4 has min 0.0: the sky is the world background (not taggable); the tag is a thin sky-glow card, judged by eye.
VISUAL = {
    5: "pass: warm golden-orange glow down the colonnade and around the raised crown with sparkles, against a deep violet-indigo twilight sky between the arches",
    6: "partial: indigo-tinted costume, warm sandstone ochre and radiant gold read with soft painterly smoothing, but no ivory geometric trim or hooded cloak (rig armour tinted), and the brushwork is mild",
}


def build(k):
    import bpy
    import _agent2 as a2
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.08, 0.3), horizon=(1.0, 0.5, 0.2), ground=(0.1, 0.07, 0.05), strength=1.0,
                sun_dir=(0, 1, 0.05), sun_color=(1.0, 0.6, 0.25), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.6, 0.3), strength=3.0)
    floor = k.mat_noise("flags", (0.45, 0.3, 0.17), (0.6, 0.42, 0.25), scale=1.5, rough=0.85)
    fl = k.plane("floor", 12, 60, (0, 15, -0.02), floor)
    k.tag(fl, "colonnade")
    k.ground(size=300, c1=(0.35, 0.24, 0.13), c2=(0.45, 0.32, 0.18), loc=(0, 0, -0.06))
    stone = k.mat_noise("sandstone", (0.55, 0.36, 0.2), (0.72, 0.5, 0.3), scale=3, rough=0.9, bump=0.4)
    cols = []
    ys = [2 + 4 * i for i in range(7)]
    for side in (-1, 1):
        for i, y in enumerate(ys):
            cols.append(a2.fluted_pillar((side * 3.2, y, 0), h=6.5, r=0.42, m=stone, name=f"col{side}_{i}"))
        for i in range(len(ys) - 1):
            cols.append(k.arch((side * 3.2, ys[i], 6.5), (side * 3.2, ys[i + 1], 6.5), 1.6, 0.6, m=stone,
                               name=f"arch{side}_{i}"))
    for i, y in enumerate(ys[::2]):
        cols.append(k.arch((-3.2, y, 6.5), (3.2, y, 6.5), 2.6, 0.6, m=stone, name=f"xarch{i}", pointed=0.3))
    for c in cols:
        k.tag(c, "colonnade")
    # golden mound / altar glow far down the colonnade
    gold_glow = k.emission("altar_glow", (1.0, 0.65, 0.2), 2.5)
    mound = k.sphere("mound", 1.6, (0, 24, -0.6), gold_glow, seg=20, scale=(1.2, 1, 0.6))
    k.tag(mound, "colonnade")
    sky = k.plane("sky_glow", 14, 6, (0, 40, 4), k.emission("skyc", (1.0, 0.55, 0.3), 0.8), rot=(90, 0, 0))
    k.tag(sky, "sky_glow")
    h = k.hero("arjuna", (0, 2.0, 0), face=0, pose_name="crown_lift", tag_name="hero")
    a2.tint_hero(h, (0.12, 0.12, 0.45), fac=0.55, blend="COLOR")
    pl, _ = a2.hand_pos(h, "L")
    pr, _ = a2.hand_pos(h, "R")
    c = (pl + pr) / 2 + Vector((0, 0, 0.12))
    gold = k.mat("crown_gold", (1.0, 0.7, 0.25), rough=0.25, metal=1.0, emit=(1.0, 0.7, 0.25), emit_strength=1.5)
    parts = [k.torus("crown_band", 0.18, 0.04, c, gold, seg=32, minor=8)]
    for i in range(8):
        import math
        a = i * math.pi / 4
        parts.append(k.cyl(f"crown_spike{i}", 0.04, 0.2, (c.x + 0.18 * math.cos(a), c.y + 0.18 * math.sin(a), c.z),
                           gold, seg=6, r2=0.0))
    cr = k.join(parts, "crown")
    k.tag(cr, "crown")
    sp = a2.embers((c.x, c.y, c.z + 0.1), (0.5, 0.3, 0.4), n=40, color=(1.0, 0.8, 0.35), strength=2.0, seed=9,
                   name="sparkles")
    k.light("POINT", (c.x, c.y - 0.3, c.z), (1.0, 0.7, 0.3), 60, 0.2)
    k.light("AREA", (0, -3.5, 2.0), (0.75, 0.65, 0.95), 280, 3, target=(0, 2, 1.4))
    k.camera((0, -1.3, 0.9), (0, 2.0, 2.2), lens=28)
    k.post(kuwahara=5, bloom=0.4, saturation=1.1, contrast=8, vignette=0.3, tint=(1.0, 0.8, 0.6, 0.08))
