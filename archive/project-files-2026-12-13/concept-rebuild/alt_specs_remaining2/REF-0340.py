"""REF-0340 Forest elephant clash: in a dusty jungle clearing at golden hour, a war elephant charges Arjuna as shafts
of sunlight pierce the canopy and the dust, a waterfall glinting behind the trees (middle beats 034-050: charging war
elephants, sunbeam-lit forest). The reel is landscape; TARGET_CELL (1, 5) is a 9:16 strip of stacked
forest-sunbeam frames, so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Faces the War Elephant in the Sunbeam Forest"
TARGET_CELL = (1, 5)
CHECKLIST = [
    dict(item="Charging war elephant", src="middle_beats", tags=["elephant"], min=0.05),
    dict(item="Warrior facing it", src="middle_beats / mahabharata_application", tags=["arjuna"], min=0.01),
    dict(item="Golden sunbeams piercing the forest dust", src="lighting / vfx", tags=["sunbeams"], min=0.04),
    dict(item="Deep emerald jungle canopy and trunks", src="palette", tags=["forest"], min=0.2),
    dict(item="Dust plumes", src="vfx_elements", tags=["dust"], min=0.03),
    dict(item="Waterfall mist in the background", src="vfx_elements", tags=["waterfall"], min=0.005),
    dict(item="Low hero angle", src="camera_angle", cam=dict(z_max=1.5, pitch_min=0)),
    dict(item="Chiaroscuro golden-hour beams through dust; emerald, ochre, warm gold; photoreal", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: dark jungle clearing cut by golden sunbeams through dust, war elephant and warrior in the shaft, waterfall glint; the elephant and Arjuna read small and the canopy is blobby"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((-1.5, -7.5, 0.8))
    k.world_sky(zenith=(0.05, 0.06, 0.04), horizon=(0.35, 0.3, 0.18), ground=(0.08, 0.06, 0.03), strength=0.7)
    k.ground(c1=(0.15, 0.1, 0.05), c2=(0.3, 0.22, 0.12), scale=0.6)
    el = k.kit("krk_war_elephant", (1.2, 5, 0), face=200, m=None)
    k.tag(el, "elephant")
    h = k.hero("arjuna", (-0.8, -1.0, 0), face=160, pose_name="braced")
    k.tag(h.rig, "arjuna")
    bark = k.mat("bark", (0.07, 0.05, 0.03), 0.9)
    leaf = k.mat_noise("canopy", (0.02, 0.06, 0.02), (0.08, 0.16, 0.05), scale=4)
    rnd = random.Random(5)
    F = []
    for i in range(14):
        side = -1 if i % 2 else 1
        F.append(k.tree((side * rnd.uniform(5, 14), rnd.uniform(2, 22), 0), h=rnd.uniform(14, 20), trunk_r=rnd.uniform(0.5, 1.0),
                        canopy_r=rnd.uniform(6, 9), bark=bark, leaf=leaf, seed=i, name=f"tree{i}", canopy_blobs=8))
    _s5.tag_all(k, F, "forest")
    B = []
    for i in range(6):
        b = k.sphere(f"beam{i}", 1.0, (rnd.uniform(-5, 5), rnd.uniform(4, 16), 8), k.glow_falloff(f"beam_m{i}", (1.0, 0.75, 0.4), 1.2, 1.5),
                     seg=20, scale=(rnd.uniform(0.6, 1.4), rnd.uniform(0.6, 1.4), 12))
        b.rotation_euler = (0.35, -0.25, 0)
        b.visible_shadow = False
        B.append(b)
    _s5.tag_all(k, B, "sunbeams")
    D = k.dust_kick((0.5, 2.5, 0.5), (3, 2.5, 0.7), n=20, color=(0.8, 0.6, 0.35), density=0.6, seed=2)
    _s5.tag_all(k, D, "dust")
    wf = k.mat("waterfall", (0.85, 0.9, 0.95), 0.3, emit=(0.8, 0.85, 0.9), emit_strength=0.8)
    k.tag(k.box("waterfall", (3, 0.5, 25), (2, 40, 12.5), wf), "waterfall")
    k.sun(160, 30, color=(1.0, 0.75, 0.45), strength=6)
    k.light("AREA", (-3, -4, 3), color=(1.0, 0.8, 0.6), energy=200, size=3, target=(0, 2, 1.5))
    k.camera(tuple(cam), (0.2, 3, 2.6), lens=24)
    k.post(mist=(8, 60, (0.6, 0.45, 0.25), 0.35), bloom=0.7, bloom_threshold=0.85, vignette=0.4, saturation=1.1, contrast=14)
