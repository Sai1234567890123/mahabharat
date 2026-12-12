"""CON-0199 High-key heroic 3/4 low-angle silhouette: lone archer with tall vertical bow against white-out solar sky."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "High-Key Heroic Archer & Tall Vertical Bow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone archer standing boldly in 3/4 back view silhouette", src="description / style", tags=["archer"], min=0.05, where="center"),
    dict(item="Tall recurve bow planted vertically in extended right hand", src="description / assets", tags=["bow"], min=0.008),
    dict(item="Drifting ash/ember sparks and dust around lower legs", src="description / style", tags=["embers"], min=0.001),
    dict(item="Burnt-rust sandstone ground grounding the lower third", src="style (palette)", tags=["ground"], min=0.15),
    dict(item="Low-angle 3/4 heroic poster framing", src="camera", cam=dict(lens_max=42, z_max=1.0, pitch_min=5)),
    dict(item="Blinding high-key white solar backlight carving scorching saffron-orange rim highlights", src="lighting", visual=True),
    dict(item="Minimalist high-key poster illustration with burnt-sienna shadows and saffron radiance", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.94, 0.91, 0.84), horizon=(0.98, 0.86, 0.68), ground=(0.24, 0.12, 0.06),
                strength=1.4, sun_dir=(0.0, 1.0, 0.18), sun_color=(1.0, 0.72, 0.25), sun_glow=2.2, glow_size=0.3)

    # Rich burnt-rust/saffron ground so lower third holds strong warm color (avoids white-void-floor)
    k.ground(size=240, c1=(0.18, 0.08, 0.04), c2=(0.34, 0.16, 0.07), scale=1.5, rough=0.88, bump=0.3)

    # Lone archer standing boldly in 3/4 back view, right arm extended to hold vertical bow
    dark_rust = k.mat("archer_rust", (0.045, 0.02, 0.015), rough=0.35, metal=0.45, spec=0.8)
    arj = k.hero("arjuna", (-0.1, 0.2, 0.0), face=-145, pose_name="stand", tag_name="archer", silhouette=dark_rust)
    moves.arm(arj, "R", (0.25, -0.25, -0.35), (0.42, -0.32, -0.15), (0.56, -0.32, -0.05))
    moves.arm(arj, "L", (-0.25, 0.05, -0.5), (-0.32, 0.08, -0.7), (-0.35, 0.1, -0.85))
    arj.turn("head", "Z", -18)
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Tall recurve bow planted vertically in extended right hand
    hand_r = arj.rig.matrix_world @ arj.pb["DEF-hand.R"].tail
    bow_m = k.mat("bow_saffron_rim", (0.04, 0.018, 0.01), rough=0.2, metal=0.9, spec=0.95)
    str_m = k.emission("bow_string_rim", (1.0, 0.55, 0.12), 4.0)
    tall_bow = k.bow((hand_r.x + 0.04, hand_r.y, 0.98), h=1.96, m=bow_m, rot=(0, 0, -45), string_m=str_m, name="gandiva_tall")
    k.tag(tall_bow, "bow")

    # Flowing saffron-rimmed dhoti/scarf tail
    scarf = k.ribbon("scarf", [(hand_r.x - 0.55, 0.22, 1.32), (hand_r.x - 0.95, 0.35, 1.18), (hand_r.x - 1.35, 0.45, 0.95)],
                     [0.14, 0.20, 0.06], dark_rust, up=(0, -1, 0))
    k.tag(scarf, "archer")

    # Drifting ash/ember sparks & saffron dust around lower legs
    em = k.motes((0.0, 0.2, 0.55), (1.4, 0.8, 0.55), n=120, r=(0.006, 0.018), color=(1.0, 0.48, 0.08), strength=14.0, seed=19, name="saffron_embers")
    k.tag(em, "embers")

    # Scorching saffron-amber backlight carving intense rim light
    k.sun(azimuth=175, elevation=12, color=(1.0, 0.52, 0.12), strength=6.8, angle=3.0)
    k.light("SPOT", (-0.5, 4.5, 2.2), color=(1.0, 0.48, 0.10), energy=3200, size=0.8, target=(0.0, 0.2, 1.2), spot=48)
    k.light("SPOT", (1.8, 3.8, 2.0), color=(1.0, 0.58, 0.18), energy=2200, size=0.8, target=(0.3, 0.2, 1.1), spot=45)

    k.camera((0.85, -3.4, 0.65), (0.0, 0.2, 1.35), lens=35)
    k.post(mist=(18, 90, (0.98, 0.88, 0.72), 0.55), bloom=0.85, bloom_threshold=0.82, posterize=14, ink=0.6,
           ink_color=(0.12, 0.04, 0.02), contrast=10, vignette=0.18)
