"""CON-0142 Heavyweight physicality & foreshortening reference for Bhima grappling in the Lakshagriha fire.
Hand-drawn 2D action look: a near-black heavyweight silhouette braced under a collapsing burning roof beam of the lac
palace, a wall of scarlet-orange fire behind, embers flying, low Dutch angle foreshortening up at him."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lakshagriha Inferno Heavyweight Grapple and Dutch Foreshortening"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heavyweight warrior (Bhima) straining under the load in foreshortened silhouette", src="original_shot_description / animation_requirements", tags=["hero"], min=0.05),
    dict(item="Collapsing charred Lakshagriha palace timber beams and pillars", src="story_purpose", tags=["beams"], min=0.05),
    dict(item="Intense scarlet-orange inferno flames, smoke, and sparks behind", src="lighting_plan / vfx_elements", tags=["fire"], min=0.06),
    dict(item="Dramatic tilted Dutch low-angle action framing", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.3, pitch_min=2)),
    dict(item="Fiery scarlet-orange backlight silhouetting dark foreground shapes with fiery rim edges", src="lighting_plan", visual=True),
    dict(item="Palette deep scarlet, vermilion, silhouette black, warm bronze; hand-drawn ink look", src="palette / art_style", visual=True),
]
VISUAL = {
    4: "pass: a wall of wavering scarlet-orange fire tongues backlights a near-black Bhima silhouette (karna rig scaled heavy, no Bhima rig) braced under the falling roof beam, charred pillars and beams in black with ember edges, embers streaking",
    5: "partial: scarlet, vermilion and silhouette black read with an inked 2D look; the flame cores posterize to pale peach rather than bronze-gold, and the graphite-on-white pencil strip of the reference is not built (one composited frame only)",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.006, 0.004), horizon=(0.42, 0.07, 0.02), ground=(0.02, 0.005, 0.004), strength=0.8)

    k.ground(size=120, c1=(0.03, 0.012, 0.008), c2=(0.09, 0.03, 0.015), scale=0.6, rough=0.85, bump=0.4)

    # Bhima (karna rig, scaled heavy) as a black silhouette, both fists high bracing the falling beam
    sil = k.emission("heavy_sil", (0.012, 0.004, 0.003), 1.0)
    h = k.hero("karna", (0.0, 0.0, 0.0), face=-15, pose_name="mace_lift", scale=1.2, silhouette=sil, tag_name="hero")
    bpy.context.view_layer.update()
    lh, _ = A.hand_pos(h, "L")
    rh, _ = A.hand_pos(h, "R")
    mid = (lh + rh) / 2 + Vector((0, 0, 0.12))

    char = k.mat("charred_beam", (0.03, 0.014, 0.01), rough=0.8)
    ember_edge = k.emission("beam_ember", (1.0, 0.28, 0.04), 2.2)
    beams = []
    # the beam he holds: from the floor behind-left, through his fists, up into the burning roof at right
    d = Vector((0.85, 0.25, 0.45)).normalized()
    b0 = k.box("held_beam", (0.32, 7.0, 0.32), (0, 0, 0), char)
    A.place_along(b0, mid - d * 3.6, mid + d * 3.4)
    b0.location = mid - d * 3.6 + d * 3.5   # box is centred: shift so it spans the two ends
    beams.append(b0)
    eg = k.box("held_beam_glow", (0.06, 6.2, 0.06), (0, 0, 0), ember_edge)
    A.place_along(eg, mid, mid + d)
    eg.location = mid + d * 0.3 + Vector((0, 0.17, 0.17))
    beams.append(eg)
    # charred palace pillars and a sagging roof frame, silhouetted against the fire
    for i, (x, y, tilt) in enumerate([(-3.2, 3.0, -8), (3.4, 3.6, 12), (-1.2, 6.0, 4), (1.8, 6.5, -14)]):
        p = k.box(f"pillar{i}", (0.42, 0.42, 6.5), (x, y, 3.0), char, rot=(0, tilt, 0))
        beams.append(p)
    beams.append(k.box("roof_beam", (9.0, 0.4, 0.45), (0.0, 4.2, 5.6), char, rot=(0, 9, 4)))
    beams.append(k.box("roof_beam2", (0.4, 7.0, 0.4), (-2.0, 3.0, 5.2), char, rot=(14, 0, 0)))
    for o in beams:
        k.tag(o, "beams")

    # wall of fire behind: many narrow wavering tongues, scarlet-orange layers kept under the anime clip
    import math
    import random
    rnd = random.Random(1420)
    layers = ((1.0, 0.62, 0.14, 2.4, 0.3), (1.0, 0.3, 0.04, 2.2, 0.65), (0.8, 0.07, 0.02, 1.8, 1.0))
    FR = []
    spots = [(-4.2, 4.6), (-3.0, 4.2), (-1.9, 5.0), (-0.8, 4.4), (0.3, 4.8), (1.4, 4.3), (2.5, 4.9), (3.6, 4.4), (4.6, 5.0),
             (-2.4, 7.0), (0.0, 7.4), (2.4, 7.2), (-0.9, 2.4), (0.7, 2.2)]
    for i, (fx, fy) in enumerate(spots):
        fh = rnd.uniform(1.4, 2.0) if fy < 3 else rnd.uniform(3.8, 6.2)
        fw = rnd.uniform(0.7, 1.0) if fy < 3 else rnd.uniform(0.9, 1.4)
        ph = rnd.uniform(0, 6.28)
        pts = [(fx + 0.3 * math.sin(ph + 2.2 * j) * (j / 6), fy, fh * j / 6) for j in range(7)]
        FR += A.flame_ribbon(pts, fw, layers=layers, name=f"inf_{i}", up=(0, 1, 0))
    FR.append(A.solid_clouds((0.0, 10.0, 6.5), (7.0, 1.5, 1.6), n=12, r=(1.4, 2.6), c1=(0.32, 0.03, 0.015),
                             c2=(0.6, 0.12, 0.03), seed=142, emit=0.5, name="scarlet_smoke"))
    FR.append(A.embers((0.0, 1.5, 2.0), (3.8, 2.0, 2.0), n=140, color=(1.0, 0.5, 0.1), strength=3.0, seed=142, streak=0.25))
    for o in FR:
        k.tag(o, "fire")

    # backlight from the fire: rims the beams and ground; nothing lights him from the front
    for loc, e in (((0.0, 3.2, 1.6), 700), ((-2.5, 3.8, 2.5), 400), ((2.6, 3.6, 2.2), 400)):
        L = k.light("POINT", loc, color=(1.0, 0.32, 0.06), energy=e, size=0.6)
        L.visible_camera = False

    k.camera((-1.1, -3.6, 0.6), (0.2, 0.8, 1.9), lens=26, roll=13)
    k.post(mist=(10, 40, (0.6, 0.1, 0.03), 0.3), bloom=0.6, posterize=9, ink=0.9, contrast=14, saturation=1.15, vignette=0.35)
