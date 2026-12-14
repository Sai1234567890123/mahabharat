"""REF-0182 Hastinapura Sabha lighting lock: one-point view down a dark stone colonnade hall under a crimson
canopy, red mist hanging in the aisle, a lone backlit silhouette (Duryodhana's herald, built from primitives) in the
far glowing archway (end beats 075-100). The reel is a landscape screen recording letterboxed in 9:16, so the frame
is a band between black mattes (two black cards in front of the lens). TARGET_CELL (9, 9) is the final hall render."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hastinapura Sabha Colonnade in Crimson Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stone archways / colonnades along the hall", src="middle_beats", tags=["hall"], min=0.08),
    dict(item="Red overhead canopy / foliage", src="middle_beats", tags=["canopy"], min=0.03),
    dict(item="Backlit central silhouette at the archway", src="end_beats", tags=["figure"], min=0.0008),
    dict(item="Floor walkway down the aisle", src="middle_beats", tags=["floor"], min=0.02),
    dict(item="Red volumetric mist / archway bloom", src="vfx_elements", tags=["mist"], min=0.01),
    dict(item="Eye-level symmetrical one-point perspective", src="camera_angle", cam=dict(z_max=4, pitch_min=-5, pitch_max=8)),
    dict(item="Crimson rim light vs cool charcoal stone shadows, letterboxed like the reel", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: letterboxed crimson colonnade with a glowing far archway, red aisle mist and a low red canopy match the reel palette; the canopy reads as puffy red blobs, the herald is a small dark shape inside the mist, and the cool stone shadows only show faintly on the side pillars"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.8)
    cam = Vector((0, -6, 2.2))
    k.world_sky(zenith=(0.02, 0.0, 0.005), horizon=(0.5, 0.05, 0.08), strength=0.5)
    stone = k.mat_noise("stone", (0.08, 0.08, 0.09), (0.2, 0.2, 0.22), scale=3, rough=0.8)
    H = k.hall(length=35, width=10, h=6, spacing=5, m=stone, wall_m=stone, arches=True, back_wall=False, roof=False)
    H += [k.box("endL", (6, 1, 14), (-5.5, 36, 7), stone), k.box("endR", (6, 1, 14), (5.5, 36, 7), stone),
          k.box("endTop", (6, 1, 6), (0, 36, 11), stone)]
    _s5.tag_all(k, H, "hall")
    k.tag(k.box("floor", (10, 45, 0.2), (0, 15, -0.1), k.mat("floor_stone", (0.35, 0.33, 0.34), 0.25, spec=0.7)), "floor")
    k.box("floor_side", (40, 50, 0.1), (0, 15, -0.2), stone)
    red = k.mat_noise("canopy_red", (0.5, 0.02, 0.06), (0.9, 0.15, 0.22), scale=5, rough=0.8)
    rnd = random.Random(2)
    C = []
    for i in range(46):
        side = rnd.choice((-1, 1))
        C.append(k.sphere(f"leaf{i}", rnd.uniform(1.2, 2.2), (side * rnd.uniform(2.2, 6.5), rnd.uniform(8, 38), rnd.uniform(5.0, 6.6)), red,
                          seg=10, scale=(1, 1, 0.6), smooth=False))
    _s5.tag_all(k, C, "canopy")
    sil = k.silhouette_mat()
    k.tag(_s5.figure(k, (0, 17, 0), sil, h=2.0, name="herald"), "figure")
    k.tag(k.sphere("arch_glow", 1.0, (0, 40, 3), k.glow_falloff("arch_glow_m", (1.0, 0.2, 0.25), 6, 1.2), seg=24, scale=(5, 2, 4)), "mist")
    M = [k.sphere(f"mist{i}", 1.0, (0, 6 + i * 5, 1.0), k.glow_falloff(f"mist_m{i}", (0.9, 0.1, 0.15), 0.4, 1.5), seg=20, scale=(4, 3, 1.5))
         for i in range(4)]
    for o in M:
        o.visible_shadow = False
    _s5.tag_all(k, M, "mist")
    k.light("AREA", (0, 38, 4), color=(1.0, 0.15, 0.2), energy=6000, size=6, target=(0, 0, 1))
    k.light("AREA", (0, 10, 14), color=(1.0, 0.25, 0.3), energy=3000, size=12, target=(0, 15, 0))
    k.light("AREA", (0, -7.5, 3), color=(0.45, 0.55, 0.8), energy=400, size=4, target=(0, 12, 2))  # cool stone fill
    k.sun(180, 30, color=(1.0, 0.3, 0.35), strength=2)
    camo = k.camera(tuple(cam), (0, 30, 2.6), lens=22)
    _s5.letterbox(k, camo, band=0.3)
    k.post(bloom=0.6, bloom_threshold=0.9, vignette=0.3, saturation=1.05, contrast=10)
