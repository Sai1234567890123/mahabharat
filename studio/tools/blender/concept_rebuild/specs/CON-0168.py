"""CON-0168 Bhima's colossal golden Gada: extreme wide steep low-angle look up at a lotus-crowned, temple-carved golden
mace towering out of a sunlit sea of clouds, solar starburst behind its head, energy trails streaming down; a tiny
robed figure (Krishna) on a cliff ledge bottom-left (painterly mythic concept art)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "The Colossal Golden Gada Above the Clouds"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal lotus-crowned golden Gada towering into the sky", src="description", tags=["gada"], min=0.06),
    dict(item="Tiny robed figure on a foreground cliff at bottom-left", src="description", tags=["krishna"], min=0.002, where="left"),
    dict(item="Foreground cliff ledge", src="description", tags=["cliff"], min=0.03),
    dict(item="Sunlit cloud tops below", src="lighting_plan", tags=["cloud"], min=0.04),
    dict(item="Glowing solar energy trails streaming down from the Gada head", src="vfx_requirements", tags=["trails"], min=0.004),
    dict(item="Steep low-angle upward tilt", src="camera_plan", cam=dict(pitch_min=12, lens_max=26)),
    dict(item="Blazing solar rim/backlight starburst off the gada head; gold/bronze/ochre/sepia-amber palette", src="lighting / palette", visual=True),
    dict(item="Ornate temple-relief carving read on the metal artifact", src="art_style", visual=True),
]
VISUAL = {6: "pass: rayed solar starburst behind the gada head backlights it; whole frame in gold/bronze/ochre/sepia-amber",
          7: "partial: banded shaft, fluted ribs and frieze rings read as carved metal, but no true figurative temple relief; lotus crown is cropped by the top edge"}
CAM = (2.0, -4.0, 1.0)


def build(k):
    import _agent3
    from mathutils import Vector
    G = Vector((22.0, 150.0, 0.0))
    W = 1.9                                              # radial thickness factor (colossal read)
    head = G + Vector((0, 0, 136))
    sun = (head + Vector((0, 60, 18)) - Vector(CAM)).normalized()
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.22, 0.16, 0.1), horizon=(0.85, 0.6, 0.32), ground=(0.5, 0.36, 0.22), strength=1.0,
                sun_dir=tuple(sun), sun_color=(1.0, 0.75, 0.4), sun_glow=6.0, glow_size=0.035)
    k.sun(azimuth=172, elevation=24, color=(1.0, 0.72, 0.4), strength=6.0, angle=1.0)        # backlight rim
    k.sun(azimuth=-20, elevation=10, color=(0.55, 0.42, 0.32), strength=0.8, angle=10)       # sepia front fill
    gold = k.mat_noise("burnished_gold", (0.55, 0.36, 0.1), (0.85, 0.62, 0.25), scale=8, rough=0.3, metal=1.0, bump=0.4)
    bronze = k.mat("antique_bronze", (0.4, 0.22, 0.08), 0.35, metal=1.0)
    P = [k.cyl("gada_shaft", 3.2 * W, 130, (G.x, G.y, -20), gold, seg=24, r2=2.6 * W)]
    for i in range(14):                                 # carved ring bands up the shaft
        P.append(k.torus(f"gada_band{i}", (3.1 - i * 0.035) * W, 0.55 * W, (G.x, G.y, 6 + i * 8.5), bronze, seg=32, minor=8))
    P.append(k.sphere("gada_head", 14 * W, head, gold, seg=32, scale=(1, 1, 1.12)))
    for i in range(16):                                 # fluted relief ribs (temple-carving read)
        a = 2 * math.pi * i / 16
        P.append(k.sphere(f"gada_rib{i}", 3.0 * W, head + Vector((math.cos(a) * 12.5 * W, math.sin(a) * 12.5 * W, 0)), bronze, seg=12,
                          scale=(0.5, 0.5, 4.4)))
    for j, z in enumerate((-9, 0, 9)):
        P.append(k.torus(f"gada_frieze{j}", 14.2 * W * math.cos(math.radians(z * 3.5)), 0.7 * W, head + Vector((0, 0, z * W)), bronze,
                         seg=48, minor=8))
    P.append(k.cyl("gada_collar", 6 * W, 6 * W, head - Vector((0, 0, 19 * W)), bronze, seg=24, r2=9 * W))
    for i in range(10):                                 # lotus crown
        a = 2 * math.pi * i / 10
        pt = k.sphere(f"gada_petal{i}", 4.0 * W, head + Vector((math.cos(a) * 5 * W, math.sin(a) * 5 * W, 18 * W)), gold, seg=12, scale=(0.5, 0.9, 1.6))
        pt.rotation_euler = (math.radians(25) * math.sin(a), -math.radians(25) * math.cos(a), a)
        P.append(pt)
    P.append(k.sphere("gada_finial", 3.0 * W, head + Vector((0, 0, 26 * W)), gold, seg=16, scale=(1, 1, 1.6)))
    for o in P:
        k.tag(o, "gada")
    k.tag(k.halo(tuple(head + Vector((0, 40, 6))), 46, color=(1.0, 0.8, 0.45), strength=9, face_to=CAM, rings=1, rays=18,
                 name="sunburst"), "glow_sun")
    # energy trails streaming down from the head
    T = []
    for i, (ox, oy) in enumerate(((-13, -4), (12, -6), (-6, -11), (7, -12), (0, -14))):
        p0 = head + Vector((ox * W, oy * W, -6 * W))
        pts = [p0 + Vector((math.sin(t * 2 + i) * 4, -t * 3, -t * 34)) for t in (0, 0.5, 1.0, 1.6, 2.2)]
        T.append(_agent3.streak(k, f"trail{i}", [tuple(p) for p in pts], [1.2, 1.0, 0.7, 0.4, 0.05],
                                k.glow_falloff(f"trail_m{i}", (1.0, 0.7, 0.3), 7, 1.2), CAM))
    T.append(k.motes(tuple(head - Vector((0, 8, 40))), (22, 10, 40), n=300, r=(0.15, 0.4), color=(1.0, 0.75, 0.35), strength=14,
                     seed=4, name="trail_motes"))
    for o in T:
        k.tag(o, "trails")
    # sea of sunlit clouds below
    cream = k.mat_noise("cloud_cream", (0.75, 0.55, 0.36), (0.98, 0.86, 0.66), scale=0.05, rough=1.0, bump=0.2)
    for o in _agent3.rocks(k, (20, 170, -22), (170, 110), 26, r=(28, 46), m=cream, seed=6, name="cloud", flat=0.55):
        k.tag(o, "cloud")
    # foreground cliff ledge and the tiny robed figure
    rock = k.mat_noise("sandstone", (0.22, 0.13, 0.07), (0.42, 0.28, 0.15), scale=1.5, rough=0.9, bump=0.6)
    C = [k.sphere("cliff_main", 9, (-6, 9, -7.2), rock, seg=24, scale=(1.0, 1.0, 1.0)),
         k.box("cliff_ledge", (3.0, 2.6, 0.8), (-4.2, 7.0, 1.4), rock)]
    k.displace(C[0], 1.2, 3.0, 2)
    for o in C:
        k.tag(o, "cliff")
    kr = k.hero("krishna", (-4.2, 7.0, 1.8), face=200, pose_name="arms_raised")
    _agent3.no_hero_subsurf()
    k.light("AREA", (-4, 11, 6), color=(1.0, 0.7, 0.4), energy=900, size=3, target=(-4.2, 7, 2.6))     # warm rim on figure
    k.camera(CAM, (14.0, 150.0, 64.0), lens=20)
    k.post(mist=(60, 400, (0.85, 0.62, 0.38), 0.45), bloom=1.0, bloom_threshold=0.9, kuwahara=5, vignette=0.35,
           saturation=1.1, contrast=10)
