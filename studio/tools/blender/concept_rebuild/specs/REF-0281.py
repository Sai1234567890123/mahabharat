"""REF-0281 (reel, start beats: orb -> halo -> radial reveal) as a Mahabharata frame: the opening of Krishna's
Vishwaroopa. Krishna stands frontal and symmetrical in a black cosmic void, a small glowing orb in his raised palm,
concentric mandala rings opening behind his head, white radial ink speedlines bursting outward, and a swirl of
watching eyes and floating bubbles around him. Strict monochrome ink: black void, paper-white light, hard shadows,
ink outlines. Krishna is the one rig (rendered greyscale), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa opens: Krishna, the orb and the wheel of eyes"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Radiant Krishna, frontal and centred", src="start_beats / camera_angle", tags=["krishna"], min=0.04,
         where="center"),
    dict(item="Concentric mandala / orbital rings behind him", src="vfx_elements / mahabharata_application",
         tags=["mandala"], min=0.02),
    dict(item="Explosive radial ink speedlines", src="start_beats / vfx_elements", tags=["speedlines"], min=0.02),
    dict(item="Swirling cosmic eyes motif in the void", src="mahabharata_application / vfx_elements", tags=["eyes"],
         min=0.008),
    dict(item="Glowing orb in his palm", src="start_beats", tags=["orb"], min=0.001),
    dict(item="Symmetrical frontal deity framing", src="camera_angle", cam=dict(lens_min=40)),
    dict(item="Pure graphic B&W contrast: hard ink shadows, white silhouette rims on a black void, starburst rays",
         src="lighting", visual=True),
    dict(item="Strict monochrome ink black and paper white, manga line-art look", src="palette / art_style",
         visual=True),
]
VISUAL = {
    6: "pass: hard black-and-white graphic contrast: white mandala rings, a bright palm orb and radial ink speedlines "
       "burst from a black void, with white rims and hard ink shadows on Krishna",
    7: "partial: strict black and paper white with ink outlines; Krishna himself renders as dark noisy grey hatching "
       "rather than a radiant white figure, and the eye motif sits only at the top edge instead of swirling round him",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    rnd = random.Random(281)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.01, 0.01, 0.01), ground=(0, 0, 0), strength=0.2)
    cam = Vector((0, -4.6, 1.45))

    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="mudra", tag_name="krishna")
    bpy.context.view_layer.update()
    head = A3.bone_pt(h, ["head"], "tail") or Vector((0, 0, 1.75))
    hand = A3.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((0.35, -0.2, 1.3))

    # lights: hard white key from front-left, two strong white rims from behind
    k.light("SPOT", (-2.0, -3.5, 3.0), color=(1, 1, 1), energy=2200, size=0.1, target=(0, 0, 1.3), spot=30)
    k.light("SPOT", (1.6, 2.0, 2.6), color=(1, 1, 1), energy=1500, size=0.1, target=(0, 0, 1.4), spot=30)
    k.light("SPOT", (-1.6, 2.0, 2.6), color=(1, 1, 1), energy=1500, size=0.1, target=(0, 0, 1.4), spot=30)

    white = k.emission("ink_white", (1, 1, 1), 2.2)
    # orb in the palm
    k.tag(k.sphere("orb", 0.07, hand + Vector((0, -0.08, 0.08)), k.emission("orb_m", (1, 1, 1), 3.0), seg=16), "orb")
    # mandala rings behind the head (line art, no filled disc)
    M = [A3.sigil(k, head + Vector((0, 0.6, 0)), 0.75, white, face_to=cam, spokes=16, poly=8, name="mandala_in"),
         A3.sigil(k, head + Vector((0, 0.9, -0.2)), 1.45, white, face_to=cam, spokes=24, poly=12, name="mandala_out")]
    for o in M:
        k.tag(o, "mandala")
    # radial speedlines bursting from behind him
    sl = A3.starburst(k, head + Vector((0, 2.5, -0.4)), 44, r=(2.4, 5.5), w=0.07, m=white, cam=tuple(cam), seed=2,
                      name="speedlines")
    k.tag(sl, "speedlines")
    # spiral of eyes: almond white shape + black iris, facing the camera
    black = k.emission("ink_black", (0, 0, 0), 1.0)
    E = []
    for i in range(16):
        a = i * 0.75
        r = 1.5 + i * 0.14
        p = Vector((math.cos(a) * r, 1.8, 1.4 + math.sin(a) * r * 1.3))
        s = 0.12 + i * 0.008
        E.append(k.sphere(f"eye{i}", s, p, white, seg=16, scale=(2.2, 0.3, 0.9)))
        E.append(k.sphere(f"iris{i}", s * 0.55, p + Vector((0, -s * 0.35, 0)), black, seg=12, scale=(1, 0.3, 1)))
    for o in E:
        o.visible_shadow = False
        k.tag(o, "eyes")
    # floating space bubbles (thin rings)
    for i in range(10):
        p = Vector((rnd.uniform(-1.4, 1.4), rnd.uniform(-0.5, 1.0), rnd.uniform(0.2, 3.0)))
        if abs(p.x) < 0.5:
            p.x += 0.9 if p.x >= 0 else -0.9
        b = k.torus(f"bubble{i}", rnd.uniform(0.05, 0.14), 0.008, p, white, rot=(90, 0, 0), seg=32, minor=4)
        b.visible_shadow = False
        k.tag(b, "bubbles")

    k.camera(tuple(cam), (0, 0, 1.4), lens=45)
    k.post(posterize=4, ink=1.0, saturation=0.0, contrast=25, bloom=0.15, vignette=0.2, ink_color=(0, 0, 0))
