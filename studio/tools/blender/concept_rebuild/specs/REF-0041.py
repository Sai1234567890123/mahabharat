"""REF-0041 Karna's dawn Surya Arghya at the Ganga ghat (reel 9:16): low river-level view into a molten amber sunrise
haze; Karna stands on the lower ghat steps, arms raised in offering, backlit; a rowboat with a saffron flag silhouetted
on the misty water, a temple shikhara rising through the haze, birds wheeling, floating diyas near the steps.
Original Hastinapura-ghat staging, no reel shots or people copied."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna's Surya Arghya at the Dawn Ghat"
TARGET_CELL = (0, 3)
CHECKLIST = [
    dict(item="Karna offering arghya, waist-deep below the ghat steps (backlit)", src="mahabharata_application", tags=["karna"], min=0.02),
    dict(item="Modular stone ghat steps", src="blender_tasks", tags=["ghat"], min=0.04),
    dict(item="Wooden rowboat with saffron flag silhouetted on the water", src="start beats / blender_tasks", tags=["boat"], min=0.005),
    dict(item="Misty temple spire silhouette", src="start beats", tags=["temple"], min=0.02),
    dict(item="Soaring birds and floating diyas", src="start / middle beats", tags=["birds", "diyas"], min=0.0005),
    dict(item="Low river-level angle", src="camera_angle", cam=dict(z_max=1.5)),
    dict(item="Blazing golden-orange sunrise backlight through volumetric dawn haze", src="lighting / vfx", visual=True),
    dict(item="Molten amber with cool teal shadow notes", src="palette", visual=True),
]
VISUAL = {6: "partial: molten amber dawn with a big soft sun behind the boat and spire; haze is a mist grade, no volumetric shafts; Karna reads front-lit rather than rim-backlit", 7: "partial: amber dominates; teal only as a faint fill, the reel's cyan shadow notes are missing. Sheet is 16:9 frames so the 9:16 cell mixes three frames: vs_target_cell is rough"}


def build(k):
    import math
    import random
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    sun_dir = Vector((0.15, 1.0, 0.12)).normalized()
    k.world_sky(zenith=(0.4, 0.18, 0.06), horizon=(1.0, 0.5, 0.15), ground=(0.3, 0.17, 0.08), strength=1.6,
                sun_dir=sun_dir, sun_color=(1.0, 0.8, 0.5), sun_glow=12.0, glow_size=0.02)
    k.sun(azimuth=180 + 8, elevation=7, color=(1.0, 0.7, 0.4), strength=3.0)
    water = k.mat("ganga", (0.12, 0.08, 0.05), rough=0.08)
    w = k.plane("water", 600, 600, (0, 0, 0.0), water)
    k.tag(w, "water")
    stone = k.mat_noise("ghat_stone", (0.22, 0.16, 0.11), (0.35, 0.27, 0.19), scale=3, rough=0.85, bump=0.4)
    steps = []
    for i in range(12):
        steps.append(k.box(f"step{i}", (0.6, 60, 0.3 * (i + 1)), (-1.2 - i * 0.6, 25, 0.15 * (i + 1) - 0.3), stone))
    S.tag_all(steps, "ghat")
    h = k.hero("karna", (-0.4, -1.5, -0.45), face=180 + 10, pose_name="arms_raised")
    # boat with saffron flag
    wood = k.mat("boat_wood", (0.05, 0.03, 0.02), rough=0.7)
    saffron = k.mat("saffron", (1.0, 0.4, 0.05), rough=0.6)
    hull = k.sphere("hull", 1.0, (3.5, 16, 0.1), wood, seg=20, scale=(2.6, 0.7, 0.35))
    mast = k.cyl("mast", 0.04, 3.2, (3.0, 16, 0.1), wood, seg=6)
    flag = k.box("flag", (0.9, 0.03, 0.55), (3.5, 16, 3.0), saffron)
    rower = k.kit("krk_pandava_archer", (4.3, 16, 0.15), face=90, m=k.silhouette_mat("rower_sil", (0.03, 0.02, 0.015)))
    S.tag_all([hull, mast, flag, rower], "boat")
    temple_m = k.mat("temple_sil", (0.12, 0.07, 0.04), rough=0.9)
    sp = k.spire((-12, 55, 0), h=26, r=5.5, m=temple_m)
    base = k.box("temple_base", (16, 10, 8), (-12, 55, 4), temple_m)
    S.tag_all([sp, base], "temple")
    rnd = random.Random(4)
    bm = k.mat("bird_m", (0.05, 0.03, 0.02), rough=1)
    birds = []
    for i in range(26):
        c = Vector((rnd.uniform(-10, 12), rnd.uniform(15, 40), rnd.uniform(6, 22)))
        s = rnd.uniform(0.25, 0.45)
        birds.append(k.ribbon(f"bird{i}", [c + Vector((-s, 0, s * 0.4)), c, c + Vector((s, 0, s * 0.4))], [0.06, 0.08, 0.06], bm,
                              up=(0, 1, 0)))
    S.tag_all(birds, "birds")
    flame = k.emission("diya_flame", (1.0, 0.6, 0.2), 30)
    diyas = []
    for i in range(9):
        p = Vector((rnd.uniform(-3, 3), rnd.uniform(-1, 5), 0.03))
        diyas.append(k.sphere(f"diya{i}", 0.05, tuple(p), flame, seg=8, scale=(1, 1, 1.6)))
    S.tag_all(diyas, "diyas")
    # dawn haze banks low on the river (cheap glow cards)
    k.light("AREA", (6, -12, 3), color=(0.4, 0.75, 0.8), energy=600, size=10, target=(-2, 0, 1))   # cool teal fill
    k.camera((1.2, -7.0, 0.8), (-0.6, 20, 4.5), lens=26, dof_target=(-0.4, -1.5, 1.2), fstop=5.6)
    k.post(mist=(20, 90, (0.95, 0.55, 0.22), 0.35), bloom=0.6, bloom_threshold=1.0, vignette=0.3, contrast=6, saturation=1.1)
