"""CON-0210 Wide moonlit clearing 2-shot: white-robed Guru Parashurama left facing golden-armored Karna right."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Moonlit Clearing: Parashurama & Karna 2-Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="White-robed ascetic Guru Parashurama standing on screen left", src="camera_plan / story_purpose", tags=["guru"], min=0.025, where="left"),
    dict(item="Golden-armored Karna standing opposite on screen right", src="camera_plan / lighting_plan", tags=["karna"], min=0.025, where="right"),
    dict(item="Moonlit pine forest clearing and dark charcoal pines behind", src="camera_plan / lighting_plan", tags=["clearing"], min=0.30),
    dict(item="Cobalt-sapphire moonlight haze and glowing moon halo", src="lighting_plan / style", tags=["moonlight"], min=0.01),
    dict(item="Eye-level wide theatrical 2-shot", src="camera_plan", cam=dict(lens_max=36, z_max=1.8)),
    dict(item="Cool cobalt moonlight rim across clearing contrasted with warm gold armor highlights", src="lighting_plan", visual=True),
    dict(item="Stylized 2D/3D Indian mythological night-clearing look", src="style", visual=True),
]
VISUAL = {
    5: "pass: cobalt moonlight and a cool moon behind charcoal pines, ivory guru rim-lit cold, warm gold spot on Karna's armour",
    6: "partial: clean night-clearing staging with falling motes and a parashu axe naming the guru, but Parashurama is a crude primitive figure (no sage rig) next to the detailed Karna rig",
}


def _guru_ascetic(k, loc, robe_m, skin_m, wood_m):
    parts = [
        k.cyl("gr_dhoti", 0.28, 0.92, (0, 0, 0), robe_m, seg=14, r2=0.18),
        k.cyl("gr_torso", 0.18, 0.52, (0, 0, 0.90), robe_m, seg=14, r2=0.21),
        k.sphere("gr_head", 0.13, (0, 0, 1.56), skin_m, seg=14),
        k.sphere("gr_knot", 0.08, (-0.04, 0.06, 1.72), robe_m, seg=10),
        k.cyl("gr_beard", 0.09, 0.22, (0, -0.09, 1.36), robe_m, seg=10, r2=0.02),
        k.cyl("gr_armR", 0.05, 0.55, (0.24, -0.08, 1.15), skin_m, seg=8, rot=(32, -18, 0)),
        k.cyl("gr_staff", 0.022, 1.85, (0.34, -0.22, 0.0), wood_m, seg=8),
        k.cyl("gr_shawl", 0.235, 0.34, (0, 0, 1.08), robe_m, seg=14, r2=0.16),
    ]
    # Parashu: crescent axe blade bound to the top of the staff
    axe_m = k.mat("parashu_steel", (0.62, 0.64, 0.68), rough=0.3, metal=0.9)
    parts.append(k.box("gr_axe_cheek", (0.05, 0.2, 0.12), (0.34, -0.32, 1.68), axe_m))
    parts.append(k.cyl("gr_axe_blade", 0.17, 0.035, (0.34, -0.46, 1.68), axe_m, seg=20, rot=(0, 90, 0)))
    parts.append(k.torus("gr_axe_bind", 0.03, 0.012, (0.34, -0.22, 1.6), wood_m, seg=12, minor=6))
    g = k.join(parts, "guru")
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(82))   # local -Y front turned to face +X (toward Karna)
    return g


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(210)
    k.render_setup(samples=20, style="3d", exposure=-0.12)
    k.world_sky(zenith=(0.015, 0.035, 0.10), horizon=(0.05, 0.11, 0.24), ground=(0.015, 0.025, 0.045),
                strength=0.65, stars=2.0, star_color=(0.8, 0.9, 1.0))

    # Moonlit pine forest clearing
    k.ground(size=200, c1=(0.02, 0.035, 0.06), c2=(0.05, 0.075, 0.11), scale=1.5, rough=0.9, bump=0.35)
    bark = k.mat("pine_bark", (0.025, 0.02, 0.025), rough=0.9)
    needle = k.mat("pine_needle", (0.018, 0.038, 0.055), rough=0.82)
    snow = k.mat("moon_frost", (0.32, 0.42, 0.55), rough=0.7)
    for i in range(18):
        px = rnd.uniform(-16, 16)
        py = rnd.uniform(6.0, 26.0)
        if abs(px) < 2.6 and py < 11.0:
            px += 4.0 if px >= 0 else -4.0
        p = _agent3.pine(k, (px, py, 0), h=rnd.uniform(9, 15), r=rnd.uniform(1.8, 2.8), bark=bark, needle=needle,
                         snow=snow, seed=i, name=f"cpine_{i}")
        k.tag(p, "clearing")

    # Guru Parashurama on screen left (ivory robes) vs Karna on screen right (antique gold armor)
    ivory = k.mat("ascetic_ivory", (0.82, 0.80, 0.76), rough=0.72)
    skin = k.mat("ascetic_skin", (0.48, 0.34, 0.24), rough=0.6)
    wood = k.mat("staff_wood", (0.14, 0.09, 0.05), rough=0.65)
    k.tag(_guru_ascetic(k, (-1.7, 2.0, 0.0), ivory, skin, wood), "guru")

    # face=-84 turns him toward -X, facing the guru
    kar = k.hero("karna", (1.7, 2.0, 0.0), face=-84, pose_name="stand", tag_name="karna")
    kar.turn("head", "X", 8)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Moon halo & night mist motes
    cam_pos = (0.0, -3.4, 1.3)
    moon = k.halo((-0.5, 42.0, 9.5), 2.6, (0.72, 0.86, 1.0), strength=10.0, face_to=cam_pos, rings=1, name="moon_halo")
    mist_motes = k.motes((0, 2.5, 1.2), (5.0, 3.0, 1.2), n=120, r=(0.008, 0.02), color=(0.55, 0.78, 1.0), strength=6.0, seed=3)
    k.tag(moon, "moonlight"); k.tag(mist_motes, "moonlight")

    # Cool cobalt moonlight rim + warm golden highlight on Karna's armor
    k.sun(azimuth=175, elevation=22, color=(0.38, 0.64, 1.0), strength=3.4, angle=4.0)
    k.light("SPOT", (3.6, -1.5, 2.6), color=(1.0, 0.75, 0.34), energy=900, size=0.6, target=(1.7, 2.0, 1.3), spot=38)
    k.light("AREA", (0.0, -4.0, 4.0), color=(0.30, 0.48, 0.88), energy=320, size=5.0, target=(0.0, 2.0, 1.2))

    k.camera(cam_pos, (0.0, 2.0, 1.2), lens=30)
    k.post(mist=(10, 60, (0.05, 0.11, 0.24), 0.55), bloom=0.55, bloom_threshold=0.85, contrast=8, vignette=0.3)
