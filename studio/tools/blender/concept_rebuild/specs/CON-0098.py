"""CON-0098 EP01 Arjuna vs Karna: Krishna and Arjuna in quiet dialogue at their chariot before the fatal shot. Eye-level
medium two-shot, warm golden-hour Kurukshetra backlight with soft dusty rim, battlefield haze, golden sun-flare bloom
behind Arjuna. One rigged hero (Arjuna); Krishna is a kit figure in a dark-blue/gold material (no second rig allowed)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna and Arjuna at the Chariot, Before the Fatal Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna in a medium two-shot (dialogue framing)", src="original_shot_description", tags=["arjuna"], min=0.04),
    dict(item="Krishna facing him in the same shot", src="story_purpose", tags=["krishna"], min=0.015),
    dict(item="Their war chariot behind them", src="required_assets", tags=["chariot"], min=0.05),
    dict(item="Drifting battlefield dust / haze", src="vfx_requirements / vfx_elements", tags=["dust"], min=0.04),
    dict(item="Golden sun-flare bloom behind Arjuna", src="vfx_elements", tags=["sun"], min=0.004),
    dict(item="Eye-level / slight low conversational framing", src="camera_plan", cam=dict(z_min=1.0, z_max=1.8, lens_min=40)),
    dict(item="Warm golden-hour key with soft dusty rim; amber, saffron, antique gold, dusty sepia", src="lighting_plan", visual=True),
    dict(item="Reflective moral-dilemma tension amid battlefield haze", src="story_purpose / vfx_requirements", visual=True),
]
VISUAL = {6: "pass: warm amber golden-hour backlight, low sun disc and dusty sepia haze, antique-gold chariot; rim is soft rather than crisp", 7: "partial: two figures at their gilded chariot in hazy light read as a pause before battle, but Krishna is a stiff blue kit figure (no second rig) and both stand beside the chariot rather than on its deck, and Arjuna faces the lens more than Krishna"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.42, 0.3, 0.2), horizon=(1.0, 0.66, 0.32), ground=(0.35, 0.25, 0.15), strength=1.2,
                sun_dir=(-0.3, 1.0, 0.12), sun_color=(1.0, 0.72, 0.35), sun_glow=3.0, glow_size=0.1)
    k.sun(azimuth=165, elevation=11, color=(1.0, 0.68, 0.35), strength=5.0, angle=2)
    k.ground(size=400, c1=(0.42, 0.3, 0.17), c2=(0.55, 0.4, 0.24), scale=0.4, bump=0.3)
    cam = Vector((0.6, -4.4, 1.45))
    # their chariot standing just behind them, three-quarter on
    ch = k.kit("krk_arjuna_chariot", (0.6, 4.2, 0), 70, 1.0)
    k.tag(ch, "chariot")
    # Arjuna (rigged) turned toward Krishna, bow lowered
    h = k.hero("arjuna", (0.9, 0.3, 0), face=-35, pose_name="stand", scale=1.0)
    # Krishna: kit figure in dark blue with a gold sash, turned toward Arjuna
    kb = k.mat("krishna_blue", (0.06, 0.1, 0.28), rough=0.5, metal=0.2)
    kr = k.kit("krk_pandava_archer_b", (-0.75, 0.7, 0), 215, 1.0, kb)
    k.tag(kr, "krishna")
    # golden sun disc low behind Arjuna's shoulder
    sp = Vector((6, 60, 7))
    k.tag(k.halo(tuple(sp), 3.2, color=(1.0, 0.72, 0.3), strength=14, face_to=tuple(cam), rings=1, rays=0, name="sunflare"), "sun")
    k.tag(k.sphere("sun_core", 1.3, tuple(sp), k.emission("sun_core_m", (1.0, 0.88, 0.6), 30), seg=20), "sun")
    # battlefield haze: dust banks behind, far silhouettes of the armies
    k.tag(A.solid_clouds((0, 28, 1.5), (24, 4, 1.5), n=18, r=(2.5, 5), c1=(0.6, 0.42, 0.24), c2=(0.78, 0.58, 0.34), seed=2, emit=0.5,
                         name="dust"), "dust")
    sil = k.silhouette_mat(color=(0.12, 0.08, 0.05))
    k.soldier_line(-20, 20, 40, 22, kind="krk_kaurava_soldier", m=sil, seed=4)
    k.tag(k.motes((0.2, 0.8, 1.4), (3, 2, 1.2), n=150, r=(0.004, 0.012), color=(1.0, 0.8, 0.5), strength=5, seed=3, name="motes"), "dust")
    # soft warm fill from camera side, dusty rim from behind
    k.light("AREA", (1.8, -3.0, 2.0), color=(1.0, 0.72, 0.45), energy=120, size=3, target=(0.2, 0.5, 1.4))
    k.light("SPOT", (0.5, 4.0, 3.0), color=(1.0, 0.62, 0.28), energy=1500, size=0.4, target=(0.2, 0.4, 1.4), spot=40)
    k.camera(tuple(cam), (0.05, 0.6, 1.3), lens=50, dof_target=(0.4, 0.5, 1.4), fstop=2.8)
    k.post(mist=(10, 60, (0.85, 0.6, 0.35), 0.45), bloom=0.6, saturation=1.05, contrast=8, vignette=0.3)
