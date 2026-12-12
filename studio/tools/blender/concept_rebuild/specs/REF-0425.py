"""REF-0425 Colour-script key, indigo twilight: Arjuna sits as a small traveller on a rocky cliff edge above layered
mountain ranges fading into blue haze, a thin peach-violet glow on the horizon under an indigo sky (end beats: cliff
traveller -> indigo twilight colour key, the slate look proposed for Kurukshetra eve). Anime look. The reel is landscape;
TARGET_CELL (2, 7) is a 9:16 strip of stacked teal / sunset / indigo keys, so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Indigo Twilight Colour Key: Arjuna on the Cliff before Kurukshetra"
TARGET_CELL = (2, 7)
CHECKLIST = [
    dict(item="Lone traveller on the cliff edge", src="end_beats", tags=["arjuna"], min=0.003),
    dict(item="Rocky cliff in the foreground", src="end_beats", tags=["cliff"], min=0.1),
    dict(item="Layered mountain ranges fading into haze", src="end_beats / vfx", tags=["mountains"], min=0.15),
    dict(item="Indigo twilight sky with a peach-violet horizon glow", src="palette / lighting", tags=["sky_glow"], min=0.01),
    dict(item="Vast wide landscape silhouette framing", src="camera_angle", cam=dict(pitch_min=-15, pitch_max=8)),
    dict(item="Indigo / slate twilight with a warm horizon accent; misty atmospheric depth; anime colour key", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = Vector((-2.5, -5.0, 6.0))
    k.world_sky(zenith=(0.04, 0.06, 0.2), horizon=(0.55, 0.42, 0.6), ground=(0.05, 0.06, 0.15), strength=1.4)
    rock = k.mat_noise("cliff_rock", (0.06, 0.07, 0.14), (0.16, 0.16, 0.28), scale=3, bump=0.6)
    cl = k.box("cliff", (10, 10, 8), (-3, -2, -4), rock)
    sub = cl.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 4; sub.subdivision_type = "SIMPLE"
    k.displace(cl, strength=0.8, size=1.5, seed=3)
    cl.modifiers.move(1, 0)
    k.tag(cl, "cliff")
    k.tag(_s5.rocks(k, (-2, 1.5, 0.0), (3, 1.5), 8, r=(0.3, 0.8), m=rock, seed=2), "cliff")
    h = k.hero("arjuna", (0.4, 1.8, 0.0), face=150, pose_name="kneel", scale=1.2)
    k.tag(h.rig, "arjuna")
    M = []
    for i, (y, ht, c) in enumerate(((60, 18, (0.05, 0.06, 0.16)), (120, 30, (0.1, 0.11, 0.26)), (200, 45, (0.18, 0.18, 0.38)),
                                    (300, 60, (0.26, 0.25, 0.46)))):
        M.append(k.mountains((0, y, -25), 500, ht + 25, m=k.mat(f"range{i}", c, 1.0, emit=c, emit_strength=0.4), seed=i + 1, peaks=9))
    _s5.tag_all(k, M, "mountains")
    k.tag(k.sphere("sky_glow", 1.0, (0, 420, 5), k.glow_falloff("sky_glow_m", (1.0, 0.6, 0.55), 2.0, 1.0), seg=32, scale=(500, 10, 30)), "sky_glow")
    k.sun(170, 3, color=(1.0, 0.65, 0.6), strength=1.5)
    k.light("AREA", (-6, -6, 10), color=(0.5, 0.55, 1.0), energy=300, size=10, target=(0, 2, 0))
    k.camera(tuple(cam), (2, 40, 1.0), lens=28)
    k.post(mist=(20, 300, (0.3, 0.3, 0.55), 0.4), bloom=0.5, posterize=10, ink=0.6, vignette=0.3, saturation=1.1, contrast=10)
