"""REF-0078 Ganesha, scribe of the Mahabharata (reel 9:16): a serene, front-facing crimson storybook Ganesha bust,
chest-up and symmetrical, marigold crown and halo, pearl necklace, white flower behind one ear, a broken right tusk
(he broke it to write the epic), against a flat periwinkle sky with graphic white cloud shapes and a few motes.
Built from primitives (no Ganesha rig exists); flat storybook shading via posterize + ink. Original design."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ganesha the Scribe, Storybook Portrait"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Front-facing crimson Ganesha bust filling the frame", src="start beats / shot_scale", tags=["ganesha"], min=0.35),
    dict(item="Marigold crown and halo behind the head", src="start beats / lighting", tags=["crown"], min=0.04),
    dict(item="Pearl necklace and white flower behind the ear", src="start beats", tags=["pearls"], min=0.005),
    dict(item="Periwinkle backdrop with white cloud shapes", src="palette / vfx", tags=["clouds"], min=0.02),
    dict(item="Eye-level straight-on locked portrait", src="camera_angle", cam=dict(pitch_max=5, pitch_min=-5)),
    dict(item="Soft flat storybook light, crimson / marigold / periwinkle / white palette", src="lighting / palette", visual=True),
    dict(item="Serene attentive expression, painterly 2D feel", src="end beats / art_style", visual=True),
]
VISUAL = {5: "partial: flat posterized storybook light with crimson body, marigold crown and halo and white inked clouds reads; the backdrop renders saturated royal blue rather than soft periwinkle", 6: "partial: symmetrical front-facing bust with broken tusk reads as a 2D storybook cutout, but the primitive face is blocky, the brow bump makes the gaze stern rather than serene, and the pearl necklace hides behind the trunk and chest"}


def build(k):
    import math
    import _s1 as S
    from mathutils import Vector
    sc = k.render_setup(samples=20, style="anime", exposure=-0.2)
    sc.view_settings.view_transform = "Standard"
    k.world_sky(zenith=(0.5, 0.45, 1.0), horizon=(0.55, 0.5, 1.0), ground=(0.4, 0.35, 0.8), strength=1.5)
    k.light("AREA", (0, -6, 3), color=(1.0, 0.95, 0.9), energy=700, size=6, target=(0, 0, 1.5))
    k.light("AREA", (-4, -3, 2), color=(1.0, 0.8, 0.8), energy=300, size=4, target=(0, 0, 1.5))
    peri = k.emission("periwinkle", (0.25, 0.1, 0.95), 0.8)
    bg = k.plane("backdrop", 20, 20, (0, 3, 1.5), peri, rot=(90, 0, 0))
    k.tag(bg, "sky")
    white = k.emission("cloud_white", (1, 1, 1), 1.6)
    CL = []
    for i, (x, z, s) in enumerate(((-0.95, 3.2, 0.38), (1.0, 3.35, 0.32), (-1.05, 2.6, 0.28), (1.05, 2.65, 0.3), (-0.85, 3.7, 0.25))):
        for j in range(3):
            CL.append(k.sphere(f"cloud{i}_{j}", s * (1 - 0.25 * j), (x + (j - 1) * s * 0.8, 0.6, z + (0.15 if j == 1 else 0)), white,
                               seg=16, scale=(1, 0.2, 0.8)))
    CL.append(k.motes((-1.0, 0.5, 2.9), (0.15, 0.1, 0.6), n=20, r=(0.02, 0.04), color=(1, 1, 0.9), strength=4, seed=2))
    S.tag_all(CL, "clouds")
    crim = k.mat("crimson_skin", (0.6, 0.01, 0.06), rough=0.7)
    crim_d = k.mat("crimson_dark", (0.35, 0.005, 0.04), rough=0.8)
    G = []
    G.append(k.sphere("head", 0.62, (0, 0, 1.75), crim, seg=32, scale=(1, 0.9, 1.0)))
    G.append(k.sphere("brow_bump", 0.35, (0, -0.35, 1.95), crim, seg=24, scale=(1.4, 0.7, 0.8)))
    for s in (-1, 1):                                     # big fan ears
        e = k.sphere(f"ear{s}", 0.7, (s * 0.85, 0.1, 1.65), crim_d, seg=24, scale=(0.75, 0.12, 0.95))
        e.rotation_euler = (0, math.radians(-12 * s), math.radians(-18 * s))
        G.append(e)
    # trunk: tapering chain curling to his left at the tip
    pts = []
    for i in range(16):
        t = i / 15
        pts.append(Vector((0.35 * t * t, -0.55 + 0.1 * t, 1.55 - 1.0 * t + 0.35 * t ** 3)))
    for i, p in enumerate(pts):
        G.append(k.sphere(f"trunk{i}", 0.2 * (1 - 0.6 * i / 15), tuple(p), crim, seg=14))
    G.append(k.cyl("neck", 0.5, 0.6, (0, 0.05, 0.85), crim, seg=24))
    G.append(k.sphere("chest", 1.0, (0, 0.15, 0.2), crim, seg=32, scale=(1.25, 0.7, 0.75)))
    for s in (-1, 1):
        G.append(k.sphere(f"eye_white{s}", 0.09, (s * 0.22, -0.52, 1.82), k.mat("eye_w", (0.95, 0.95, 0.9), rough=0.5), seg=12,
                          scale=(1, 0.5, 1.15)))
        G.append(k.sphere(f"pupil{s}", 0.05, (s * 0.22, -0.57, 1.81), k.mat("pupil", (0.02, 0.01, 0.01), rough=0.3), seg=10,
                          scale=(1, 0.5, 1.1)))
    S.tag_all(G, "ganesha")
    gold = k.mat("marigold", (1.0, 0.7, 0.05), rough=0.35, metal=0.4)
    C = [k.cyl("crown", 0.42, 0.75, (0, 0.05, 2.2), gold, seg=24, r2=0.12),
         k.torus("crown_band", 0.45, 0.06, (0, 0.05, 2.25), gold, seg=32, minor=8),
         k.sphere("crown_jewel", 0.07, (0, -0.42, 2.38), k.emission("jewel", (0.1, 0.8, 0.3), 2), seg=10),
         k.disc("halo", 1.35, (0, 0.9, 2.05), k.emission("halo_m", (1.0, 0.6, 0.0), 1.0), rot=(90, 0, 0), seg=64)]
    S.tag_all(C, "crown")
    ivory = k.mat("tusk", (0.95, 0.92, 0.8), rough=0.4)
    tusks = [k.cyl("tusk_l", 0.06, 0.42, (0.3, -0.5, 1.4), ivory, seg=10, r2=0.015, rot=(-120, 20, 0)),
             k.cyl("tusk_r", 0.06, 0.16, (-0.3, -0.5, 1.4), ivory, seg=10, r2=0.05, rot=(-120, -20, 0))]   # broken tusk
    S.tag_all(tusks, "ganesha")
    pearl = k.mat("pearl", (1, 1, 0.97), rough=0.2)
    PR = []
    for i in range(23):
        a = math.radians(200 + 140 * i / 22)
        PR.append(k.sphere(f"pearl{i}", 0.055, (math.cos(a) * 0.95, -0.4 + 0.25 * abs(math.cos(a)), 0.95 + math.sin(a) * 0.45), pearl,
                           seg=10))
    for j in range(6):                                   # white flower behind the right ear
        a = 2 * math.pi * j / 6
        PR.append(k.sphere(f"petal{j}", 0.09, (0.95 + math.cos(a) * 0.12, -0.05, 2.25 + math.sin(a) * 0.12), pearl, seg=10,
                           scale=(1, 0.4, 0.6)))
    S.tag_all(PR, "pearls")
    k.camera((0, -6.0, 1.6), (0, 0, 1.6), lens=50)
    k.post(posterize=8, ink=0.8, saturation=1.25, contrast=6, kuwahara=3)
