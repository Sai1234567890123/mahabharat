"""REF-0003 Towering deity over a devotee line (reel 9:16, painterly): at Kurukshetra before dawn, Krishna rises colossal
and luminous in golden-ochre mist behind a blazing halo, above a foreground row of dark praying silhouettes holding
lamps and mashals. Original Mahabharata tableau matching the reel's composition, light and palette (no copy of its
painting or deity design)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna Towering in Golden Mist over the Lamp-Bearers"
CHECKLIST = [
    dict(item="Towering luminous deity centred above the crowd", src="observable / composition", tags=["krishna"], min=0.05, where="upper_half"),
    dict(item="Golden-amber divine halo behind the deity", src="lighting", tags=["halo"], min=0.04),
    dict(item="Foreground row of dark praying silhouettes", src="composition", tags=["devotees"], min=0.06, where="bottom"),
    dict(item="Pinpoint lamps / torches in the devotee row", src="lighting", tags=["lamps"], min=0.003),
    dict(item="Layered incense / battlefield mist", src="atmosphere / vfx", tags=["mist"], min=0.1),
    dict(item="Slightly low hero perspective past the crowd", src="camera_angle", cam=dict(lens_max=30, z_max=2.2, pitch_min=5)),
    dict(item="Dusty ochre, burnt sienna, glowing gold, charcoal silhouettes, painterly", src="palette / art_style", visual=True),
    dict(item="Sacred awe: mortal crowd vs colossal divine figure", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: dusty ochre sky and mist, glowing gold halo, charcoal devotee silhouettes, kuwahara painterly softness; Krishna lower robe reads pink-red, a bit off the ochre palette", 7: "pass: colossal luminous Krishna above a small row of praying lamp-bearers reads as sacred awe at thumbnail size"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.06, 0.03), horizon=(0.8, 0.52, 0.22), ground=(0.12, 0.08, 0.04), strength=1.0)
    k.ground(c1=(0.1, 0.06, 0.03), c2=(0.2, 0.13, 0.06), scale=0.5)
    cam = Vector((0.0, -6.0, 1.4))
    kr = k.hero("krishna", (0, 27, 1.8), face=0, pose_name="levitate", scale=14.0, tag_name="krishna")
    k.light("AREA", (0, 12, 18), color=(1.0, 0.78, 0.45), energy=1.0e5, size=12, target=(0, 27, 14))
    k.tag(k.halo((0, 31, 24.8), 11, color=(1.0, 0.72, 0.3), strength=9, face_to=tuple(cam), rings=3, rays=20), "halo")
    k.sun(azimuth=180, elevation=16, color=(1.0, 0.7, 0.35), strength=3.5)
    for o in a1.open_rays(k, (0, 33, 24.8), (0, 0, 0), n=10, length=30, spread=22, width=(0.5, 2.0), color=(1.0, 0.75, 0.4),
                          strength=0.4, seed=2):
        o.name = "godray"
    for i, (y, z, a, sx, sz) in enumerate(((8, 0.5, 0.6, 18, 2.0), (15, 1.0, 0.8, 26, 2.6), (21, 1.2, 0.9, 34, 3.0),
                                           (40, 2.0, 1.0, 50, 6.0))):
        f = k.sphere(f"mistbank{i}", 1.0, (0, y, z), k.glow_falloff(f"mist_m{i}", (0.95, 0.62, 0.28), a, 2.0), seg=32,
                     scale=(sx, 3.0, sz))
        f.visible_shadow = False
        k.tag(f, "mist")
    # devotee row across the bottom of the frame, backs to camera, some with mashals, some with raised hands
    sil = k.silhouette_mat("devotee_sil", (0.025, 0.015, 0.01))
    pole_m = k.mat("pole_m", (0.08, 0.05, 0.03), 0.8)
    flame_m = k.emission("flame_m", (1.0, 0.55, 0.15), 22)
    rnd = random.Random(9)
    for i, x in enumerate((-2.6, -1.6, -0.6, 0.5, 1.5, 2.5, -3.6, 3.5)):
        y = rnd.uniform(-1.0, 0.4)
        if i % 2 == 0:
            b, hp = a1.torch_bearer(k, (x, y, 0), sil, face=180 + rnd.uniform(-10, 10), h=rnd.uniform(1.65, 1.85), seed=i,
                                    name=f"dev{i}", hand="R" if x < 0 else "L", robe=True)
            pole, flame = a1.mashal(k, tuple(hp + Vector((0, 0, 0.5))), pole_m, flame_m, h=1.1, name=f"lamp{i}", energy=60)
            # enlarge the flame about its base (k.join leaves the origin at world 0, so transform the mesh)
            from mathutils import Matrix
            tb = hp + Vector((0, 0, 0.55))
            flame.data.transform(Matrix.Translation(tb) @ Matrix.Diagonal((1.5, 1.5, 1.4, 1.0)) @ Matrix.Translation(-tb))
            k.tag(pole, "devotees"); k.tag(flame, "lamps")
        else:
            b = a1.raised_hands_figure(k, (x, y, 0), sil, face=180 + rnd.uniform(-10, 10), h=rnd.uniform(1.65, 1.85), seed=i,
                                       name=f"dev{i}")
        k.tag(b, "devotees")
    k.soldier_line(-6, 6, 3.0, 9, kind="krk_pandava_archer", m=sil, seed=3, face=180, jitter=0.5, tag_name="devotees")
    k.camera(tuple(cam), (0.0, 27.0, 11.8), lens=24)
    k.post(mist=(12, 50, (0.85, 0.56, 0.25), 0.45), bloom=0.7, bloom_threshold=0.85, kuwahara=6, vignette=0.35, saturation=1.1)
