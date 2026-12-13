"""CON-0020 Corridor Gold-Ornament Catch-Lights. A warrior strides through a near-dark palace gallery lit only by
grazing oil-lamp light; indigo shadows, gold armlets catching the lamps. REF-0007 cell (4,4): dark green-black
corridor with a silhouetted figure (cell padded top/bottom with warm gold blur). Arjuna stands in for the warrior."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Corridor Gold-Ornament Catch-Lights"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Warrior striding through the corridor", src="description", tags=["hero"], min=0.04, where="center"),
    dict(item="Burnished gold keyura armlets catching light", src="description / assets", tags=["gold"], min=0.0004),
    dict(item="Near-dark carved palace corridor", src="description / assets", tags=["hall"], min=0.25),
    dict(item="Grazing warm oil lamps as the only light", src="description", tags=["lamps"], min=0.0005),
    dict(item="Medium-wide tracking camera", src="camera", cam=dict(lens_min=28, lens_max=50)),
    dict(item="Extreme low-key indigo shadows with metallic gold edges", src="lighting", visual=True),
    dict(item="Vermilion silk + burnished gold against deep temple shadow", src="palette", visual=True),
]
VISUAL = {5: "partial: low-key gallery lit only by lamp pools and a grazing warm key, indigo fill barely reads (shadows go black-brown, not indigo); small gold armlet tori catch light but read tiny",
          6: "partial: burnished gold lamps/armlets vs deep shadow read; Arjuna rig wears dark green dhoti, not vermilion silk; pose is a stand, not a stride"}


def build(k):
    import math
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.004, 0.005, 0.012), horizon=(0.01, 0.012, 0.025), strength=0.3)
    k.ground(c1=(0.03, 0.03, 0.04), c2=(0.06, 0.05, 0.06), scale=1.2, rough=0.65)
    stone = k.mat_noise("gallery_stone", (0.05, 0.05, 0.07), (0.16, 0.13, 0.12), scale=7, rough=0.7, bump=0.8)
    H = k.hall(length=36, width=6, h=5, spacing=3.5, m=stone, arches=True, back_wall=True, roof=True, name="gallery")
    for o in H:
        k.tag(o, "hall")
    # oil lamps on brackets along both walls: small flames + warm point lights that graze the pillars
    flame = k.emission("lamp_flame", (1.0, 0.55, 0.15), 40)
    brass = k.mat("lamp_brass", (0.6, 0.4, 0.12), rough=0.3, metal=1.0)
    L = []
    for i, y in enumerate((-1.5, 5.5, 12.5, 19.5, 26.5)):
        for side in (-1, 1):
            x = side * 2.55
            L.append(k.cyl(f"lamp_dish{i}{side}", 0.12, 0.05, (x, y, 1.6), brass, seg=12, r2=0.18))
            L.append(k.sphere(f"lamp_flame{i}{side}", 0.045, (x, y, 1.72), flame, seg=8, scale=(1, 1, 2.2)))
            k.light("POINT", (x - side * 0.15, y, 1.85), color=(1.0, 0.5, 0.18), energy=70 if i else 100, size=0.05)
    for o in L:
        k.tag(o, "lamps")
    # warrior striding toward camera, a little off axis
    h = k.hero("arjuna", (0.25, 3.0, 0), face=-8, pose_name="stand", scale=1.0, tag_name="hero")
    gold = k.mat("keyura_gold", (1.0, 0.7, 0.25), rough=0.18, metal=1.0)
    G = []
    for b in ("DEF-upper_arm.L", "DEF-upper_arm.R", "DEF-forearm.L", "DEF-forearm.R"):
        if b in h.pb:
            p = h.rig.matrix_world @ h.pb[b].head.lerp(h.pb[b].tail, 0.55 if "upper" in b else 0.85)
            d = (h.rig.matrix_world.to_3x3() @ (h.pb[b].tail - h.pb[b].head)).normalized()
            t = k.torus("keyura_" + b, 0.065, 0.018, p, gold, seg=24, minor=6)
            t.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            G.append(t)
    for o in G:
        k.tag(o, "gold")
    # a warm key lamp just ahead-left of him grazing his chest + a faint indigo bounce
    k.light("SPOT", (-1.0, 2.0, 1.9), color=(1.0, 0.55, 0.2), energy=220, size=0.05, target=(0.25, 3, 1.3), spot=35)
    k.light("AREA", (1.8, 5.5, 2.6), color=(1.0, 0.6, 0.25), energy=300, size=0.4, target=(0.25, 3, 1.4))   # gold rim
    k.light("AREA", (0, -6, 4.5), color=(0.18, 0.24, 0.9), energy=400, size=6, target=(0, 4, 1))
    k.camera((-0.7, -1.2, 1.3), (0.2, 3.5, 1.2), lens=35)
    k.post(mist=(4, 30, (0.02, 0.025, 0.05), 0.3), bloom=0.7, bloom_threshold=0.9, vignette=0.4, contrast=12)
