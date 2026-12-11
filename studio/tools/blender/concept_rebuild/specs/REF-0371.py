"""REF-0371 Surya-origin title beat (vertical reel, anime cel): on obsidian black, Karna rises as an amber-rimmed
silhouette in a frontal, slightly low medium close-up before a huge spinning, glowing sun emblem; a solar birthmark burns
gold on his chest (the Kavach seed) and fiery ember wisps drift up through the frame. (Original Mahabharata frame
matching the reel's framing, light and palette; no title text or series likeness.)"""
TITLE = "Karna before the blazing Surya emblem, birthmark aglow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium close-up, amber silhouette", src="start_beats / shot_scale", tags=["karna"], min=0.1),
    dict(item="Huge glowing sun emblem behind him", src="start_beats / vfx", tags=["sun_emblem"], min=0.06, where="upper_half"),
    dict(item="Glowing solar birthmark on his chest/shoulder", src="middle_beats / vfx / blender_tasks", tags=["birthmark"], min=0.001),
    dict(item="Fiery ember wisps", src="vfx", tags=["embers"], min=0.001),
    dict(item="Frontal, slightly low framing", src="camera_angle", cam=dict(pitch_min=0, pitch_max=15)),
    dict(item="Dark firelit amber on obsidian black; fiery orange-gold, solar yellow", src="lighting / palette", visual=True),
    dict(item="Mythic, reverent, solar-charged mood in a cel-shaded look", src="atmosphere / art_style", visual=True),
]
VISUAL = {5: "pass: obsidian-black corners, fiery orange-gold sun emblem and rays, amber rim on Karna who reads as a dark red-amber silhouette, embers drift in front",
          6: "partial: frontal reverent solar framing with ink outlines and posterized cel bands; the birthmark sits on the kavach chest (a bright solar flare) rather than bare shoulder skin, and the frame is one beat (no title text, eye ECU or white-gold dissolve)"}


def build(k):
    import math
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.002, 0.002), horizon=(0.02, 0.008, 0.003), ground=(0.0, 0.0, 0.0), strength=1.0)
    ka = k.hero("karna", (0, 0, 0), face=0, pose_name="stand")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    chest = A.bone_world(ka, "DEF-spine.003") if "DEF-spine.003" in ka.rig.pose.bones else hd - Vector((0, 0, 0.35))
    cam = Vector((0, -2.6, hd.z - 0.45))
    # sun emblem: glowing disc + spinning ray ring behind the head
    sc = (0, 2.5, hd.z + 0.25)
    core = k.emission("sun_core", (1.0, 0.5, 0.1), 2.2)
    d = k.disc("sun_disc", 1.0, sc, core, rot=(90, 0, 0)); k.tag(d, "sun_emblem")
    ring = k.torus("sun_ring", 1.25, 0.05, sc, k.emission("sun_ring_m", (1.0, 0.55, 0.1), 8), rot=(90, 0, 0)); k.tag(ring, "sun_emblem")
    rays = k.emission("sun_rays", (1.0, 0.45, 0.05), 5)
    for i in range(16):
        a = math.radians(i * 22.5 + 6)
        r0, r1 = 1.4, 2.1 + 0.4 * (i % 2)
        p0 = Vector((sc[0] + r0 * math.cos(a), sc[1], sc[2] + r0 * math.sin(a)))
        p1 = Vector((sc[0] + r1 * math.cos(a), sc[1], sc[2] + r1 * math.sin(a)))
        r = k.ribbon(f"ray{i}", [p0, p1], [0.22, 0.02], rays, up=(0, 1, 0)); k.tag(r, "sun_emblem")
    # amber rim light from behind both sides, very low front fill (silhouette)
    for sx in (-1, 1):
        k.light("SPOT", (sx * 1.2, 1.5, hd.z + 0.4), (1.0, 0.5, 0.12), 400, 0.3, target=tuple(hd - Vector((0, 0, 0.3))), spot=40)
    k.light("AREA", (0, -2.0, hd.z - 0.6), (1.0, 0.45, 0.15), 5, 1.5, target=tuple(hd))
    # solar birthmark: small sun on the chest (left pectoral)
    bm_c = Vector((chest.x + 0.09, chest.y - 0.14, chest.z + 0.02))
    bm = k.halo(tuple(bm_c), 0.06, color=(1.0, 0.8, 0.3), strength=14, face_to=tuple(cam), rings=2, rays=10, name="birthmark")
    k.tag(bm, "birthmark")
    k.light("POINT", tuple(bm_c + Vector((0, -0.1, 0))), (1.0, 0.7, 0.3), 3, 0.05)
    em = k.motes((0, 0.6, hd.z - 0.3), (1.4, 1.0, 1.4), n=160, r=(0.006, 0.016), color=(1.0, 0.45, 0.08), strength=20, seed=3, name="embers")
    k.tag(em, "embers")
    k.camera(tuple(cam), (0, 0, hd.z - 0.15), lens=40)
    k.post(bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.8, contrast=14, vignette=0.45, saturation=1.15)
