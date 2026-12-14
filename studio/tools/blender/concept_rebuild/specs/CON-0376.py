"""CON-0376 Stark high-contrast 2D cel anime Astra blade clash in pitch-black void: cyan-blade Arjuna and
crimson-blade rival locking weapons in a blazing X-cross clash with radial starburst impact frame, crescent slash
smears, spark showers, and stark white cel-shaded ground dust."""
import math
import random

TITLE = "Pitch-black void Astra duel: cyan vs crimson X-blade clash & starburst"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Steel-blue hero wielding a blazing electric-cyan plasma sword", src="description / palette", tags=["cyan_duelist"], min=0.04, where="left"),
    dict(item="Rival warrior wielding an intense crimson-red plasma sword", src="description / palette", tags=["crimson_duelist"], min=0.04, where="right"),
    dict(item="X-crossed blade lock, radial starburst flash, and crescent slash smears", src="vfx / required_assets", tags=["clash_vfx"], min=0.04, where="center"),
    dict(item="Stark white cel-shaded impact ground dust bursts", src="vfx / palette", tags=["cel_dust"], min=0.04, where="bottom"),
    dict(item="Pitch-black void floor and arena darkness", src="art style / palette", tags=["dark_ground"], min=0.18),
    dict(item="Dutch-tilted dynamic medium-wide duel framing", src="camera", cam=dict(z_min=0.9, z_max=2.0, pitch_min=-5, pitch_max=10)),
    dict(item="Pure self-emissive cyan-blue and crimson-red blade rim lighting carving silhouettes from pitch black", src="lighting", visual=True),
]
VISUAL = {6: "pass: cyan and crimson blades, smears and rim light carve the two duelists out of a pitch-black void under a Dutch tilt; the white sparks read as cubes and the dust as flat white blobs"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.005, 0.008), horizon=(0.01, 0.01, 0.018), ground=(0.004, 0.004, 0.006), strength=0.4)

    # Pitch-black void floor
    void_m = k.mat("pitch_void", (0.01, 0.01, 0.015), rough=0.45, spec=0.4)
    gnd = k.plane("dark_void_floor", 90.0, 90.0, (0.0, 12.0, 0.0), void_m)
    k.tag(gnd, "dark_ground")

    # Cyan-blade duelist (Arjuna) on the left
    steel_blue = k.mat("steel_robes", (0.06, 0.14, 0.28), rough=0.45)
    cyan_blade = k.emission("blade_cyan", (0.20, 0.92, 1.0), 3.0)
    ar = k.hero("arjuna", (-1.15, 2.0, 0.0), -72, "sword_draw", tag_name="cyan_duelist", silhouette=steel_blue)
    A.slim(ar, 1)
    sw1 = k.sword((-0.65, 1.8, 1.25), length=1.65, m=cyan_blade, rot=(-42, 48, -15), name="cyan_saber")
    k.tag(sw1, "cyan_duelist")

    # Crimson-blade duelist on the right
    dark_red = k.mat("crimson_robes", (0.14, 0.03, 0.04), rough=0.45)
    crim_blade = k.emission("blade_crimson", (1.0, 0.12, 0.14), 3.0)
    foe = k.kit("krk_kaurava_soldier_b", (1.15, 2.1, 0.0), 72, scale=1.06, m=dark_red)
    sw2 = k.sword((0.65, 1.8, 1.25), length=1.65, m=crim_blade, rot=(-42, -48, 15), name="crim_saber")
    k.tag(foe, "crimson_duelist")
    k.tag(sw2, "crimson_duelist")

    # X-clash starburst impact flash, crescent slash smears & spark showers at (0.0, 1.65, 1.65)
    cx, cy, cz = 0.0, 1.65, 1.65
    # thin radial impact spikes + one thin ring (a face-on k.halo blew out into a solid disc hiding both fighters)
    import _agent3 as A3
    flash_m = k.emission("x_flash", (1.0, 0.98, 0.92), 2.6)
    star = A3.starburst(k, (cx, cy, cz), 16, r=(0.5, 1.5), w=0.05, m=flash_m, cam=(0.0, -1.4, 1.35), seed=76, name="x_starburst")
    k.tag(k.torus("x_ring", 0.32, 0.02, (cx, cy, cz), flash_m, rot=(80, 0, 0), seg=40, minor=6), "clash_vfx")
    sm1 = k.smear((cx, cy, cz), 1.35, -35, 125, width=0.22, color=(0.25, 0.95, 1.0), strength=2.5, plane_rot=(78, 35, 0), name="sm_cyan")
    sm2 = k.smear((cx, cy, cz), 1.40, 55, 215, width=0.22, color=(1.0, 0.18, 0.18), strength=2.5, plane_rot=(78, -35, 0), name="sm_crim")
    sparks = k.motes((cx, cy, cz), (2.4, 1.2, 1.8), 110, (0.015, 0.045), (1.0, 0.92, 0.72), 3.0, seed=76, name="clash_sparks")
    for o in (star, sm1, sm2, sparks):
        k.tag(o, "clash_vfx")

    # Stark white cel-shaded ground dust bursts around fighters' feet
    cel_w = k.emission("cel_white_dust", (0.95, 0.96, 0.98), 1.6)
    k.tag(A.blobs(k, "dust_l", (-1.6, 2.2, 0.12), (0.8, 0.5, 0.15), 8, (0.14, 0.3), cel_w, seed=1, squash=(1.6, 1.0, 0.5)), "cel_dust")
    k.tag(A.blobs(k, "dust_r", (1.6, 2.2, 0.12), (0.8, 0.5, 0.15), 8, (0.14, 0.3), cel_w, seed=2, squash=(1.6, 1.0, 0.5)), "cel_dust")

    # Self-emissive cyan & crimson blade rim lights
    k.light("POINT", (-0.3, 1.5, 1.7), (0.20, 0.90, 1.0), 900, 0.4)
    k.light("POINT", (0.3, 1.5, 1.7), (1.0, 0.14, 0.16), 900, 0.4)
    k.light("AREA", (0.0, -3.0, 3.0), (0.85, 0.90, 1.0), 220, 3.0, target=(0.0, 2.0, 1.4))

    k.camera((0.0, -1.4, 1.35), (0.0, 2.2, 1.05), lens=30, roll=11)
    k.post(bloom=0.72, bloom_threshold=0.9, posterize=8, ink=0.9, contrast=14, saturation=1.18, vignette=0.25)
