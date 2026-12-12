"""REF-0030 Astra charge-up in a dark crimson arena: Karna braced, cyan/magenta shockwave rings pulsing around him
(start beats). The reel's lower/upper thirds are a dark DAW UI; we keep those thirds dark (arena roof, floor)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna Charges an Astra in the Crimson Arena"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Hero braced, charging power (medium-low framing)", src="start_beats / shot_scale", tags=["karna"], min=0.03, where="center"),
    dict(item="Expanding cyan/magenta energy rings around the hero", src="vfx_elements / blender_tasks", tags=["rings"], min=0.03),
    dict(item="Dark crimson enclosed arena", src="atmosphere / palette", tags=["arena"], min=0.2),
    dict(item="Starburst flare at the charging hand", src="middle_beats / vfx", tags=["flare"], min=0.003),
    dict(item="Rising embers / sparks", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Medium-low camera", src="camera_angle", cam=dict(z_max=1.4, pitch_min=0)),
    dict(item="Crimson-black arena lit by cyan + magenta flashes, anime cel look", src="lighting / palette / style", visual=True),
]
VISUAL = {6: "pass: crimson-black arena, white/cyan/magenta ring streaks across the frame, posterized cel look; no DAW UI (not ours to copy)"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=-1.0)
    cam = Vector((0.5, -3.6, 0.8))
    k.world_sky(zenith=(0.02, 0.0, 0.01), horizon=(0.08, 0.01, 0.01), strength=0.3)
    red = k.mat("arena_red", (0.3, 0.03, 0.02), 0.8, emit=(0.6, 0.05, 0.02), emit_strength=0.5)
    floor = k.mat_noise("arena_floor", (0.12, 0.03, 0.02), (0.22, 0.06, 0.04), scale=2, rough=0.7)
    A = [k.cyl("arena_wall", 14, 9, (0, 0, 0), red, seg=48, r2=12)]
    A.append(k.cyl("arena_floor", 14, 0.1, (0, 0, -0.1), floor, seg=48))
    # broken rock spurs around the rim
    A.append(_s5.rocks(k, (0, 6, 0), (9, 3), 14, r=(0.8, 2.2), m=red, seed=3, flat=0.9, name="arena_rocks"))
    _s5.tag_all(k, A, "arena")
    h = k.hero("karna", (0, 0, 0), face=-10, pose_name="braced")
    k.tag(h.rig, "karna")
    cyan = k.emission("ring_cyan", (0.2, 0.95, 1.0), 10)
    mag = k.emission("ring_mag", (1.0, 0.15, 0.85), 10)
    R = [k.torus("ring0", 1.3, 0.03, (0, 0, 1.35), cyan, rot=(10, 0, 8), seg=96, minor=6),
         k.torus("ring1", 2.0, 0.04, (0, 0, 1.3), mag, rot=(7, -4, -6), seg=96, minor=6),
         k.torus("ring2", 2.9, 0.05, (0, 0, 1.95), k.emission("ring_w", (1.0, 0.9, 1.0), 12), rot=(5, 3, 4), seg=96, minor=6)]
    for o in R:
        o.visible_shadow = False
    _s5.tag_all(k, R, "rings")
    hand = Vector((0.55, -0.55, 1.35))
    fl = k.halo(tuple(hand), 0.18, color=(0.85, 0.9, 1.0), strength=15, face_to=cam, rings=1, rays=8, name="flare")
    k.tag(fl, "flare")
    k.tag(k.motes((0, 0, 1.5), (3, 2, 2), n=150, r=(0.01, 0.025), color=(1.0, 0.55, 0.2), strength=8, seed=2, name="embers"), "embers")
    k.light("POINT", (0, -0.5, 1.4), color=(0.3, 0.9, 1.0), energy=120, size=0.3)
    k.light("AREA", (2.5, 2, 2.5), color=(1.0, 0.1, 0.6), energy=250, size=2, target=(0, 0, 1.2))
    k.light("AREA", (-2.5, 2.5, 2), color=(1.0, 0.15, 0.05), energy=200, size=2, target=(0, 0, 1.2))
    k.camera(tuple(cam), (0, 0, 1.05), lens=28)
    k.post(bloom=0.6, bloom_threshold=1.0, posterize=10, ink=0.8, vignette=0.4, saturation=1.2, contrast=10)
