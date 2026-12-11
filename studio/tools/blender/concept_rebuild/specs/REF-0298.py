"""REF-0298 'Shvetatma' end beat: Bhishma on the bed of arrows (Sharasayya) at dusk on the emptied Kurukshetra
field, as a black-and-white ink / woodcut comic panel: dense cross-hatching, paper white, solemn high angle,
9:16 static art card (the reel's micro-zoom beat). Original staging: our kit field, arrows and a lying hero rig
dressed as the white-bearded grandsire."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Shvetatma: Bhishma on the Bed of Arrows (Ink Woodcut Panel)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhishma lying on his back, white-bearded grandsire, centre of the panel", src="end_beats / middle_beats", tags=["bhishma"], min=0.04),
    dict(item="Bed of arrows: dense shafts piercing and holding him above the ground", src="middle_beats / shot_scale", tags=["arrow_bed"], min=0.02),
    dict(item="Emptied Kurukshetra ground with spent arrows, a broken wheel and a fallen banner", src="mahabharata_application", tags=["field"], min=0.25),
    dict(item="Solemn high-angle framing over the bed of arrows", src="camera_angle", cam=dict(pitch_max=-35)),
    dict(item="Pure monochrome ink black and paper white, zero colour saturation", src="palette / art_style", visual=True),
    dict(item="Dense cross-hatching and graphic high-contrast ink-and-paper lighting", src="art_style / lighting", visual=True),
    dict(item="Tragic, stoic mythological gravity", src="atmosphere", visual=True),
]
VISUAL = {4: "pass: pure black ink on grey-white paper, zero colour", 5: "partial: hatch texture on ground and body reads as ink, but contrast is muddy grey rather than graphic", 6: "partial: bed of arrows and white hair/beard read from above, but Bhishma's body is still swallowed by the dark shaft bundle, so the solemn figure is weak"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(8)
    k.render_setup(samples=16, style="3d", exposure=0.0, look="None")
    k.world_sky(zenith=(0.9, 0.9, 0.88), horizon=(0.9, 0.9, 0.88), strength=1.0)
    Ld = (-0.55, 0.35, 0.75)
    body_m = a4.ink_hatch_mat("ink_body", Ld, tone=0.35, scale=40)
    ground_m = a4.ink_hatch_mat("ink_ground", Ld, tone=0.38, scale=34, ao=0.9, ao_dist=1.2)
    shaft_m = a4.ink_hatch_mat("ink_shaft", Ld, tone=0.55, scale=40)
    white = k.emission("paper_white", (0.93, 0.92, 0.88), 1.0)
    # field
    g = k.plane("ground", 60, 60, (0, 0, 0), ground_m)
    k.displace(g, strength=0.25, size=1.5)
    g.modifiers["sub"].levels = g.modifiers["sub"].render_levels = 5
    k.tag(g, "field")
    # Bhishma: lying on his back, head toward +Y, raised 0.75 m on the arrows
    h = k.hero("karna", (0, 0, 0), 0, "stand", tag_name="bhishma", silhouette=body_m)
    for o in h.rig.children_recursive:
        if any(w in o.name.lower() for w in ("crown", "mukut", "helmet", "kirit", "earring", "kundal")):
            o.hide_render = True
    h.rig.rotation_euler = (math.radians(-90), 0, 0)
    h.rig.location = (0, -0.9, 0.95)
    bpy.context.view_layer.update()
    head = a4.head_point(h, 0.4)
    chin = a4.head_point(h, 0.15)
    # long white beard and hair fanned on the arrows (paper white = untouched by the hatch)
    beard = k.join([k.cyl("beard", 0.1, 0.42, (0, 0, 0), white, r2=0.02, rot=(90, 0, 0))], "beard")
    beard.location = chin + Vector((0, -0.05, 0.12))
    hair = k.sphere("hair", 0.2, head + Vector((0, 0.18, -0.1)), white, scale=(1.4, 1.2, 0.35))
    k.tag(beard, "bhishma"); k.tag(hair, "bhishma")
    # the bed: arrows driven into the ground at angles, tips through and past the body
    bed = []
    for i in range(80):
        x = rnd.uniform(-0.45, 0.45)
        y = rnd.uniform(-1.0, 0.95)
        base = Vector((x * 1.8 + rnd.uniform(-0.2, 0.2), y + rnd.uniform(-0.2, 0.2), 0))
        top = Vector((x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.1, 0.1), rnd.uniform(0.6, 1.08)))
        bed.append(k.arrow(base, top, r=0.013, m=shaft_m, head_m=shaft_m, name=f"bed{i}"))
    # arrows standing out of his chest and limbs (the 'pierced' read from above)
    for i in range(12):
        p = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.9, 0.6), 1.0))
        bed.append(k.arrow(p - Vector((0, 0, 0.1)), p + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(0.5, 0.9))),
                           r=0.012, m=shaft_m, head_m=body_m, name=f"pierce{i}"))
    # pillow of three arrows under his head (Arjuna's gift)
    for i in range(3):
        bed.append(k.arrow(head + Vector((-0.3 + i * 0.3, 0.35, -0.9)), head + Vector((-0.2 + i * 0.2, 0.15, -0.1)), r=0.018,
                           m=body_m, head_m=body_m, name=f"pillow{i}"))
    for o in bed:
        k.tag(o, "arrow_bed")
    # spent arrows, broken wheel, fallen banner on the field
    field = []
    for i in range(90):
        p = Vector((rnd.uniform(-6, 6), rnd.uniform(-6, 8), 0))
        if abs(p.x) < 1.2 and -2 < p.y < 2:
            continue
        d = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 1)).normalized()
        field.append(k.arrow(p - d * 0.2, p + d * rnd.uniform(0.6, 1.0), r=0.012, m=shaft_m, head_m=shaft_m, name=f"spent{i}"))
    w = k.wheel((2.6, 2.4, 0.25), r=1.3, m=body_m, rim_m=body_m, face=30)
    w.rotation_euler = (0, math.radians(72), math.radians(30))
    field.append(w)
    field.append(k.ribbon("banner", [(-3.5, 2.5, 0.05), (-2.6, 3.6, 0.08), (-1.6, 4.0, 0.06), (-0.8, 4.8, 0.05)],
                          [0.6, 0.7, 0.6, 0.4], body_m))
    field.append(k.cyl("banner_pole", 0.04, 4.0, (-3.5, 2.5, 0.05), shaft_m, rot=(0, 90, 40)))
    for o in field:
        k.tag(o, "field")
    # solemn high angle, slightly off the vertical, panel framing his full length
    k.camera((0.7, -2.6, 4.6), (0, 0.1, 0.9), lens=32)
    k.post(ink=1.0, ink_color=(0.0, 0.0, 0.0), saturation=0.0, contrast=18, vignette=0.15)
