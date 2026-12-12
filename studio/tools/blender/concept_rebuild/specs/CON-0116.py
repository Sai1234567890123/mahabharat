"""CON-0116 Karna, kavacha and kundala blazing, flings his arms wide at the centre of a smoky greyscale battlefield, flanked
by charcoal warriors. Selective colour: only Karna holds warm bronze-gold, lit by a hard top rim and the gold sparks
flaring off his palms; a crimson brush-stroke slash replaces the reel's red text. Cel-shaded war-poster look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kavacha-Kundala: Karna Defiant in Selective Gold"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium shot, arms outstretched, centred", src="original_shot_description", tags=["karna"], min=0.04),
    dict(item="Kavacha and kundala glowing gold on him", src="story_purpose", tags=["kavach"], min=0.002),
    dict(item="Monochrome warriors flanking him", src="original_shot_description", tags=["warriors"], min=0.03),
    dict(item="Golden sparks flaring around his hands", src="vfx_elements", tags=["sparks"], min=0.001),
    dict(item="Smoky dark desaturated background", src="atmosphere", tags=["smoke"], min=0.15),
    dict(item="Eye-level frontal heroic framing", src="camera_angle", cam=dict(z_max=1.9, pitch_min=-6)),
    dict(item="Greyscale/charcoal world, warm bronze-gold only on Karna, crimson accent; top rim light", src="lighting_plan / palette", visual=True),
]
VISUAL = {6: "partial: grey smoke wall and charcoal flanking warriors against a warm bronze-gold Karna with kavach glow and palm sparks reads as selective colour; the warriors go near-black rather than silver-grey and the crimson brush slash renders as a flat red bar"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.12, 0.13), horizon=(0.4, 0.39, 0.37), ground=(0.1, 0.1, 0.1), strength=1.0)
    k.ground(size=300, c1=(0.12, 0.12, 0.12), c2=(0.2, 0.2, 0.2), scale=0.5, bump=0.3)
    # smoke wall behind: grey cloud masses
    sm = k.mat_noise("smoke_m", (0.22, 0.22, 0.23), (0.48, 0.47, 0.45), scale=1.0, rough=1.0, bump=0.2)
    k.tag(A.cloud_bank((0, 16, 3), (16, 3, 4), n=26, r=(2.5, 5), m=sm, seed=4, name="smoke", disp=1.2), "smoke")
    # flanking warriors in charcoal grey (two ranks), some raising weapons
    g1 = k.mat("grey_war", (0.16, 0.16, 0.17), 0.7)
    g2 = k.mat("grey_war2", (0.3, 0.3, 0.3), 0.8)
    for side in (-1, 1):
        k.soldier_line(side * 1.6, side * 4.5, 1.5, 4, kind="krk_kaurava_soldier", m=g1, seed=3 + side, face=side * -12,
                       jitter=0.3, scale=1.05, tag_name="warriors")
        k.soldier_line(side * 2.4, side * 7, 5, 6, kind="krk_pandava_archer_b", m=g2, seed=6 + side, face=side * -8,
                       jitter=0.4, tag_name="warriors")
    # Karna, full colour, arms wide
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="arms_wide")
    bpy.context.view_layer.update()
    pb = h.pb
    chest = h.rig.matrix_world @ pb["DEF-spine.003"].head if "DEF-spine.003" in pb else Vector((0, 0, 1.35))
    head = h.rig.matrix_world @ pb["head"].head if "head" in pb else chest + Vector((0, 0, 0.35))
    cam = Vector((0, -4.6, 1.45))
    k.tag(k.halo(tuple(chest + Vector((0, -0.17, 0))), 0.09, color=(1.0, 0.75, 0.3), strength=1.3, face_to=tuple(cam),
                 rays=8, name="kavach"), "kavach")
    for s in (-1, 1):
        k.tag(k.sphere(f"kundal{s}", 0.02, tuple(head + Vector((0.085 * s, 0, 0.05))), k.emission("kundal_m", (1.0, 0.6, 0.15), 25),
                       seg=8), "kavach")
    # palm sparks
    for s in ("L", "R"):
        p, _ = A.hand_pos(h, s)
        k.tag(k.halo(tuple(p + Vector((0, -0.05, 0))), 0.08, color=(1.0, 0.8, 0.35), strength=1.3, face_to=tuple(cam), rays=10,
                     name=f"palm_{s}"), "sparks")
        k.tag(A.embers(tuple(p), (0.25, 0.15, 0.25), n=40, color=(1.0, 0.75, 0.3), strength=18, seed=1 if s == "L" else 2,
                       streak=0.06, name=f"spark_{s}"), "sparks")
        k.light("POINT", tuple(p + Vector((0, -0.15, 0))), color=(1.0, 0.7, 0.3), energy=20, size=0.1)
    # crimson brush-stroke slash across the smoke (stands in for the reel's red title text)
    cr = k.emission("crimson_m", (0.75, 0.04, 0.03), 2.0)
    k.tag(k.ribbon("crimson_slash", [(-3.0, 6, 2.9), (-1.4, 6, 3.15), (0.9, 6, 3.05), (2.8, 6, 3.35)],
                   [0.04, 0.4, 0.3, 0.0], cr, up=(0, 1, 0)), "crimson")
    # top-down warm rim on Karna only; cool dim fill
    k.light("SPOT", (0, 1.2, 5.5), color=(1.0, 0.75, 0.4), energy=900, size=0.3, target=(0, 0, 1.4), spot=35)
    k.light("SPOT", (-1.5, -3.0, 3.0), color=(1.0, 0.78, 0.5), energy=250, size=0.5, target=(0, 0, 1.3), spot=25)
    k.light("AREA", (0, -6, 2), color=(0.7, 0.72, 0.75), energy=80, size=6, target=(0, 0, 1.2))
    k.light("AREA", (0, 9, 9), color=(0.8, 0.8, 0.82), energy=3000, size=10, target=(0, 16, 3))
    k.camera(tuple(cam), (0, 0, 1.35), lens=40)
    k.post(mist=(8, 30, (0.25, 0.24, 0.23), 0.4), bloom=0.4, posterize=10, ink=0.9, contrast=14, vignette=0.4)
