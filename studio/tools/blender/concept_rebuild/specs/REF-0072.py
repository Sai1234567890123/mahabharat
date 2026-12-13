"""REF-0072 Aerial astra exchange (reel 9:16, 2D cel comic): low angle up into a hazy storm sky where Arjuna hovers,
caped, firing an astra; a looming giant armoured rakshasa (Ghatotkacha-scale proxy silhouette, glowing green eye) fills
one side; orange fireballs erupt between them and cyan lightning forks across. Original Mahabharata staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Astra Exchange Before a Looming Giant"
CHECKLIST = [
    dict(item="Caped hero hovering in the hazy sky", src="start beats / shot_scale", tags=["hero"], min=0.02),
    dict(item="Looming giant armoured figure with glowing green eye", src="middle/end beats", tags=["giant"], min=0.15),
    dict(item="Massive orange fireball plumes", src="middle beats / vfx", tags=["fire"], min=0.05),
    dict(item="Jagged cyan lightning bolts", src="middle beats / vfx", tags=["lightning"], min=0.008),
    dict(item="Smoky battle-haze clouds", src="atmosphere", tags=["smoke"], min=0.1),
    dict(item="Low angle looking up at the flyer and giant", src="camera_angle", cam=dict(pitch_min=10)),
    dict(item="Flat cel shadows backlit by fireball orange, cyan flashes, toxic green glow", src="lighting", visual=True),
    dict(item="Palette mustard, slate blue, forest green, crimson cape, cyan, orange", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: flat cel shading with ink, orange fireball blobs, cyan lightning and the toxic green eye glow read; the sky is flat grey (no strong orange backlight) and the hero is still mostly a dark silhouette", 7: "partial: crimson cape, cyan, orange and forest green show; mustard yellow and slate blue are mostly missing (grey sky instead)"}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.3, 0.32), horizon=(0.6, 0.55, 0.48), ground=(0.2, 0.18, 0.16), strength=1.0)
    k.sun(azimuth=200, elevation=25, color=(1.0, 0.85, 0.65), strength=3.0)
    cam = Vector((0, -10, 0.5))
    h = k.hero("arjuna", (0.9, -6.2, 2.9), face=200, pose_name="levitate", tag_name="hero")
    cape = k.mat("cape_m", (0.55, 0.04, 0.04), 0.7)
    cp = k.ribbon("cape", [(0.9, -5.9, 4.3), (1.4, -5.3, 3.5), (2.1, -4.8, 2.5)], [0.6, 0.9, 1.1], cape, up=(1, 0, 0))
    k.tag(cp, "hero")
    dark = k.mat("giant_m", (0.05, 0.035, 0.05), 0.6)
    g = _s2.figure(k, (-6, 10, -4), dark, face=150, h=24, pose="arm_fwd", name="giant", crown=True)
    eye = k.sphere("giant_eye", 0.55, (-5.3, 7.0, 16.0), k.emission("eye_m", (0.3, 1.0, 0.35), 25.0))
    k.tag(g, "giant"); k.tag(eye, "giant")
    k.light("POINT", (-5.3, 6.5, 16.0), color=(0.3, 1.0, 0.35), energy=3000, size=0.5)
    # fireball plumes (toon blobs, self-lit orange / yellow)
    f1 = k.emission("fire_a", (1.0, 0.4, 0.05), 1.2)
    f2 = k.emission("fire_b", (1.0, 0.75, 0.15), 1.8)
    F = [_s2.blobs(k, "fireball_a", (-1.0, 6, 8.5), (2.2, 1.0, 1.6), 18, (0.6, 1.4), f1, seed=1),
         _s2.blobs(k, "fireball_b", (-0.8, 5.6, 8.6), (1.4, 0.6, 1.0), 10, (0.4, 0.9), f2, seed=2),
         _s2.blobs(k, "fireball_c", (3.5, 9, 3.0), (2.5, 1.0, 1.2), 14, (0.6, 1.2), f1, seed=3)]
    _s2.tag_all(k, F, "fire")
    k.light("POINT", (-1, 5, 8.5), color=(1.0, 0.55, 0.15), energy=2500, size=2)
    cy = k.emission("cyan_m", (0.3, 0.9, 1.0), 20.0)
    hp = _s2.hand(h, "R")
    L = _s2.bolt(k, hp, (-1.0, 6, 8.5), 10, 0.5, cy, 1, "bolt_a", w=0.2, branches=3)
    L += _s2.bolt(k, (5, 12, 16), (2.5, 8, 2), 12, 0.8, cy, 2, "bolt_b", w=0.3, branches=3)
    _s2.tag_all(k, L, "lightning")
    sm = _s2.solid_clouds(k, (0, 30, 14), (25, 6, 10), n=30, r=(4, 8), c1=(0.28, 0.27, 0.3), c2=(0.6, 0.55, 0.5), seed=2,
                          name="smoke", emit=0.5)
    k.tag(sm, "smoke")
    k.motes((0, 6, 6), (6, 3, 5), n=60, r=(0.05, 0.12), color=(1.0, 0.7, 0.2), strength=8, seed=3, name="sparks")
    fill = k.light("POINT", (0.4, -8.4, 2.2), color=(1.0, 0.85, 0.7), energy=250, size=0.5)
    fill.visible_camera = False
    fill.visible_glossy = False
    k.camera(tuple(cam), (0, 6, 8.5), lens=24)
    k.post(bloom=0.5, bloom_threshold=1.0, posterize=8, ink=0.9, vignette=0.2, contrast=6)
