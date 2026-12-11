"""CON-0103 EP01 Arjuna vs Karna: "Shastra uthao, Parth!" Krishna's command beat. Medium-wide two-shot at their chariot,
Krishna (rigged) raising his hand in command with a glowing divine halo, Arjuna (kit figure, no second rig allowed) beside
him, strong dusk backlight, deep indigo sky, fiery orange horizon, embers drifting. Slight low heroic angle, painterly."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shastra Uthao Parth: Krishna's Command at the Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna commanding in the two-shot", src="story_purpose", tags=["krishna"], min=0.03),
    dict(item="Arjuna beside him", src="original_shot_description", tags=["arjuna_fig"], min=0.012),
    dict(item="Their chariot behind (backlit composition)", src="story_purpose / required_assets", tags=["chariot"], min=0.05),
    dict(item="Glowing divine halo behind Krishna", src="lighting_plan", tags=["halo"], min=0.01),
    dict(item="Ember overlays", src="original_shot_description / required_assets", tags=["embers"], min=0.001),
    dict(item="Slight low heroic angle, medium-wide", src="camera_plan", cam=dict(z_max=1.5, pitch_min=2, lens_min=28, lens_max=50)),
    dict(item="Strong dusk backlight and rim; fiery orange, deep indigo, luminous gold, Krishna-blue", src="lighting_plan", visual=True),
    dict(item="Sacred urgency, painterly 2.5D illustration look", src="vfx_requirements", visual=True),
]
VISUAL = {6: "partial: strong dusk backlight with gold rims, embers and a luminous gold halo; the sky reads fiery orange all over with no deep indigo, and Krishna-blue is lost in the backlight", 7: "partial: Krishna in a raised-arms command pose with a divine halo beside Arjuna at the gilded chariot reads as urgency, painterly kuwahara look; the halo blooms over Krishna's face and Arjuna is a kit figure (one rig per scene)"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.04, 0.16), horizon=(1.0, 0.42, 0.1), ground=(0.08, 0.05, 0.04), strength=1.2,
                sun_dir=(0.2, 1.0, 0.05), sun_color=(1.0, 0.55, 0.15), sun_glow=3.0, glow_size=0.1)
    k.sun(azimuth=175, elevation=6, color=(1.0, 0.55, 0.2), strength=5.0, angle=2)
    k.ground(size=400, c1=(0.16, 0.1, 0.06), c2=(0.26, 0.17, 0.1), scale=0.4, bump=0.3)
    cam = Vector((0.9, -4.6, 0.95))
    ch = k.kit("krk_arjuna_chariot", (0.4, 4.6, 0), 75, 1.0)
    k.tag(ch, "chariot")
    # Krishna rigged, arm raised in command
    k.hero("krishna", (-0.6, 0.6, 0), face=20, pose_name="arms_raised", scale=1.0)
    # golden divine halo behind his head
    k.tag(k.halo((-0.6, 1.0, 1.75), 0.55, color=(1.0, 0.8, 0.35), strength=14, face_to=tuple(cam), rings=2, rays=12, name="halo"), "halo")
    # Arjuna: kit archer beside him, bow lowered, head bowed
    am = k.mat("arjuna_m", (0.32, 0.2, 0.1), rough=0.5, metal=0.4)
    af = k.kit("krk_pandava_archer", (1.0, 0.9, 0), 160, 1.0, am)
    k.tag(af, "arjuna_fig")
    # battlefield haze and distant fires
    k.tag(A.solid_clouds((0, 30, 2), (24, 4, 2), n=18, r=(2.5, 5), c1=(0.2, 0.1, 0.07), c2=(0.45, 0.22, 0.1), seed=6, emit=0.4,
                         name="haze"), "haze")
    k.soldier_line(-20, 20, 22, 20, kind="krk_kaurava_soldier", m=k.silhouette_mat(), seed=5)
    k.tag(A.embers((0, 2, 1.5), (5, 3, 1.5), n=220, color=(1.0, 0.45, 0.1), strength=25, seed=4, streak=0.18, dirn=(0.4, 0, 1),
                   name="embers"), "embers")
    # warm rim from behind, cool indigo fill from the front
    k.light("SPOT", (-0.2, 4.0, 2.6), color=(1.0, 0.55, 0.2), energy=2200, size=0.3, target=(0, 0.7, 1.3), spot=40)
    k.light("AREA", (1.5, -3.5, 1.6), color=(0.45, 0.5, 1.0), energy=90, size=2.5, target=(0, 0.7, 1.2))
    k.camera(tuple(cam), (0.1, 1.5, 1.45), lens=35)
    k.post(mist=(10, 60, (0.6, 0.3, 0.15), 0.35), bloom=0.7, kuwahara=6, saturation=1.2, contrast=10, vignette=0.35)
