"""REF-0206 Celestial binding in the royal sabha (reel rebuild, original scene): in Hastinapura's gold-pillared court,
Krishna stands bound by concentric glowing Nagapasha light-rings tightening around his torso and wrists, purple
banners between the columns, Duryodhana's empty gold throne on the dais behind, guards flanking; bright warm daylight
mixed with additive VFX bloom. Live-action mythological TV look."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Nagapasha Light-Rings Bind Krishna in the Royal Sabha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bound hero standing between court columns", src="start_beats / middle_beats", tags=["krishna"], min=0.03),
    dict(item="Concentric glowing light-band restraints around torso and wrists", src="middle_beats / vfx_elements", tags=["bindings"], min=0.006),
    dict(item="Ornate gold-pillared royal court", src="middle_beats / blender_tasks", tags=["court"], min=0.12),
    dict(item="Purple court banners", src="palette", tags=["banners"], min=0.02),
    dict(item="Royal throne on a dais", src="middle_beats", tags=["throne"], min=0.01),
    dict(item="Eye-level theatrical medium-wide framing", src="camera_angle / shot_scale", cam=dict(z_min=1.1, z_max=1.9)),
    dict(item="Bright warm court daylight with intense additive bloom on the bindings", src="lighting", visual=True),
    dict(item="Vermilion, ornate gold, purple banners, white-gold glow", src="palette", visual=True),
]
VISUAL = {6: "pass: bright warm court light, Krishna wrapped by stacked white-gold light-rings with strong additive bloom and sparks; the light is more studio-even than dappled daylight",
          7: "partial: vermilion walls and floor tiles, gold columns and throne, saffron costume and white-gold glow read clearly; only one purple banner falls inside the 9:16 frame, and gold guards blend into the columns"}
CAM = (0.55, 2.3, 1.45)


def build(k):
    import bpy
    import _agent2
    import _agent3
    import _agent4
    rnd = random.Random(206)
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.5, 0.6, 0.8), horizon=(1.0, 0.85, 0.65), ground=(0.4, 0.3, 0.2), strength=1.0)
    gold = k.mat("court_gold", (0.85, 0.58, 0.18), 0.3, metal=1.0)
    wall = k.mat_noise("court_wall", (0.35, 0.06, 0.04), (0.5, 0.1, 0.05), scale=2.0, rough=0.7, bump=0.1)
    floor = _agent3.checker_mat("court_floor", (0.85, 0.78, 0.62), (0.45, 0.08, 0.05), scale=24.0, rough=0.25)
    k.tag(k.plane("floor", 30, 50, (0, 12, 0), floor), "court")
    for o in k.hall(length=24, width=9, h=6.5, spacing=4, m=gold, wall_m=wall, arches=True, back_wall=True, roof=True, name="sabha"):
        k.tag(o, "court")
    # purple banners hanging just inside the colonnade
    purple = k.mat("banner_purple", (0.28, 0.05, 0.4), 0.7)
    B = []
    for side in (-1, 1):
        for i, y in enumerate((2.0, 6.0, 10.0, 14.0)):
            d = _agent4.drape(k, -0.75, 0.75, 7.4, 4.0, 0, purple, folds=5, depth=0.06, name=f"banner{side}{i}")
            d.location = (side * 4.0, y, 0)
            d.rotation_euler = (0, 0, math.radians(90))
            B.append(d)
            k.tag(k.box(f"banner_rod{side}{i}", (0.06, 1.7, 0.06), (side * 4.0, y, 7.45), gold), "court")
    for d in B:
        k.tag(d, "banners")
    # dais and throne at the far end
    k.tag(k.box("dais", (6, 4, 0.6), (0, 19.5, 0.3), k.mat("dais", (0.8, 0.72, 0.6), 0.4)), "throne")
    T = [k.box("throne_seat", (1.6, 1.2, 0.7), (0, 19.8, 0.95), gold),
         k.box("throne_back", (1.8, 0.3, 2.4), (0, 20.4, 1.8), gold),
         k.cyl("throne_crest", 0.7, 0.2, (0, 20.4, 3.0), gold, rot=(90, 0, 0)),
         k.box("throne_cushion", (1.4, 1.0, 0.18), (0, 19.75, 1.38), k.mat("cushion", (0.6, 0.04, 0.05), 0.6))]
    for o in T:
        k.tag(o, "throne")
    # guards flanking the bound captive
    for x, y, f in ((-2.6, 9.0, 20), (2.6, 9.4, -20), (-2.8, 13.5, 10), (2.8, 13.5, -10)):
        k.tag(k.kit("krk_kaurava_soldier", (x, y, 0), face=f), "guards")
    # Krishna, bound, between the columns
    h = k.hero("krishna", (0.0, 6.0, 0.0), face=-8, pose_name="stand", scale=1.0)
    _agent3.no_hero_subsurf()
    hp = _agent2.head_pos(h)
    H = hp.z
    ring_m = k.emission("bind_core", (1.0, 0.9, 0.55), 12)
    glow_m = k.glow_falloff("bind_glow", (1.0, 0.7, 0.25), 1.4, 2.0)
    R = []
    for i, (fz, r, tilt) in enumerate(((0.56, 0.33, 6), (0.63, 0.32, -5), (0.70, 0.32, 4), (0.77, 0.31, -6), (0.84, 0.28, 3))):
        c = (hp.x, hp.y + 0.03, H * fz)
        R.append(k.torus(f"bind{i}", r, 0.018, c, ring_m, rot=(tilt, tilt * 0.5, 0), seg=96, minor=8))
        R.append(k.torus(f"bind_glow{i}", r, 0.06, c, glow_m, rot=(tilt, tilt * 0.5, 0), seg=96, minor=8))
    # outer loose coils still tightening (wider, fainter) and wrist cuffs at hand height
    for i, (fz, r) in enumerate(((0.6, 0.6), (0.78, 0.55))):
        R.append(k.torus(f"bind_outer{i}", r, 0.012, (hp.x, hp.y, H * fz), ring_m, rot=(10 - 20 * i, 0, 0), seg=96, minor=6))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "bindings")
    k.motes((hp.x, hp.y, H * 0.6), (0.9, 0.6, 0.7), n=60, r=(0.01, 0.025), color=(1.0, 0.85, 0.5), strength=12, seed=3,
            name="spark")
    # warm daylight: big soft key from front-left high, fill, a warm wash down the nave, glow light from the bindings
    k.light("AREA", (-3.0, 1.0, 6.0), color=(1.0, 0.85, 0.65), energy=1600, size=4, target=(0, 6, 1.2))
    k.light("AREA", (3.5, 2.0, 4.0), color=(1.0, 0.75, 0.55), energy=500, size=3, target=(0, 6, 1.2))
    k.light("AREA", (0, 12, 8.5), color=(1.0, 0.8, 0.55), energy=2500, size=8, target=(0, 14, 0))
    k.light("POINT", (hp.x, hp.y - 0.6, H * 0.62), color=(1.0, 0.75, 0.35), energy=60, size=0.2)
    k.camera(CAM, (0.0, 8.0, 1.6), lens=30)
    k.post(bloom=0.8, bloom_threshold=0.95, vignette=0.25, saturation=1.15, contrast=8)
