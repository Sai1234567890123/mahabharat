"""REF-0119 reel rebuild (framing/light/palette only): title-card pose of Arjuna kneeling, seen from a low three-quarter
back angle, Gandiva raised high in his left hand against a blinding warm-white/saffron divine light; burnt-orange rims
along shoulders, hair and bowstring, rust-umber ground, drifting embers and dust at the base. No text."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kneeling Archer before the Divine Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Kneeling archer seen from behind, full body", src="start_beats / shot_scale", tags=["arjuna"], min=0.05),
    dict(item="Tall curved bow held aloft", src="start_beats", tags=["bow"], min=0.006, where="upper_half"),
    dict(item="Blown-out warm white / saffron divine backlight", src="lighting / atmosphere", tags=["divine_light"], min=0.3),
    dict(item="Drifting embers and dust wisps at the base", src="vfx_elements / end_beats", tags=["embers"], min=0.004),
    dict(item="Low three-quarter back angle looking slightly up", src="camera_angle", cam=dict(z_max=1.2, pitch_min=5)),
    dict(item="Stark warm white, burnt saffron-orange rim, rust-brown and umber shadows", src="palette / lighting", visual=True),
    dict(item="High-contrast painterly silhouette key art", src="art_style", visual=True),
]
VISUAL = {5: "pass: blown-out warm white over saffron, rust-brown ground, umber back of the kneeling figure with orange rims", 6: "partial: reads as a painterly backlit title card from a low three-quarter back angle, but the figure is not a hard silhouette (fill still shows his costume), Gandiva sits diagonal over his shoulder rather than raised vertically aloft, and the backdrop card's lower edge shows as a faint horizon line"}


def build(k):
    import bpy
    from bows import Bow
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.9, 0.55, 0.25), horizon=(1.0, 0.85, 0.6), ground=(0.15, 0.06, 0.02), strength=0.35)
    k.ground(size=200, c1=(0.08, 0.03, 0.012), c2=(0.18, 0.07, 0.025), scale=0.8, bump=0.5)
    # the divine light: a blown-out warm-white glow filling the frame behind him, saffron toward the edges
    k.tag(k.plane("divine_back", 60, 60, (0, 18, 10), k.emission("divine_m", (1.0, 0.9, 0.75), 8.0), rot=(90, 0, 0)), "divine_light")
    k.tag(k.disc("saffron", 30, (0, 17, 3), k.glow_falloff("saffron_m", (1.0, 0.45, 0.1), 3.0, 0.8), rot=(90, 0, 0)), "divine_light")
    # Arjuna kneeling, facing away (+Y) toward the light, bow raised in his left hand
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=180, pose_name="kneel_bow_aloft", scale=1.0)
    bow = Bow.gandiva(); bow.attach(h, "L"); bow.rest(f)
    bow.obj.scale = tuple(v * 1.3 for v in bow.obj.scale)   # a tall bow, as the text asks
    k.tag(bow.obj, "bow")
    # burnt-orange rims from the light side, umber fill from the camera side
    k.light("AREA", (1.5, 3.0, 2.2), color=(1.0, 0.5, 0.15), energy=1500, size=1.0, target=(0, 0, 1.2))
    k.light("AREA", (-1.6, 2.6, 2.6), color=(1.0, 0.55, 0.2), energy=1500, size=1.0, target=(0, 0, 1.4))
    k.light("AREA", (0.5, -4, 1.5), color=(0.5, 0.3, 0.2), energy=15, size=3, target=(0, 0, 1.0))
    # drifting embers and low dust wisps at the base
    k.tag(A.embers((0, 0.5, 0.5), (1.6, 1.2, 0.5), n=120, color=(1.0, 0.5, 0.15), strength=20, seed=2), "embers")
    dm = k.mat_noise("dust_m", (0.55, 0.32, 0.18), (0.8, 0.55, 0.35), scale=1.0, rough=1.0)
    k.tag(A.speed_lines((0, 1.0, 0.25), n=30, spread=(1.8, 0.8), length=(0.6, 1.6), dirn=(1, 0.2, 0.05), color=(1.0, 0.6, 0.3), strength=2, seed=3, name="wisps"), "embers")
    k.camera((1.3, -3.4, 0.55), (0.0, 0.5, 1.0), lens=36)
    k.post(bloom=0.5, kuwahara=5, contrast=14, saturation=1.15, vignette=0.25)
