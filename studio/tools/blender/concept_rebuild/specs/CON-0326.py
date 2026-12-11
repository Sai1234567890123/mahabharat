"""CON-0326 Aerial Astra exchange (Arjuna vs Karna), anime cel blocking: low angle up into a smoky slate sky, Karna airborne
in a crimson cape loosing an orange fire-astra plume, Arjuna answering with jagged cyan lightning, a looming giant silhouette."""
import math
TITLE = "Aerial Astra exchange: Karna's fire plume vs Arjuna's cyan lightning"
CHECKLIST = [
    dict(item="Karna airborne with crimson cape", src="hero focus / palette", tags=["karna"], min=0.02),
    dict(item="Arjuna airborne answering the attack", src="hero focus", tags=["arjuna"], min=0.02),
    dict(item="Hand-drawn orange fire plume / fireball burst", src="vfx", tags=["fire"], min=0.06),
    dict(item="Jagged cyan lightning bolts", src="vfx", tags=["lightning"], min=0.008),
    dict(item="Looming giant armored silhouette behind the fight", src="description / assets", tags=["giant"], min=0.08),
    dict(item="Low angle looking up at the flyers", src="camera", cam=dict(pitch_min=10, z_max=3)),
    dict(item="Flat cel shadows backlit by fireball orange and cyan flashes, thick smoky slate haze, comic ink lines", src="lighting / atmosphere / style", visual=True),
    dict(item="Palette: slate blue, mustard, crimson cape, vibrant cyan, fiery orange", src="palette", visual=True),
]
TARGET_CELL = (1, 5)
VISUAL = {6: "partial: ink-lined posterized cel look with orange fire burst and cyan bolts on a slate sky, but the fire clump is a cluster of round blobs (not plume shapes), the smoke-bank spheres read as grey balls across the lower frame, and both heroes are small",
          7: "partial: slate, fiery orange, cyan, crimson cape and toxic-green eye present; mustard costume missing; below target cell (busy, flat-grey composition)"}


def bolt(k, p0, p1, rnd, m, name, segs=10, jag=0.5, w=0.06):
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        p = p0.lerp(p1, t)
        if 0 < i < segs:
            p += Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag) * 0.3, rnd.uniform(-jag, jag)))
        pts.append(p)
    return k.ribbon(name, pts, [w] * (segs + 1), m, up=(0, 1, 0))


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(326)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.1, 0.13), horizon=(0.3, 0.3, 0.3), ground=(0.12, 0.1, 0.08), strength=1.0)
    k.sun(azimuth=200, elevation=35, color=(1.0, 0.85, 0.65), strength=2.5)
    # smoky slate cloud bank (flat cel blobs) high behind
    smoke = k.mat("smoke", (0.3, 0.32, 0.36), 0.9, emit=(0.32, 0.34, 0.4), emit_strength=0.8)
    S = [k.sphere(f"sm{i}", rnd.uniform(3, 7), (rnd.uniform(-30, 30), rnd.uniform(45, 65), rnd.uniform(14, 36)), smoke, seg=16,
                  scale=(1.6, 1, 0.8)) for i in range(22)]
    k.join(S, "smoke_bank")
    # looming giant armored silhouette on the right
    dark = k.mat("giant", (0.05, 0.04, 0.06), 0.8)
    G = [k.sphere("g_torso", 5, (14, 34, 10), dark, scale=(1.1, 0.8, 1.3)),
         k.sphere("g_head", 2.2, (12.5, 33, 17.5), dark),
         k.sphere("g_shoulder", 3.0, (9.5, 32, 14), dark),
         k.cyl("g_arm", 1.6, 12, (9, 31, 13), dark, seg=12, rot=(0, -40, 20))]
    gi = k.join(G, "giant")
    k.tag(gi, "giant")
    k.tag(k.sphere("g_eye", 0.35, (11.6, 31.1, 17.6), k.emission("toxic", (0.2, 1.0, 0.3), 30)), "giant")
    # heroes airborne
    ka = k.hero("karna", (-3.0, 10, 6.0), face=-60, pose_name="bow_full_draw", scale=1.0)
    k.tag(ka.rig, "karna")
    ar = k.hero("arjuna", (2.8, 11.5, 7.8), face=120, pose_name="levitate", scale=1.0)
    k.tag(ar.rig, "arjuna")
    A.slim(ka, 0); A.slim(ar, 0)
    kh = A.bone_world(ka, "head"); ah = A.bone_world(ar, "head")
    crim = k.mat("cape", (0.55, 0.02, 0.03), 0.8)
    pts = [Vector((kh.x - 0.03 * t * t - 0.1, kh.y + 0.2 + 0.06 * t, kh.z - 0.25 - 0.2 * t + 0.06 * math.sin(t * 1.5))) for t in range(8)]
    k.tag(k.ribbon("karna_cape", pts, [0.45 + 0.05 * t for t in range(8)], crim, up=(0, 1, 0)), "karna")
    # fire plume from Karna toward Arjuna: flat cel orange/yellow blob clusters
    fy = k.emission("fire_y", (1.0, 0.8, 0.25), 6); fo = k.emission("fire_o", (1.0, 0.35, 0.05), 5)
    F = []
    for i in range(45):
        t = rnd.random()
        c = Vector((-2.2, 10.3, 6.9)).lerp(Vector((1.6, 11.6, 8.0)), t)
        c += Vector((rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5), rnd.uniform(-1, 1))) * (0.2 + 0.7 * t)
        F.append(k.sphere(f"fb{i}", rnd.uniform(0.15, 0.45) * (0.5 + t), tuple(c), fy if rnd.random() < 0.55 else fo, seg=10,
                          scale=(1, 0.5, rnd.uniform(0.6, 1.4))))
    fire = k.join(F, "fire")
    fire.visible_shadow = False
    k.tag(fire, "fire")
    k.light("POINT", (0.0, 10.5, 7.3), (1.0, 0.5, 0.1), 2000, 2.0)
    k.tag(k.motes((0.0, 10.8, 7.4), (3, 1, 2), n=50, r=(0.03, 0.08), color=(1.0, 0.6, 0.1), strength=8, seed=3), "fire")
    # cyan lightning from Arjuna
    cy = k.emission("cyan", (0.3, 0.9, 1.0), 20)
    for i in range(6):
        e = ah + Vector((rnd.uniform(-2.5, 1.5), rnd.uniform(-1.5, -0.5), rnd.uniform(1.0, 4.0)))
        b = bolt(k, tuple(ah + Vector((-0.2, -0.3, 0.3))), tuple(e), rnd, cy, f"bolt{i}", jag=0.35, w=0.09)
        b.visible_shadow = False
        k.tag(b, "lightning")
    k.light("POINT", tuple(ah + Vector((-1, -1, 0))), (0.3, 0.8, 1.0), 1500, 1.0)
    k.camera((0.6, 5.6, 2.9), (0.4, 11, 7.4), lens=28)
    k.post(mist=(15, 50, (0.28, 0.29, 0.32), 0.5), bloom=0.5, bloom_threshold=1.0, posterize=9, ink=0.9, contrast=6, saturation=1.05)
