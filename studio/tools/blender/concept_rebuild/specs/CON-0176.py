"""CON-0176 Surya Deva in alidha stride atop his chariot wheel against an enormous red-amber solar orb; ghostly white
steeds charge left into umber smoke on magenta reins. Painterly classical-iconography look (kuwahara).
Stand-in: the Karna rig (golden kavacha, his son's armour) poses as Surya with crown, red uttariya and lotus.
The reel 'sheet' is a single 720x360 two-slide image, so TARGET_CELL (1, 3) is a narrow slice over Surya's body
on the orange disc: rough."""
import math
import random
TITLE = "Surya Deva on his chariot wheel before the blazing sun"
TARGET_CELL = (1, 3)
CHECKLIST = [
    dict(item="Surya (golden radiant figure) in a striding pose", src="description", tags=["surya"], min=0.03),
    dict(item="Enormous glowing red-amber solar disc behind him", src="description / lighting", tags=["sun"], min=0.25),
    dict(item="Golden chariot wheel under his feet", src="description / assets", tags=["wheel"], min=0.01),
    dict(item="Ghostly white steeds charging left into smoke", src="description / camera", tags=["horses"], min=0.03, where="left"),
    dict(item="Billowing charcoal-umber smoke around the horses", src="vfx", tags=["smoke"], min=0.05),
    dict(item="Glowing magenta energy reins", src="style vfx", tags=["reins"], min=0.002),
    dict(item="Slight low-angle heroic staging", src="camera", cam=dict(pitch_min=0)),
    dict(item="Vermilion/saffron sun, crimson-gold silk, umber voids, lotus-pink accents; warm radial backlight", src="lighting / palette", visual=True),
    dict(item="Classical Indian painterly oil/gouache look", src="style", visual=True),
]
VISUAL = {7: "partial: blazing vermilion-saffron orb fills the frame with umber smoke at left, crimson uttariya, gold wheel, pink lotus and magenta reins; Surya reads as a warm backlit figure but not the reel's luminous cream-gold body, and the corners fall to near-black",
          8: "partial: kuwahara softens into painted masses, but no gold filigree / patterned silk detail and the figure is a 3D rig, not classical brushwork; TARGET_CELL is a slice of a single two-slide image (score rough, 14.4); old frame (a sand dune, unrelated) scores higher on the whole reel only through overall orange colour"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(176)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.025, 0.015), horizon=(0.4, 0.13, 0.04), strength=0.8)
    # the solar orb: emissive sphere + soft corona
    k.tag(k.sphere("sun_orb", 16.0, (4.0, 36, 7.0), k.emission("sun", (1.0, 0.22, 0.02), 0.9), seg=48), "sun")
    k.tag(k.sphere("sun_corona", 24, (4.0, 44, 7.0), k.glow_falloff("corona", (1.0, 0.3, 0.04), 0.9, 1.5), seg=48), "sun")
    k.light("AREA", (2.5, 18, 6), (1.0, 0.5, 0.15), 6000, 10, target=(1.5, 0, 2.5))
    k.light("AREA", (-2.5, -4, 3.5), (1.0, 0.8, 0.6), 1400, 3, target=(1.5, 0.3, 2.6))
    # Surya on his wheel
    gold = k.mat("gold", (1.0, 0.68, 0.25), 0.3, metal=1.0)
    w = k.wheel((1.6, 0.4, 0.9), r=0.9, spokes=12, m=gold, rim_m=gold, face=20)
    k.tag(w, "wheel")
    h = k.hero("karna", (1.6, 0.3, 1.75), face=70, pose_name="braced", scale=1.0)
    A.slim(h, 0)
    k.tag(h.rig, "surya")
    hd = A.bone_world(h, "head")
    k.tag(k.cyl("kirita", 0.13, 0.32, (hd.x, hd.y, hd.z + 0.12), gold, seg=12, r2=0.06), "surya")
    crim = k.mat("uttariya", (0.7, 0.04, 0.05), 0.6)
    pts = [Vector((hd.x + 0.2 + 0.32 * t, hd.y + 0.1 + 0.05 * t, hd.z - 0.5 - 0.1 * t + 0.15 * math.sin(t * 1.2))) for t in range(9)]
    k.tag(k.ribbon("uttariya", pts, [0.08 + 0.01 * t for t in range(9)], crim, up=(0, 1, 0.2)), "surya")
    pink = k.mat("lotus", (1.0, 0.4, 0.6), 0.5, emit=(1.0, 0.35, 0.55), emit_strength=0.6)
    hl = A.bone_world(h, "hand_fk.L")
    for i in range(2):
        k.tag(k.sphere(f"lotus{i}", 0.11, (hl.x - 0.1 * i, hl.y, hl.z + 0.25 + 0.3 * i), pink, seg=10, scale=(1, 1, 0.8)), "surya")
    # ghostly white steeds charging left
    ghost = k.mat("ghost_horse", (0.85, 0.75, 0.85), 0.8, emit=(0.6, 0.4, 0.6), emit_strength=0.4)
    for i, (x, y, z) in enumerate([(-4.5, 3.5, 0.6), (-6.2, 5.0, 1.2), (-3.4, 6.0, 1.6), (-7.5, 2.5, 0.3)]):
        hs = k.kit("krk_horse_white", (x, y, z), face=-90, m=ghost)
        hs.rotation_euler.y = math.radians(-12)
        k.tag(hs, "horses")
    mag = k.emission("reins", (1.0, 0.2, 0.75), 8)
    hr = A.bone_world(h, "hand_fk.R")
    for i, (x, y, z) in enumerate([(-3.2, 3.5, 2.3), (-4.8, 5.0, 2.9), (-2.2, 6.0, 3.3)]):
        p0, p1 = Vector(hr), Vector((x, y, z))
        pts = [p0.lerp(p1, j / 8) + Vector((0, 0, -0.35 * math.sin(math.pi * j / 8))) for j in range(9)]
        k.tag(k.ribbon(f"rein{i}", pts, [0.03] * 9, mag, up=(0, 1, 0)), "reins")
    for c in k.cloud_blobs((-6, 6, 1.5), (5, 4, 2.5), 14, r=(1.5, 3.0), color=(0.3, 0.14, 0.08), density=0.8, seed=3) or []:
        k.tag(c, "smoke")
    k.motes((0, 5, 3), (8, 6, 4), n=150, color=(1.0, 0.7, 0.3), strength=6, seed=5)
    k.camera((0.4, -5.0, 1.3), (0.9, 1, 2.55), lens=30)
    k.post(bloom=0.7, kuwahara=6, saturation=1.15, contrast=8, vignette=0.35)
