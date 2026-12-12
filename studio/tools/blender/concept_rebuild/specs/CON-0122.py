"""CON-0122 Karna, Day 17: three-quarter heroic stance beside his chariot wheel sunk in the mud, deep burgundy banners
behind, low slate mist over the field, a radial gold solar halo behind him; cool misty fill with bronze-gold armour
highlights. Painterly anime/cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Beside the Sunken Wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna full-body / three-quarter hero stance", src="original_shot_description", tags=["karna"], min=0.03),
    dict(item="Chariot wheel sunk in the mud beside him", src="original_shot_description", tags=["wheel"], min=0.02),
    dict(item="Deep burgundy banners behind", src="original_shot_description / palette", tags=["banners"], min=0.03),
    dict(item="Low-lying ground mist", src="camera_plan / vfx_elements", tags=["mist"], min=0.05, where="bottom"),
    dict(item="Radial gold solar halo backlight", src="lighting / vfx_elements", tags=["halo"], min=0.01),
    dict(item="Slight low-angle heroic framing", src="camera_plan", cam=dict(z_max=1.3, pitch_min=0)),
    dict(item="Cool slate mist fill with warm bronze-gold highlights; burgundy, saffron, plum palette", src="lighting_plan / palette", visual=True),
    dict(item="Painterly cel-shaded anime illustration look, somber tragic mood", src="art_style / story_purpose", visual=True),
]
VISUAL = {6: "partial: cool slate sky and grey ground mist against bronze-gold wheel rim and Karna's gold armour, saffron-crimson costume; burgundy banners read mostly near-black and the mist is a speckled grey floor rather than soft rolling haze",
          7: "partial: posterize + ink gives a cel look and the lone figure by the sunken wheel under a gold halo carries the tragic tone, but the halo is a flat posterized yellow disc and nothing is brush-painted"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(122)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.16, 0.2), horizon=(0.42, 0.48, 0.52), ground=(0.15, 0.15, 0.16), strength=1.0)
    k.sun(azimuth=200, elevation=18, color=(1.0, 0.75, 0.4), strength=3.0)
    k.ground(size=400, c1=(0.2, 0.18, 0.16), c2=(0.3, 0.26, 0.22), scale=0.5, bump=0.5)
    cam = Vector((0.5, -4.6, 0.75))
    # Karna (rigged), three-quarter to camera
    k.hero("karna", (-0.5, 0, 0), face=-20, pose_name="braced")
    # the sunken wheel, tilted, half buried in a mud rut
    wood = k.mat("wood_m", (0.28, 0.16, 0.08), 0.7)
    bronze = k.mat("bronze_m", (0.75, 0.5, 0.22), 0.35, metal=1.0)
    w = k.wheel((1.3, 0.4, 0.45), r=1.15, spokes=12, m=wood, rim_m=bronze, face=70, name="wheel")
    w.rotation_euler[0] = math.radians(8)
    k.tag(w, "wheel")
    k.tag(k.sphere("rut", 1.6, (1.3, 0.4, -0.05), k.mat("mud_m", (0.12, 0.09, 0.07), 0.4), seg=20, scale=(1.2, 0.8, 0.12)), "mud")
    # wrecked chariot body behind the wheel
    k.tag(k.kit("krk_chariot_wreck", (4.5, 8.0, 0), 205, 1.0), "chariot")
    # burgundy banners on tall poles behind him, some leaning
    pole = k.mat("pole_m", (0.12, 0.09, 0.07), 0.6)
    burg = k.mat("burgundy_m", (0.45, 0.04, 0.09), 0.6, spec=0.2)
    for i, (x, y, lean) in enumerate([(-3.2, 5, -4), (-1.8, 7, 3), (0.4, 9, -2), (2.4, 6.5, 6), (-5.0, 9, 8), (5.0, 10, -5)]):
        p = k.cyl(f"bpole{i}", 0.05, 7.5, (x, y, 0), pole, seg=8)
        p.rotation_euler[1] = math.radians(lean)
        pts = [(x + 0.05, y, 7.2 - j * 0.6) for j in range(8)]
        f = k.ribbon(f"banner{i}", [(px + j * 0.08 * (1 if i % 2 else -1) + 0.65, py + math.sin(j) * 0.15, pz) for j, (px, py, pz) in enumerate(pts)],
                     [1.25] * 8, burg, up=(0, 1, 0))
        k.tag(p, "banners"); k.tag(f, "banners")
    # radial gold halo behind his head (start beat)
    k.tag(k.halo((-0.5, 1.2, 1.75), 0.75, color=(1.0, 0.72, 0.3), strength=0.7, face_to=tuple(cam), rays=16, name="halo"), "halo")
    # low slate mist banks
    mm = k.glow_falloff("mist_m", (0.36, 0.42, 0.48), 0.7, 1.6)
    M = [k.sphere(f"mist{i}", rnd.uniform(1.5, 3.0), (rnd.uniform(-7, 7), rnd.uniform(-1.5, 8), -0.15), mm, seg=16, scale=(2.2, 1.2, 0.22))
         for i in range(16)]
    mo = k.join(M, "mist"); mo.visible_shadow = False
    k.tag(mo, "mist")
    k.tag(k.motes((0, 1, 2), (5, 3, 2), n=40, r=(0.008, 0.015), color=(1.0, 0.6, 0.25), strength=4, seed=2, name="embers"), "embers")
    # cool mist fill from the front-left, warm bronze rim from behind
    k.light("AREA", (-5, -5, 3), color=(0.55, 0.7, 0.85), energy=500, size=6, target=(0, 0, 1.2))
    k.light("AREA", (1.5, 4, 3.5), color=(1.0, 0.7, 0.35), energy=700, size=2, target=(0, 0, 1.4))
    k.camera(tuple(cam), (0.35, 0, 1.25), lens=32)
    k.post(mist=(10, 60, (0.42, 0.48, 0.52), 0.5), bloom=0.2, posterize=10, ink=0.8, vignette=0.3, saturation=1.05, contrast=8)
