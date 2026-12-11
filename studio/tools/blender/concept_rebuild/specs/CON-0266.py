"""CON-0266 Gita Upadesha / Vishwaroopa blocking: low-angle reverse from behind Arjuna's chariot and horses, dark
foreground silhouettes on the ochre plain, the colossal cloud-borne cosmic Krishna filling the sky with a cyan-coral
energy portal at his chest shooting prismatic shafts through towering cumulus. Painterly epic look."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishvarupa above the Halted Chariot"
CHECKLIST = [
    dict(item="Dark foreground chariot silhouette (seen from behind)", src="description / story", tags=["chariot"], min=0.03, where="bottom"),
    dict(item="Horse team silhouettes ahead of the chariot", src="description / assets", tags=["horses"], min=0.006),
    dict(item="Arjuna standing in the chariot, dark silhouette", src="description", tags=["arjuna"], min=0.002),
    dict(item="Colossal cosmic manifestation filling the sky", src="story / description", tags=["vishvarupa"], min=0.12),
    dict(item="Cyan-coral energy portal glowing at the chest", src="lighting", tags=["portal"], min=0.01),
    dict(item="Prismatic light shafts through towering cumulus", src="lighting / vfx", tags=["clouds", "rays"], min=0.02),
    dict(item="Low-angle reverse wide looking up from behind the chariot", src="camera", cam=dict(z_max=2.0, pitch_min=10, lens_max=30)),
    dict(item="Silhouetted foreground vs brilliant celestial backlight with rose-peach cloud rims", src="lighting / style", visual=True),
    dict(item="Ochre plain, obsidian silhouettes, sky-blue/coral energy, bronze-gold arms; painterly finish", src="palette / style", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "partial: obsidian chariot/horse silhouettes against a brilliant cyan core with coral ring and prismatic shafts; the cumulus barely reads (soft washes only) so the rose-peach cloud rims are missing and the deity stands on the plain rather than borne on clouds",
          8: "partial: obsidian silhouettes, cyan/coral energy, bronze-gold armlets and kuwahara softening read; the plain is grey-green not dusty ochre, the extra pair of gold arms is lost behind the portal glow"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(66)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.18, 0.3), horizon=(0.7, 0.55, 0.45), ground=(0.3, 0.2, 0.1), strength=1.0,
                sun_dir=Vector((0.0, 0.9, 0.45)).normalized(), sun_color=(1.0, 0.8, 0.65), sun_glow=3.0, glow_size=0.05)
    k.sun(azimuth=180, elevation=30, color=(1.0, 0.82, 0.65), strength=2.5, angle=3.0)
    g = k.ground(c1=(0.2, 0.13, 0.06), c2=(0.32, 0.22, 0.11), scale=0.5, rough=0.95, bump=0.3)
    cam = Vector((4.5, -16.0, 1.9))
    # colossal Krishna rising out of the clouds (bronze-gold arms raised)
    V = Vector((0, 480, -200))
    S = 330.0
    kr = k.hero("krishna", tuple(V), face=0, pose_name="arms_raised", scale=S, tag_name="vishvarupa")
    gold = k.mat("divine_bronze", (0.75, 0.5, 0.22), 0.3, metal=0.8)
    bpy.context.view_layer.update()
    neck = a4.head_point(kr, 0.0)
    for sx in (-1, 1):
        for j, (dx, dz) in enumerate(((60, 40), (95, -20))):
            arm = a4.tube(k, [neck + Vector((sx * 25, 10, -30)), neck + Vector((sx * dx * 0.6, 0, dz * 0.3 - 40)), neck + Vector((sx * dx, -10, dz))],
                          14, 8, gold, name=f"arm{sx}{j}")
            k.tag(arm, "vishvarupa")
    chest = neck + Vector((0, -60, -60))
    portal = k.halo(tuple(chest), 55, color=(0.5, 0.9, 1.0), strength=10, face_to=cam, rings=3, rays=0, name="portal")
    coral = k.halo(tuple(chest + Vector((0, 5, 0))), 90, color=(1.0, 0.5, 0.4), strength=3, face_to=cam, rings=1, name="coral")
    k.tag(portal, "portal"); k.tag(coral, "portal")
    k.light("POINT", tuple(chest + Vector((0, -40, 0))), color=(0.6, 0.9, 1.0), energy=4e6, size=30)
    for j, col in enumerate(((0.6, 0.9, 1.0), (1.0, 0.6, 0.5), (1.0, 0.9, 0.55), (0.75, 0.6, 1.0))):
        for o in k.light_rays(tuple(chest + Vector((0, -30, 0))), tuple(chest + Vector((0, -400, 0))), n=5, length=500, spread=55,
                              width=(4, 16), color=col, strength=0.3, seed=11 + j, name=f"prism{j}"):
            k.tag(o, "rays")
    # towering cumulus, rose-peach rims, around his waist and shoulders
    for i in range(14):
        p = Vector((rnd.uniform(-420, 420), rnd.uniform(330, 420), rnd.uniform(-20, 110)))
        c = k.disc(f"cumulus{i}", rnd.uniform(50, 110), tuple(p),
                   a4.soft_glow(f"cum{i}", rnd.choice(((1.0, 0.72, 0.6), (0.95, 0.6, 0.55), (0.55, 0.6, 0.75))), rnd.uniform(1.0, 1.8), 1.2,
                                noise=1.0), rot=(90, 0, 0))
        c.rotation_euler = (p - cam).to_track_quat("Z", "Y").to_euler()
        c.visible_shadow = False
        k.tag(c, "clouds")
    # foreground chariot, horses and Arjuna as dark silhouettes, seen from behind
    sil = k.silhouette_mat("fg_sil", (0.03, 0.02, 0.015))
    ch = k.kit("krk_arjuna_chariot", (0, -6.5, 0), 180, m=sil)
    k.tag(ch, "chariot")
    ht = k.kit("krk_horse_team_dark", (0, -1.0, 0), 180, m=sil)
    k.tag(ht, "horses")
    ar = k.kit("krk_pandava_archer", (0.2, -6.8, 1.25), 180, scale=1.3, m=sil)
    k.tag(ar, "arjuna")
    k.soldier_line(-150, -25, 40, 50, kind="krk_pandava_archer", m=k.silhouette_mat("army", (0.12, 0.08, 0.05)), seed=1, face=180)
    k.soldier_line(25, 150, 45, 50, kind="krk_kaurava_soldier", m=k.silhouette_mat("army2", (0.12, 0.08, 0.05)), seed=2)
    k.camera(tuple(cam), (0, 250, 85), lens=22)
    k.post(mist=(80, 600, (0.62, 0.5, 0.42), 0.3), kuwahara=5, bloom=0.7, bloom_threshold=0.9, vignette=0.3, contrast=8, saturation=1.1)
