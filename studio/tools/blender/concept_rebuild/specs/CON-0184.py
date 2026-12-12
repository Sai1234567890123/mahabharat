"""CON-0184 STORY: Krishna revealing the universe in his form. Chest-up cosmic portrait, centred and symmetrical, his
body a translucent indigo-violet galaxy with star clusters, an open upturned palm extended toward the lens, warm
champagne-gold star bokeh blooming behind his shoulders and crown, silver-white rim. (Shiva in the source; our cast has
no Shiva rig, and the Mahabharata application names Krishna's revelation, so Krishna wears the cosmic body.)"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "STORY: Cosmic Palm Revelation"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Deity framed chest-up, centred (Krishna in cosmic form)", src="description / camera", tags=["krishna"], min=0.15,
         where="center"),
    dict(item="Open upturned palm extended toward camera with a galaxy in it", src="description", tags=["palm_galaxy"], min=0.003),
    dict(item="Warm champagne-gold star bokeh behind the shoulders", src="lighting / vfx", tags=["bokeh"], min=0.01),
    dict(item="Crown halo / crescent glow", src="lighting / style", tags=["halo"], min=0.01),
    dict(item="Eye-level symmetrical centred framing with shallow depth of field", src="camera", cam=dict(dof=True, lens_min=45)),
    dict(item="Translucent galaxy body: indigo / violet nebula veins glowing from inside, silver-white rim", src="lighting / vfx",
         visual=True),
    dict(item="Cosmic indigo, periwinkle-violet, obsidian space, champagne gold: calm benevolent awe", src="palette / story",
         visual=True),
]
VISUAL = {5: "partial: indigo/violet noise-glow body with star specks and cool rim, palm galaxy in his hand; the galaxy veins read as lumpy marble rather than translucent nebula anatomy and the face detail is lost", 6: "pass: obsidian space, periwinkle-violet body, champagne-gold bokeh orbs and halo behind the crown: calm and benevolent. Krishna in cosmic form replaces Shiva (no Shiva rig); the crescent is a small emissive arc on the crown"}


def build(k):
    import bpy
    import random
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent3 as B
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.002, 0.012), horizon=(0.01, 0.006, 0.03), strength=1.0, stars=0.6)
    # cosmic body: emissive indigo / violet noise, a little translucent, plus glossy rim from lights
    body = B.noise_emission_mat("cosmic_body", (0.05, 0.03, 0.25), (0.55, 0.35, 1.0), strength=1.6, scale=5.0, alpha=1.0,
                                lo=0.3, hi=0.8)
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand", silhouette=body)
    arm(h, "R", (0.25, -0.45, -0.85), (-0.1, -0.95, 0.25), (-0.05, -0.95, 0.15), palm=(0, 0, 1))
    arm(h, "L", (0.3, -0.1, -0.95), (0.4, -0.5, 0.5), (0.3, -0.4, 0.8))
    h.fingers("R", 10, spread=15); h.fingers("L", 30)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "krishna")
    hr, _ = A.hand_pos(h, "R")
    # tiny galaxy above the palm
    gal = k.disc("palm_galaxy", 0.08, tuple(hr + Vector((0, -0.05, 0.08))), k.glow_falloff("gal_m", (0.8, 0.7, 1.0), 6, 1.0),
                 rot=(70, 0, 0), seg=32)
    k.tag(gal, "palm_galaxy")
    k.tag(k.motes(tuple(hr + Vector((0, -0.05, 0.12))), (0.09, 0.09, 0.06), n=60, r=(0.003, 0.008), color=(1, 0.85, 0.55),
                  strength=10, seed=3, name="palm_stars"), "palm_galaxy")
    # star clusters inside the body
    k.motes((0, 0.02, 1.35), (0.22, 0.1, 0.3), n=150, r=(0.003, 0.007), color=(0.9, 0.9, 1.0), strength=30, seed=5, name="body_stars")
    # crown halo / crescent behind the head
    head = Vector((0, 0.05, 1.68))
    hl = k.halo(tuple(head + Vector((0, 0.25, 0.05))), 0.3, color=(1.0, 0.85, 0.55), strength=4, face_to=(0, -2.0, 1.55), rings=2,
                name="halo")
    k.tag(hl, "halo")
    cres = k.torus("crescent", 0.09, 0.016, tuple(head + Vector((0.05, -0.02, 0.2))), k.emission("cres_m", (0.95, 0.95, 1.0), 20),
                   rot=(90, 0, 20), seg=48, minor=6)
    k.tag(cres, "halo")
    # gold bokeh orbs well behind (thrown out of focus)
    rnd = random.Random(9)
    gold = k.emission("bokeh_gold", (1.0, 0.78, 0.45), 25)
    B_ = []
    for i in range(60):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.5, 3.2)
        B_.append(k.sphere(f"bokeh{i}", rnd.uniform(0.03, 0.07), (math.cos(a) * r, rnd.uniform(5, 9), 1.5 + math.sin(a) * r * 0.6),
                           gold, seg=8))
    bo = k.join(B_, "bokeh"); bo.visible_shadow = False
    k.tag(bo, "bokeh")
    for x in (-1.2, 1.2):
        k.light("SPOT", (x, 1.2, 1.9), color=(0.85, 0.9, 1.0), energy=300, size=0.2, target=(0, 0, 1.4), spot=35)
    k.camera((0, -2.1, 1.45), (-0.05, 0, 1.42), lens=50, dof_target=(0, -0.2, 1.45), fstop=1.4)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.4, saturation=1.1, contrast=8)
