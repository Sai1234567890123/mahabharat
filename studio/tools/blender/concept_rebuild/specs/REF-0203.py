"""REF-0203 Sauptika night fire: a lone fire-bearer swings a torch in a dark camp plaza, a spinning ring of flame
trailing around him and a turbulent fire plume rolling to his left; the ground is strewn with streaking embers, a line of
warrior silhouettes behind is rim-lit by the fire, black smoke above (middle beats 051-066, end beats 084-100).
TARGET_CELL (5, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Fire Rings in the Night Camp (Sauptika Parva)"
TARGET_CELL = (5, 4)
CHECKLIST = [
    dict(item="Lone torch bearer at the centre", src="start_beats / middle_beats", tags=["bearer"], min=0.002),
    dict(item="Spinning circular fire ring", src="end_beats / vfx", tags=["fire_ring"], min=0.005),
    dict(item="Turbulent fire plume", src="vfx_elements", tags=["plume"], min=0.03),
    dict(item="Ground strewn with streaking embers", src="vfx_elements", tags=["embers"], min=0.02),
    dict(item="Distant crowd silhouettes with warm rim", src="lighting", tags=["crowd"], min=0.01),
    dict(item="Thick dark smoke above", src="vfx_elements", tags=["smoke"], min=0.05),
    dict(item="Eye-level / slightly low wide across the plaza", src="camera_angle", cam=dict(z_max=2.0, pitch_min=-10, pitch_max=10)),
    dict(item="Single-source firelight crushing all else to black; crimson / orange / amber / white-yellow cores", src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: firelight dominates the black night with orange/amber and a white-yellow ring core, but the glowing stick-strewn floor and pink smoke spread light everywhere instead of a single source, and crimson is missing",
}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((0, -7, 1.7))
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.02, 0.006, 0.0), strength=0.3)
    k.ground(c1=(0.05, 0.025, 0.012), c2=(0.12, 0.06, 0.03), scale=0.6)
    sil = k.silhouette_mat()
    k.tag(_s5.figure(k, (0.6, 3, 0), sil, h=1.9, arms_up=0.8, name="bearer"), "bearer")
    fire = k.emission("fire", (1.0, 0.5, 0.08), 15)
    hot = k.emission("fire_hot", (1.0, 0.85, 0.45), 30)
    R = [k.torus("ring", 1.3, 0.05, (0.6, 3.0, 1.9), hot, rot=(90, 20, 0), seg=64, minor=6),
         k.smear((0.6, 3.0, 1.9), 1.3, 0, 300, width=0.35, color=(1.0, 0.55, 0.12), strength=10, plane_rot=(90, 20, 0), name="ring_smear")]
    _s5.tag_all(k, R, "fire_ring")
    rnd = random.Random(5)
    P = []
    for i in range(40):
        P.append(k.sphere(f"plume{i}", rnd.uniform(0.25, 0.7), (-1.6 + rnd.uniform(-1.4, 1.4), 3.5 + rnd.uniform(-0.6, 0.6), 0.9 + rnd.uniform(-0.5, 1.8)),
                          k.glow_falloff(f"plume_m{i%4}", (1.0, 0.25 + 0.15 * (i % 4), 0.04), 3 + 2 * (i % 4), 1.6), seg=12,
                          scale=(1.0, 1.0, rnd.uniform(1.0, 1.8))))
    for o in P:
        o.visible_shadow = False
    _s5.tag_all(k, P, "plume")
    E = [_s5.streaks(k, (0, 1, 0), (6, 6, 0), 4000, fire, length=(0.15, 0.6), w=0.02, seed=1, z_ground=0.01, name="embers_ground"),
         _s5.streaks(k, (0, 3, 1.5), (4, 2, 1.5), 60, hot, length=(0.15, 0.4), w=0.006, seed=2, name="embers_air")]
    _s5.tag_all(k, E, "embers")
    cr = k.soldier_line(-8, 8, 9, 12, kind="krk_kaurava_soldier", m=sil, seed=3, face=180, tag_name="crowd")
    k.tag(k.box("palisade", (24, 0.3, 1.6), (0, 10.5, 0.8), sil), "crowd")
    S = [k.sphere(f"smoke{i}", rnd.uniform(2, 4), (rnd.uniform(-6, 6), rnd.uniform(6, 12), rnd.uniform(4, 9)),
                  k.mat("smoke_m", (0.03, 0.015, 0.01), 1.0), seg=12, scale=(1.4, 1, 0.8)) for i in range(12)]
    _s5.tag_all(k, S, "smoke")
    k.light("POINT", (-1.4, 3.2, 1.6), color=(1.0, 0.45, 0.1), energy=2500, size=1.0)
    k.light("POINT", (0.6, 2.6, 1.9), color=(1.0, 0.6, 0.2), energy=500, size=0.4)
    k.camera(tuple(cam), (0, 4, 0.4), lens=26)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.35, saturation=1.2, contrast=12)
