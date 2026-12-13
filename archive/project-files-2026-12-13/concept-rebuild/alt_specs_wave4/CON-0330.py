"""CON-0330 Day-14 night battle astra clash: Karna (crimson astra) and Arjuna (emerald astra) face off in a symmetrical
low-angle frame on a pitch-black wet battlefield; the two beams collide in a blinding burst with shockwave rings and
flying crystal shards; silhouettes lit only by the weapon energy. Real-time 3D lookdev with heavy bloom."""
import math
TITLE = "Night astra clash: crimson vs emerald beams over a black battlefield"
CHECKLIST = [
    dict(item="Karna silhouette firing from frame left", src="story", tags=["karna"], min=0.01, where="left"),
    dict(item="Arjuna silhouette firing from frame right", src="story", tags=["arjuna"], min=0.01, where="right"),
    dict(item="Crimson energy beam", src="vfx / palette", tags=["beam_red"], min=0.01),
    dict(item="Emerald-green energy beam", src="vfx / palette", tags=["beam_green"], min=0.01),
    dict(item="Clash burst with radial shockwave and flying shards at centre", src="vfx", tags=["clash"], min=0.01, where="center"),
    dict(item="Dark wet battlefield with wreck silhouettes", src="assets / story", tags=["field"], min=0.1),
    dict(item="Low symmetrical face-off angle", src="camera", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Pitch-black night lit almost solely by neon emerald and crimson emissive light, sharp rim lights, heavy glare", src="lighting / palette", visual=True),
]
TARGET_CELL = (5, 5)
VISUAL = {7: "pass: near-black wet ground lit only by crimson and emerald beams with sharp rim light and red/green reflections; Arjuna is a kit archer silhouette (one rigged hero per scene for memory), shards read as white dashes"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(330)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.003), horizon=(0.004, 0.006, 0.01), strength=0.5)
    wet = k.mat_noise("wet_ground", (0.01, 0.01, 0.012), (0.03, 0.03, 0.03), scale=1.5, rough=0.15, bump=0.4)
    g = k.plane("field_ground", 200, 200, (0, 0, 0), wet)
    k.tag(g, "field")
    # silhouettes of wrecked chariots and banners in the dark background
    sil = k.silhouette_mat()
    for i, (x, y, f) in enumerate(((-12, 14, 20), (10, 18, -30), (-3, 26, 70), (18, 30, 10), (-20, 28, -40))):
        k.tag(k.kit("krk_chariot_wreck", (x, y, 0), face=f, m=sil), "field")
    for i in range(8):
        x = rnd.uniform(-25, 25); y = rnd.uniform(12, 35)
        k.tag(k.cyl(f"pole{i}", 0.05, rnd.uniform(4, 7), (x, y, 0), sil), "field")
    # the two archers
    kar = k.hero("karna", (-3.4, 0, 0), face=0, pose_name="bow_full_draw")
    A.slim(kar, 0)
    k.tag(kar.rig, "karna")
    # Arjuna as a kit archer silhouette (memory: one rigged hero per scene on the shared box), rim-lit by his beam
    arj = k.kit("krk_pandava_archer", (3.4, 0, 0), face=-90, scale=1.05, m=k.mat("arj_dark", (0.02, 0.025, 0.02), 0.35, metal=0.6))
    k.tag(arj, "arjuna")
    clash = Vector((0.0, 0.0, 1.45))
    # beams: hot core + coloured glow sheath
    for side, col, tagn, x0 in ((-1, (1.0, 0.05, 0.03), "beam_red", -2.7), (1, (0.1, 1.0, 0.25), "beam_green", 2.7)):
        L = abs(x0) - 0.3
        core = k.cyl(f"{tagn}_core", 0.05, L, (x0, 0, 1.45), k.emission(f"{tagn}_core_m", (1, 1, 0.9), 15), rot=(0, -side * 90, 0), seg=12)
        sheath = k.cyl(f"{tagn}_sheath", 0.22, L, (x0, 0, 1.45), k.glow_falloff(f"{tagn}_m", col, 8, 1.4), rot=(0, -side * 90, 0), seg=16)
        k.tag(core, tagn); k.tag(sheath, tagn)
        k.light("POINT", (x0 * 0.5, -0.6, 1.5), col, 500, 0.3)
        k.light("POINT", (x0 * 1.15, -0.8, 1.9), col, 400, 0.2)     # rim on the archer
        k.light("POINT", (x0 * 0.6, 0.0, 0.15), col, 300, 0.5)      # pool on the wet ground
    # clash: white-hot burst, glow halo, shock rings, crystal shards
    cam = Vector((0.0, -7.5, 0.7))
    k.tag(k.sphere("clash_core", 0.25, tuple(clash), k.emission("clash_m", (1, 1, 0.95), 20)), "clash")
    k.tag(k.halo(tuple(clash), 0.9, color=(0.9, 1.0, 0.7), strength=4, face_to=tuple(cam), rings=2, rays=16), "clash")
    for i, r in enumerate((0.8, 1.5)):
        k.tag(k.torus(f"shock{i}", r, 0.03, tuple(clash), k.emission(f"shock_m{i}", (0.6, 1.0, 0.8), 4), rot=(90, 0, 0)), "clash")
    shard_m = k.emission("shard_m", (0.6, 1.0, 0.85), 15)
    for i in range(40):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1))).normalized() * rnd.uniform(0.8, 3.5)
        k.tag(k.box(f"shard{i}", (0.03, 0.03, rnd.uniform(0.1, 0.3)), tuple(clash + d), shard_m,
                    rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0)), "clash")
    k.light("POINT", tuple(clash + Vector((0, -0.5, 0))), (0.9, 1.0, 0.8), 500, 0.5)
    k.camera(tuple(cam), (0.0, 0.0, 1.5), lens=30)
    k.post(bloom=0.6, bloom_threshold=1.0, vignette=0.4, contrast=12, saturation=1.2)
