"""CON-0277 Stylized 3D game combat isolation (Bhima gada slam / Duryodhana mace lunge): elevated 3/4 isometric
action framing of an armored warrior slamming a heavy golden gada onto a neutral light-grey cyclorama floor,
shattering procedural dark-slate rock decals with a stark black-ink weapon smear arc and cyan impact flare."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Combat Isolation: Heavy Gada Slam on Neutral Grey Cyclorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body armored warrior in heavy downward slam pose", src="original_shot_description / story_purpose", tags=["warrior"], min=0.03),
    dict(item="Heavy golden gada slamming into the ground", src="story_purpose", tags=["gada"], min=0.006),
    dict(item="Procedural broken-rock impact decals and fractured slabs", src="original_shot_description", tags=["debris"], min=0.025),
    dict(item="Stark black-ink weapon smear arc and icy-cyan impact ribbons", src="style vfx_elements", tags=["smear"], min=0.01),
    dict(item="Uncluttered neutral light-grey studio cyclorama floor", src="original_shot_description / lighting_plan", tags=["floor"], min=0.45),
    dict(item="Elevated three-quarter isometric combat camera", src="camera_plan / style", cam=dict(z_min=3.0, pitch_max=-20)),
    dict(item="Clean three-point studio greybox lighting casting crisp directional ground shadow on neutral grey stage", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(277)
    k.render_setup(samples=20, style="3d", exposure=0.15)
    k.world_sky(zenith=(0.45, 0.47, 0.5), horizon=(0.56, 0.58, 0.6), ground=(0.42, 0.43, 0.45), strength=1.1)
    k.sun(azimuth=45, elevation=58, color=(1.0, 0.98, 0.94), strength=3.4, angle=6)
    # seamless neutral light-grey cyclorama floor + curved backdrop
    cyc_m = k.mat("studio_grey", (0.46, 0.47, 0.49), rough=0.85)
    fl = [k.plane("studio_floor", 60, 60, (0, 4, 0), cyc_m), k.plane("studio_back", 60, 30, (0, 18, 12), cyc_m, rot=(78, 0, 0))]
    for o in fl:
        k.tag(o, "floor")
    # armored warrior in heavy slam pose
    slate_armor = k.mat_noise("slate_armor", (0.14, 0.16, 0.2), (0.3, 0.34, 0.4), scale=8.0, rough=0.35, metal=0.75)
    k.hero("karna", (-0.25, 0.35, 0.0), -30, "sword_draw", scale=1.06, tag_name="warrior", silhouette=slate_armor)
    # heavy golden gada slamming onto the impact crater
    gold_m = k.mat("slam_gada_gold", (0.85, 0.62, 0.2), rough=0.25, metal=0.92)
    gd = k.kit("krk_gada", (0.72, -0.35, 0.15), face=-30, scale=1.65, m=gold_m)
    gd.rotation_euler = (math.radians(-68), math.radians(15), math.radians(-30))
    k.tag(gd, "gada")
    # procedural broken-rock fracture slabs radiating from the impact
    rock_m = k.mat_noise("fracture_rock", (0.12, 0.13, 0.15), (0.28, 0.3, 0.33), scale=3.0, rough=0.75, bump=0.6)
    debris = []
    cx, cy = 0.85, -0.45
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.15, 0.15)
        r = rnd.uniform(0.55, 1.55)
        slab = k.box(f"slab{i}", (rnd.uniform(0.32, 0.65), rnd.uniform(0.25, 0.5), rnd.uniform(0.08, 0.18)),
                     (cx + math.cos(a) * r, cy + math.sin(a) * r, 0.05 + rnd.uniform(0.0, 0.12)),
                     rock_m, rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), math.degrees(a)))
        debris.append(slab)
    for o in debris:
        k.tag(o, "debris")
    # stark black-ink weapon smear arc + icy-cyan impact ribbons
    ink_m = k.silhouette_mat("ink_smear", (0.015, 0.015, 0.02))
    smear_arc = k.ribbon("gada_smear", [(-0.8, 0.8, 2.35), (0.0, 0.4, 2.55), (0.75, -0.05, 1.85), (0.95, -0.42, 0.35)],
                         [0.06, 0.38, 0.48, 0.18], ink_m, up=(0, 1, 0))
    cyan_rings = k.shock_rings((cx, cy, 0.04), (0.9, 1.65), color=(0.25, 0.88, 1.0), strength=8.0, thick=0.05, name="impact_cyan")
    for o in [smear_arc] + cyan_rings:
        o.visible_shadow = False
        k.tag(o, "smear")
    k.light("AREA", (-4.0, -4.0, 5.5), color=(0.95, 0.97, 1.0), energy=650, size=3.5, target=(0, 0, 1.0))
    k.light("AREA", (4.0, 3.0, 4.5), color=(0.75, 0.88, 1.0), energy=380, size=4.0, target=(0, 0, 1.0))
    k.camera((-4.2, -4.6, 4.3), (0.25, 0.0, 0.75), lens=44)
    k.post(bloom=0.35, bloom_threshold=1.3, vignette=0.18, contrast=8, saturation=1.02)
