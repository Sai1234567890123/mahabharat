"""CON-0053 90-Degree Citadel Rampart Plunge: vertiginous straight-down aerial dive following a plunging warrior
off a high sandstone fort tower into mist below. Photoreal AI Epic Cinema."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "90° Citadel Rampart Plunge"
CHECKLIST = [
    dict(item="Plunging warrior diving straight down beside the fort wall", src="description / animation", tags=["warrior"], min=0.025, where="center"),
    dict(item="High sandstone citadel fort tower dropping vertically into the abyss", src="description / assets", tags=["tower"], min=0.22),
    dict(item="City rooftops far below veiled in cool valley mist", src="description / set", tags=["city"], min=0.06),
    dict(item="Cool valley mist below the ramparts", src="description / vfx", tags=["mist"], min=0.04),
    dict(item="90-degree downward tracking camera", src="camera", cam=dict(lens_max=28, z_min=20.0, pitch_max=-75)),
    dict(item="Cool overcast diffused daylight with dizzying altitude scale", src="lighting / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: cool diffused daylight over warm sandstone ledges, the warrior seen from above falling past the cornices toward hazy rooftops; the drop reads only ~30 m because the cornices crowd the top of frame, there is no radial blur, and the mist is a soft blue-grey bank rather than a deep valley fog",
}


def plunge_dive(h):
    """High-speed head-first plunge pose falling downward along -Z."""
    import moves
    h.turn("torso", "X", 125)
    h.turn("head", "X", -35)
    moves.arm(h, "L", (0.55, -0.2, -0.7), (0.65, -0.3, -0.6), (0.7, -0.35, -0.55))
    moves.arm(h, "R", (0.55, -0.2, -0.7), (0.65, -0.3, -0.6), (0.7, -0.35, -0.55))
    h.fingers("L", 30); h.fingers("R", 30)


def build(k):
    k.POSES["plunge_dive"] = plunge_dive
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.30, 0.38), horizon=(0.58, 0.64, 0.70), ground=(0.24, 0.28, 0.32), strength=0.95)
    k.sun(azimuth=130, elevation=42, color=(0.86, 0.92, 0.98), strength=2.8, angle=6.0)
    k.ground(c1=(0.18, 0.20, 0.22), c2=(0.26, 0.28, 0.30), scale=0.4)

    # High sandstone citadel fort tower dropping vertically down to the courtyard
    sand = k.mat_noise("citadel_sandstone", (0.4, 0.27, 0.15), (0.6, 0.43, 0.27), scale=2.5, rough=0.84, bump=0.65)
    trim = k.mat_noise("citadel_trim", (0.3, 0.2, 0.12), (0.46, 0.33, 0.21), scale=3.5, rough=0.80, bump=0.55)
    tower_parts = [
        k.box("citadel_wall", (14.0, 8.0, 34.0), (0.0, 6.2, 17.0), sand),
        k.box("citadel_bastion_l", (5.0, 5.0, 35.0), (-5.5, 4.0, 17.5), trim),
        k.box("citadel_bastion_r", (5.0, 5.0, 35.0), (5.5, 4.0, 17.5), trim),
        k.box("parapet_ledge", (15.5, 3.0, 1.2), (0.0, 2.2, 33.4), trim),
    ]
    for z in (8, 16, 24, 31):
        tower_parts.append(k.box(f"cornice_{z}", (15.0, 2.5, 0.7), (0.0, 2.0, z), trim))
    for i in range(-5, 6):
        tower_parts.append(k.box(f"merlon_{i}", (0.75, 0.65, 1.1), (i * 1.3, 1.2, 34.4), trim))
    for o in tower_parts:
        k.tag(o, "tower")

    # Plunging warrior mid-dive beside the sheer rampart wall
    k.hero("arjuna", (0.0, -0.9, 27.2), face=0, pose_name="plunge_dive", tag_name="warrior")

    # City rooftops far below at z=0
    k.tag(k.city_blocks((0, -10), (28, 22), n=120, h=(2.5, 6.5), m=sand, seed=53, avoid=[(0, 6, 9)]), "city")

    # Cool valley mist drifting across the drop
    mist_m = k.glow_falloff("plunge_mist_m", (0.72, 0.78, 0.85), 0.22, 2.2)
    for i, (mx, my, mz, sx) in enumerate(((-6, -7, 5, 10), (7, -8, 7, 9), (0, -12, 2.5, 16))):
        c = k.sphere(f"plunge_mist{i}", 1.0, (mx, my, mz), mist_m, seg=14, scale=(sx, 6.0, 2.5))
        c.visible_shadow = False
        k.tag(c, "mist")

    k.light("AREA", (-4.0, -6.0, 28.0), color=(0.82, 0.88, 0.96), energy=1200, size=6.0, target=(0.0, 0.5, 18.0))
    # Steep ~87 deg straight-down tracking camera
    k.camera((0.15, -1.8, 30.8), (0.0, 0.2, 0.0), lens=22)
    k.post(mist=(14, 48, (0.64, 0.70, 0.78), 0.55), bloom=0.3, vignette=0.35, contrast=10)
