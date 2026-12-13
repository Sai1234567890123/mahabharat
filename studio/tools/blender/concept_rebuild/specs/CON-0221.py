"""CON-0221 TV-anime PV dark-fantasy showcase: sharp-edged character pose amid coiled magenta vortex & rock debris."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dark-Fantasy Anime PV Vortex & Debris"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate crowned warrior in sharp-edged anime PV combat stance", src="description / lighting_plan", tags=["character"], min=0.06, where="center"),
    dict(item="Coiled spectral purple/magenta spiral energy vortex and hand trails", src="style (vfx_elements)", tags=["vortex"], min=0.03),
    dict(item="Shattering polygonal rock debris and dark void obsidian floor", src="style (vfx_elements/palette)", tags=["debris"], min=0.14),
    dict(item="Dynamic low-angle perspective-warped PV framing", src="camera_plan / style", cam=dict(lens_max=36, z_max=1.3, pitch_min=4)),
    dict(item="Pitch-black shadows accented by piercing hot magenta, crimson, and gold bloom", src="lighting_plan / style", visual=True),
    dict(item="High-contrast LAM / Yostar Pictures dark-fantasy anime PV compositing", src="style / palette", visual=True),
]
VISUAL = {4: "pass: pitch-black void with hot magenta coil, violet ring, gold crescent trail and orange sparks", 5: "partial: ink + posterize give a cel-composite look, but the raised arm hides the face, no crown reads, and the obsidian debris is nearly invisible"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(221)
    k.render_setup(samples=20, style="anime", exposure=-0.12)
    k.world_sky(zenith=(0.015, 0.005, 0.03), horizon=(0.06, 0.015, 0.10), ground=(0.005, 0.004, 0.01), strength=0.35)

    # Dark obsidian floor + shattering polygonal rock debris
    obs = k.mat("pv_obsidian", (0.025, 0.02, 0.04), rough=0.35, metal=0.4)
    k.tag(k.plane("pv_floor", 40, 40, (0, 6, 0), obs), "debris")
    for i in range(18):
        dx = rnd.uniform(-2.6, 2.6)
        dy = rnd.uniform(-0.6, 3.6)
        dz = rnd.uniform(0.15, 2.8)
        if abs(dx) < 0.7 and dz < 2.1:
            dx += 1.1 if dx >= 0 else -1.1
        rk = k.cyl(f"shard_{i}", rnd.uniform(0.08, 0.24), rnd.uniform(0.16, 0.42), (dx, dy, dz), obs, seg=5, r2=0.02,
                   rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)), smooth=False)
        k.tag(rk, "debris")

    # Sharp-edged dark-fantasy warrior pose
    ch = k.hero("karna", (0.0, 0.8, 0.0), face=-18, pose_name="sword_draw", tag_name="character")
    ch.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Coiled spectral purple/magenta spiral energy vortex + orange-gold flash sparks
    mag_m = k.emission("spiral_mag", (0.98, 0.16, 0.68), 3.0)
    purp_m = k.emission("spiral_purp", (0.55, 0.14, 1.0), 3.0)
    pts, ws = [], []
    for i in range(42):
        t = i / 41.0
        a = t * 4.5 * math.pi
        r = 0.55 + t * 1.15
        pts.append((math.cos(a) * r, 1.75 + math.sin(a) * 0.45,   # kept behind the hero (y 0.8) so it does not hide him
                    0.35 + t * 2.2))
        ws.append(0.03 + 0.11 * math.sin(math.pi * t))
    coil = k.ribbon("vortex_coil", pts, ws, mag_m, up=(0, -1, 0))
    ring = k.torus("vortex_ring", 1.35, 0.03, (0.0, 1.8, 1.45), purp_m, rot=(78, 12, 0), seg=64, minor=6)
    sm = k.smear((0.0, 1.05, 1.4), 0.9, 130, 260, width=0.16, color=(1.0, 0.55, 0.14), strength=3.0,
                 plane_rot=(80, 15, 0), name="hand_trail")
    sp = k.motes((0.0, 0.9, 1.4), (1.8, 1.0, 1.3), n=120, r=(0.008, 0.022), color=(1.0, 0.48, 0.18), strength=14.0, seed=21)
    for o in (coil, ring, sm, sp):
        o.visible_shadow = False
        k.tag(o, "vortex")

    k.light("SPOT", (-2.2, 2.2, 2.8), color=(1.0, 0.18, 0.65), energy=1600, size=0.5, target=(0.0, 0.8, 1.4), spot=45)
    k.light("SPOT", (2.2, 1.8, 2.4), color=(1.0, 0.55, 0.14), energy=1400, size=0.5, target=(0.0, 0.8, 1.4), spot=45)
    k.light("AREA", (0.0, -2.5, 2.0), color=(0.45, 0.25, 0.78), energy=180, size=2.5, target=(0.0, 0.8, 1.4))

    k.camera((0.35, -2.9, 0.95), (0.0, 0.8, 1.45), lens=30, roll=7)
    k.post(mist=(4, 24, (0.06, 0.01, 0.10), 0.45), bloom=0.85, bloom_threshold=0.78, posterize=10, ink=0.95,
           ink_color=(0.01, 0.005, 0.02), contrast=14, vignette=0.4)
