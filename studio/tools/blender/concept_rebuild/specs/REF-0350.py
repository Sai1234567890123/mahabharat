"""REF-0350 as a Mahabharata frame (9:16): a Parva hero introduction card. Arjuna at full draw with his bow in a heroic
slight low angle, standing in front of huge bold crimson editorial type 'ARJUNA' on a warm ivory parchment backdrop,
with gold ornament rules and a gold arc behind him, glowing marigold-lotus particles drifting up, a clean warm studio
rim light and a red underglow from below."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Parva hero card: Arjuna on ivory and crimson"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero in a heroic 3D pose, centred and full figure", src="mahabharata_application / art_style",
         tags=["hero"], min=0.04, where="center"),
    dict(item="Bold crimson editorial title type behind the hero", src="art_style / palette", tags=["title"], min=0.04),
    dict(item="Warm ivory parchment backdrop", src="art_style / palette", tags=["backdrop"], min=0.2),
    dict(item="Gold ornaments framing the card", src="palette", tags=["ornament"], min=0.005),
    dict(item="Glowing marigold-lotus particles", src="vfx_elements", tags=["particles"], min=0.001),
    # particles min 0.001: small motes at 180x320 ID resolution
    dict(item="Eye-level to slight low-angle heroic framing", src="camera_angle", cam=dict(pitch_min=1)),
    dict(item="Clean warm studio rim light on ivory with a red underglow", src="lighting", visual=True),
    dict(item="Ivory, deep crimson, gold, marigold and charcoal palette", src="palette", visual=True),
]
VISUAL = {6: "partial: clean warm studio light on ivory with gold rim on the hero; the red underglow is only a faint pink patch at his feet", 7: "pass: ivory parchment, deep crimson type, gold rules and arc, marigold motes, dark costume accents"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(350)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.45, 0.38), horizon=(0.6, 0.55, 0.45), ground=(0.3, 0.25, 0.2), strength=0.5)
    # ivory parchment: backdrop and floor sweep
    ivory = k.mat_noise("ivory", (0.78, 0.7, 0.55), (0.88, 0.8, 0.64), scale=3, rough=0.9, bump=0.05)
    bd = k.plane("backdrop", 14, 16, (0, 3.6, 6.0), ivory, rot=(90, 0, 0))
    fl = k.plane("floor", 14, 10, (0, -1.4, 0.0), ivory)
    k.tag(bd, "backdrop")
    k.tag(fl, "backdrop")
    # crimson title type
    crimson = k.mat("crimson_type", (0.45, 0.01, 0.02), rough=0.6)
    t = a4.text_mesh(k, "ARJUNA", (0, 3.4, 2.75), 1.05, crimson, "title", font=a4.FONT_SANS_BOLD, extrude=0.03)
    t.scale.y = 1.9       # tall condensed editorial lettering (text local Y is up)
    k.tag(t, "title")
    sub = a4.text_mesh(k, "PANDAVA  ·  THIRD SON OF KUNTI", (0, 3.4, 0.9), 0.17, crimson, "subtitle",
                       font=a4.FONT_SANS_BOLD)
    k.tag(sub, "title")
    # gold ornaments: rules, arc and corner diamonds
    gold = k.mat("gold", (1.0, 0.7, 0.28), rough=0.3, metal=1.0)
    orn = [k.box("rule_top", (3.4, 0.03, 0.035), (0, 3.35, 3.95), gold), k.box("rule_bot", (3.4, 0.03, 0.035), (0, 3.35, 1.18), gold),
           k.torus("arc", 1.25, 0.025, (0, 3.0, 1.8), gold, rot=(90, 0, 0), seg=128, minor=8)]
    for sx in (-1, 1):
        orn.append(k.sphere(f"diam{sx}", 0.07, (sx * 1.8, 3.35, 3.95), gold, seg=4))
        orn.append(k.sphere(f"diamb{sx}", 0.07, (sx * 1.8, 3.35, 1.18), gold, seg=4))
    for o in orn:
        k.tag(o, "ornament")
    # Arjuna at full draw
    h = k.hero("arjuna", (0, 0.3, 0), face=-25, pose_name="bow_full_draw", tag_name="hero")
    bpy.context.view_layer.update()
    hl = h.rig.matrix_world @ h.pb["hand_fk.L"].head
    hr = h.rig.matrix_world @ h.pb["hand_fk.R"].head
    d = hr - hl
    th = math.atan2(d.y, d.x)
    bh = 1.9
    bw = k.bow(tuple(hl + Vector((0.18 * bh * math.cos(th), 0.18 * bh * math.sin(th), 0))), h=bh,
               m=k.mat("bow_lacquer", (0.12, 0.03, 0.02), rough=0.3, spec=0.8), rot=(0, 0, math.degrees(th)),
               string_m=k.emission("bowstring", (1.0, 0.85, 0.6), 0.8), name="gandiva", draw=max(0.0, d.length - 0.06 * bh - 0.18 * bh))
    k.tag(bw, "hero")
    # marigold-lotus particles rising
    k.tag(k.motes((0, 0.6, 1.6), (1.8, 1.0, 1.6), n=90, r=(0.015, 0.035), color=(1.0, 0.45, 0.05), strength=3, seed=5,
                  name="petals"), "particles")
    # studio light: warm key, strong warm rim, red underglow
    k.light("AREA", (-2.5, -3.0, 3.2), color=(1.0, 0.88, 0.72), energy=350, size=2.0, target=(0, 0.3, 1.2))
    k.light("SPOT", (1.6, 2.4, 3.0), color=(1.0, 0.75, 0.45), energy=900, size=0.3, target=(0, 0.3, 1.3), spot=35)
    k.light("SPOT", (-1.8, 2.2, 2.6), color=(1.0, 0.8, 0.55), energy=600, size=0.3, target=(0, 0.3, 1.3), spot=35)
    k.light("POINT", (0.2, -0.5, 0.1), color=(1.0, 0.08, 0.04), energy=250, size=0.4)
    k.light("AREA", (0, 1.0, 7.5), color=(1.0, 0.9, 0.75), energy=180, size=6.0, target=(0, 3.4, 2.5))
    k.camera((0.0, -5.0, 0.7), (0, 0.6, 1.7), lens=42)
    k.post(bloom=0.15, vignette=0.25, contrast=8, saturation=1.05)
