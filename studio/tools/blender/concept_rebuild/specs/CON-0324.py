"""CON-0324 Motion-comic title-card bust: Karna chest-up, heroic slight upward three-quarter, tilak and crimson drape,
flat cel lighting against stark dark-teal negative space with a flat saffron-orange brush shape behind him."""
import math
TITLE = "Motion-comic title card: Karna bust on dark teal"
CHECKLIST = [
    dict(item="Warrior chest-up bust filling the frame centre", src="shot scale / description", tags=["hero"], min=0.15, where="center"),
    dict(item="Crimson drape across the shoulder", src="description / palette", tags=["drape"], min=0.03),
    dict(item="Stark dark-teal flat background", src="palette / atmosphere", tags=["teal"], min=0.3),
    dict(item="Flat saffron-orange graphic brush shape (background mask)", src="vfx", tags=["brush"], min=0.03),
    dict(item="Static heroic slightly-upward medium bust", src="camera", cam=dict(lens_min=40, pitch_min=0)),
    dict(item="Crisp cel lighting: warm key on face/ornaments, dark flat shadows, poster-like flat colour blocks with ink", src="lighting / style", visual=True),
    dict(item="Palette: dark teal, crimson, saffron-orange, cream, warm gold/ochre skin", src="palette", visual=True),
]
TARGET_CELL = (2, 4)
VISUAL = {5: "partial: posterized cel look with ink edges and warm key on face/crown, but Karna's glowing kavacha disc blows out the chest and the drape is a flat red band",
          6: "partial: crimson, saffron and ochre skin read, but the dark-teal backdrop renders almost black (needs ~2-3x brighter emission); no cream garment"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(324)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.05, 0.06), horizon=(0.01, 0.05, 0.06), strength=0.3)
    h = k.hero("karna", (0, 0, 0), face=-15, pose_name="stand", scale=1.0)
    k.tag(h.rig, "hero")
    hd = A.bone_world(h, "head")
    cam = Vector((0.2, -1.75, hd.z - 0.3))
    # dark teal flat backdrop + saffron brush mask (soft-edged flat blobs)
    teal = k.emission("teal_bg", (0.012, 0.075, 0.08), 1.0)
    bg = A.facing_plane(k, "teal_bg", 14, 9, (0, 3.0, hd.z - 0.4), cam, teal)
    k.tag(bg, "teal")
    sf = k.emission("saffron", (0.9, 0.2, 0.02), 0.9)
    blobs = []
    for i in range(6):
        x = -0.75 + rnd.uniform(-0.25, 0.25) + i * 0.04
        z = hd.z + 0.1 + rnd.uniform(-0.4, 0.4)
        b = k.disc(f"brush{i}", rnd.uniform(0.2, 0.38), (x, 2.6 - i * 0.01, z), sf, rot=(90, 0, rnd.uniform(0, 90)))
        b.scale = (rnd.uniform(1.0, 2.2), 1, 1)
        blobs.append(b)
    br = k.join(blobs, "brush")
    k.tag(br, "brush")
    # crimson drape over the left shoulder, falling diagonally across the chest
    crim = k.mat("crimson_drape", (0.5, 0.02, 0.03), 0.75)
    sh = A.bone_world(h, "head")
    pts = [Vector((sh.x + 0.2 - 0.055 * t, sh.y - 0.15 - 0.02 * math.sin(t * 0.45 * math.pi), sh.z - 0.2 - 0.085 * t)) for t in range(9)]
    d1 = k.ribbon("drape", pts, [0.16 + 0.015 * t for t in range(9)], crim, up=(0, 1, 0))
    for sx in (-1, 1):
        pts2 = [Vector((sh.x + sx * 0.25, sh.y + 0.03, sh.z - 0.18 - 0.14 * t)) for t in range(7)]
        d2 = k.ribbon(f"drape_back{sx}", pts2, [0.2 + 0.03 * t for t in range(7)], crim, up=(1, 0, 0))
        k.tag(d2, "drape")
    k.tag(d1, "drape")
    # warm key upper-left, low cool fill, warm rim from the orange side
    k.light("AREA", (-1.6, -1.6, hd.z + 1.0), (1.0, 0.78, 0.5), 260, 1.0, target=tuple(hd))
    k.light("AREA", (1.5, -1.2, hd.z - 0.6), (0.3, 0.6, 0.6), 25, 2.0, target=tuple(hd))
    k.light("AREA", (-0.8, 1.2, hd.z + 0.3), (1.0, 0.45, 0.1), 150, 1.0, target=tuple(hd))
    k.camera(tuple(cam), (0.05, 0, hd.z - 0.08), lens=45)
    k.post(posterize=8, ink=0.9, contrast=8, saturation=1.2, vignette=0.15)
