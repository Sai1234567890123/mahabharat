"""REF-0057 motion-comic title card: chest-up portrait of an intense warrior (Karna) with tilak and a crimson drape on
stark dark-teal negative space, a saffron brush-silhouette shape behind, flat cel shading with warm key and dark flat
shadows (2D vector/comic look). Original character, our hero rig."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Motion-Comic Title Card: Karna Bust on Dark Teal"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="Chest-up warrior portrait filling the lower frame", src="shot_scale / start_beats", tags=["hero"], min=0.2),
    dict(item="Crimson drape over the shoulders", src="start_beats / palette", tags=["drape"], min=0.04),
    dict(item="Saffron-orange brush silhouette shape behind the head", src="middle_beats / vfx", tags=["brush"], min=0.006),
    dict(item="Static front-facing medium bust framing", src="camera_angle", cam=dict(lens_min=40)),
    dict(item="Stark dark-teal negative space background", src="palette / atmosphere", visual=True),
    dict(item="Crisp graphic cel lighting: warm key on face, dark flat shadows, ink lines", src="lighting / art_style", visual=True),
]
VISUAL = {4: "pass: flat dark-teal negative space behind the bust (posterize removed: it crushed the teal to black)", 5: "partial: warm key and ink outlines read, but the rig shades as soft 3D, not flat cel blocks; crimson drape is a flat ribbon, no turban"}


def build(k):
    import _s4 as s
    from mathutils import Vector
    k.render_setup(samples=16, style="anime", exposure=0.0, look="None")
    k.world_sky(zenith=(0.03, 0.1, 0.11), horizon=(0.03, 0.1, 0.11), strength=1.0)
    cam = (0.0, -1.45, 1.42)
    h = k.hero("karna", (0, 0, 0), 0, "stand", tag_name="hero")
    head = s.bone(h, "head")
    crim = k.mat("crimson", (0.45, 0.02, 0.03), rough=0.7)
    pts = [(-0.22, -0.02, 1.45), (-0.12, -0.13, 1.33), (0.02, -0.15, 1.16), (0.16, -0.14, 1.0), (0.24, -0.1, 0.85)]
    d1 = k.ribbon("drape", pts, [0.1, 0.13, 0.14, 0.13, 0.12], crim, up=(0, -1, 0.2))
    d2 = k.ribbon("drape2", [(0.24, 0.0, 1.47), (0.3, -0.03, 1.2), (0.32, -0.02, 0.9)], [0.1, 0.12, 0.12], crim, up=(0, -1, 0))
    for o in (d1, d2):
        o.modifiers.new("sol", "SOLIDIFY").thickness = 0.02
        k.tag(o, "drape")
    tilak = k.box("tilak", (0.012, 0.005, 0.05), head + Vector((0, -0.1, 0.1)), k.emission("tilak_m", (0.9, 0.1, 0.05), 2))
    k.tag(tilak, "hero")
    # flat saffron brush silhouette behind (vector background mask)
    sm = k.emission("saffron", (0.85, 0.3, 0.04), 0.8)
    br = []
    import random
    rnd = random.Random(3)
    for i in range(5):
        x0 = rnd.uniform(-1.0, -0.4)
        z = 1.45 + i * 0.07 + rnd.uniform(-0.03, 0.03)
        br.append(k.ribbon(f"brush{i}", [(x0, 0.6, z), (x0 + 0.45, 0.6, z + 0.05), (x0 + 0.9, 0.6, z - 0.02)],
                           [0.03, rnd.uniform(0.04, 0.07), 0.01], sm, up=(0, 1, 0)))
    for o in br:
        k.tag(o, "brush")
    # cel lighting: hard warm key from front-left, weak teal fill
    k.light("SPOT", (-1.2, -1.6, 2.4), (1.0, 0.88, 0.72), 450, size=0.05, target=head, spot=40)
    k.light("AREA", (1.5, -0.8, 1.4), (0.2, 0.5, 0.55), 30, size=2, target=head)
    k.camera((0.0, -1.7, 1.5), (0.0, 0, 1.38), lens=60)
    k.post(posterize=0, ink=1.0, saturation=1.25, contrast=8)   # posterize crushes the dark teal to black
