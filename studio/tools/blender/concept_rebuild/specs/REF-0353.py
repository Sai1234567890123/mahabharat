"""REF-0353 rebuilt as an original Hastinapura Rangabhumi blocking test (9:16, 3D lookdev): a low-angle hero run
as Karna sprints across the sand of the circular tournament arena toward camera, stepped low-poly sandstone tiers
looming behind in golden-hour haze. A diagonal screen wipe splits the frame: lower left is the matte gray-box
blocking pass (clay), upper right the sandstone-and-ochre lookdev, with a thin white seam, the way a scripted
Blender gray-box locks the camera arc before the asset swap. Dust spray kicks off his feet."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rangabhumi gray-box run: Karna sprints through the arena blocking pass"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Proxy hero run (Karna) mid-stride toward camera", src="start_beats / blender_tasks", tags=["karna"], min=0.03),
    dict(item="Low-poly circular stadium tiers looming behind", src="middle_beats / blender_tasks", tags=["arena"], min=0.2),
    dict(item="Arena sand floor", src="palette / end_beats", tags=["sand"], min=0.08),
    dict(item="Dust spray off the runner's feet", src="vfx_elements", tags=["dust"], min=0.008),
    dict(item="Low-angle hero-run camera", src="camera_angle", cam=dict(z_max=1.2, pitch_min=4)),
    dict(item="Gray-box blocking pass compared against the detailed lookdev in one frame", src="end_beats / art_style", visual=True),
    dict(item="Golden-hour haze over sandstone/ochre arena vs muted Blender gray", src="lighting / palette", visual=True),
]
VISUAL = {5: "pass: a diagonal white seam splits the frame and Karna himself: left half matte gray-box clay (proxy runner, floor, wall), right half the textured sandstone lookdev with his gold costume",
          6: "partial: warm golden-hour sun and pale haze on ochre sandstone versus muted Blender gray read clearly; from the low camera the stepped tiers merge into one tall ring wall (step tops are not visible), and the sky takes the top third"}


def _run(h):
    from moves import arm
    h.move("torso", (0, -0.12, -0.08))
    h.move("foot_ik.L", (0.02, -0.45, 0.3)); h.move("foot_ik.R", (-0.02, 0.45, 0.05))
    h.turn("chest", "X", 14, keep=True)
    arm(h, "R", (0.2, -0.6, -0.6), (0.1, -0.7, 0.6), (0.0, -0.6, 0.8))
    arm(h, "L", (0.2, 0.5, -0.8), (0.1, 0.3, -0.9), (0.0, 0.2, -1.0))
    h.fingers("L", 70); h.fingers("R", 70)


def build(k):
    import _agent5 as a5
    rnd = random.Random(353)
    k.POSES["run_353"] = _run
    k.render_setup(samples=16, style="3d", exposure=0.2)
    cam = (1.0, -7.5, 0.7)
    k.world_sky(zenith=(0.18, 0.28, 0.5), horizon=(0.95, 0.7, 0.42), ground=(0.4, 0.3, 0.2), strength=1.2,
                sun_dir=(-0.5, 1, 0.25), sun_color=(1.0, 0.78, 0.45), sun_glow=1.5, glow_size=0.012)
    k.sun(azimuth=235, elevation=22, color=(1.0, 0.78, 0.5), strength=3.5, angle=2)
    sand = k.mat_noise("sand", (0.55, 0.4, 0.24), (0.72, 0.56, 0.36), scale=2.0, rough=0.95, bump=0.2)
    k.tag(k.cyl("arena_sand", 15, 0.05, (0, 4, -0.05), sand, seg=48), "sand")
    k.ground(size=400, c1=(0.4, 0.3, 0.2), c2=(0.5, 0.38, 0.25), loc=(0, 0, -0.2))
    # low-poly stepped tiers (24 segments x 6 tiers) around the sand, plus a pillared top colonnade
    stone = k.mat_noise("sandstone", (0.55, 0.36, 0.2), (0.75, 0.55, 0.32), scale=3.0, rough=0.85, bump=0.3)
    A = []
    seg = 28
    for t in range(7):
        R = 15.0 + t * 1.9
        for s in range(seg):
            a = 2 * math.pi * s / seg
            w = 2 * math.pi * R / seg * 1.02
            A.append(k.box(f"tier{t}_{s}", (w, 1.9, 1.4 + t * 1.6), (R * math.sin(a), 4 + R * math.cos(a), (1.4 + t * 1.6) / 2),
                           stone, rot=(0, 0, -math.degrees(a))))
    R = 28.6
    for s in range(seg * 2):
        a = 2 * math.pi * s / (seg * 2)
        A.append(k.box(f"wall{s}", (2 * math.pi * R / (seg * 2) * 0.62, 1.2, 15.5), (R * math.sin(a), 4 + R * math.cos(a), 7.75),
                       stone, rot=(0, 0, -math.degrees(a))))
    for s in range(seg):
        a = 2 * math.pi * (s + 0.5) / seg
        A.append(k.box(f"gate_lintel{s}", (2 * math.pi * R / seg, 1.4, 1.2), (R * math.sin(a), 4 + R * math.cos(a), 15.8),
                       stone, rot=(0, 0, -math.degrees(a))))
    banner = k.mat("banner_ochre", (0.75, 0.32, 0.06), 0.8)
    for s in range(0, seg, 3):
        a = 2 * math.pi * s / seg
        A.append(k.box(f"banner{s}", (1.2, 0.05, 3.0), (27.8 * math.sin(a), 4 + 27.8 * math.cos(a), 13.0), banner,
                       rot=(0, 0, -math.degrees(a))))
    for o in A:
        k.tag(o, "arena")
    # the runner, mid-stride toward camera
    h = k.hero("karna", (0.55, -4.2, 0), face=-8, pose_name="run_353", tag_name="karna")
    # dust spray kicked off the sand behind his feet (opaque toon blobs, cheap)
    dm = k.mat("dust_m", (0.78, 0.62, 0.42), 1.0)
    k.tag(a5.blobs(k, "dust", (0.1, -3.6, 0.06), (0.7, 0.4, 0.06), 22, (0.04, 0.1), dm, seed=3, squash=(1.6, 1.0, 0.6)), "dust")
    k.motes((0, -3.4, 0.3), (1.2, 0.8, 0.3), n=60, r=(0.01, 0.025), color=(0.9, 0.75, 0.5), strength=0.6, seed=5,
            name="dust_motes")
    k.light("AREA", (3, -9, 3), color=(1.0, 0.85, 0.7), energy=500, size=4, target=(0, -4.2, 1.2))
    k.camera(cam, (0, 6, 2.4), lens=24, dof_target=(0, -4.2, 1.1), fstop=5.6)
    # gray-box half: lower left of the frame turns to matte clay, white seam on the diagonal
    a5.clay_wipe(k, a=-1.0, b=-0.75, c=-0.8, clay=(0.5, 0.5, 0.5), skip=("dust_motes_m",))
    k.post(mist=(30, 70, (1.0, 0.8, 0.55), 0.2), bloom=0.3, bloom_threshold=1.3, vignette=0.2, contrast=8, saturation=1.05)
