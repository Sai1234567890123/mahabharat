"""CON-0113 Astra Release Impact-Frame Flashes: 2D anime sakuga impact breakdown of a warrior extending an
energy-charged arm (Brahmastra / Pashupatastra). Stark black-and-white ink-splatter silhouettes, blinding electric-cyan
starburst explosion at the extended hand, maroon ink splashes, and jagged ground-impact spikes."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra Release Ink-Splash and Cyan Starburst Impact Frame"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior extending energy-charged arm in stark inked silhouette", src="animation_requirements / lighting_plan", tags=["hero"], min=0.03),
    dict(item="Blinding electric-cyan and white starburst astra burst at hand", src="lighting_plan / vfx_elements", tags=["astra_burst"], min=0.04),
    dict(item="Stark black/white and blood-maroon ink-splatter impact flashes", src="style / palette", tags=["ink_splatter"], min=0.015),
    dict(item="Jagged ground-impact spikes around the blast", src="style vfx_elements", tags=["spikes"], min=0.04),
    dict(item="Eye-level dynamic snap-zoom framing", src="camera_plan", cam=dict(lens_min=26, z_min=1.0, z_max=1.8, pitch_min=-6, pitch_max=10)),
    dict(item="Extreme chiaroscuro B/W inversion shattered by electric cyan and yellow-white flashes", src="lighting / palette", visual=True),
    dict(item="Explosive supernatural kinetic shock energy", src="vfx_requirements / atmosphere", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.02, 0.035), horizon=(0.82, 0.92, 0.98), ground=(0.02, 0.02, 0.03), strength=1.2)
    k.sun(azimuth=175, elevation=25, color=(0.85, 0.96, 1.0), strength=4.5, angle=1.5)

    k.ground(size=300, c1=(0.02, 0.022, 0.03), c2=(0.06, 0.07, 0.09), scale=0.4, bump=0.2)

    # Stark dark inked hero extending arm upward-forward
    ink_hero = k.mat("ink_silhouette", (0.018, 0.02, 0.035), rough=0.35, spec=0.7)
    h = k.hero("arjuna", (-0.35, 0.4, 0.0), face=-25, pose_name="arms_raised", scale=1.0, silhouette=ink_hero, tag_name="hero")
    hp, _ = A.hand_pos(h, "R")
    burst_pt = hp + Vector((0.18, -0.22, 0.12))

    # Jagged ground-impact spikes + white shatter cracks
    spike_m = k.mat("spike_ink", (0.015, 0.015, 0.022), rough=0.5)
    sp = A.spikes((0.0, 0.6, 0.0), n=30, r=(1.3, 5.5), length=(1.3, 3.9), thick=(0.14, 0.42), m=spike_m, seed=113,
                  skip=(245, 295), tilt=(25, 62))
    cr = A.radial_lines((0.0, 0.4, 0.02), n=16, r0=0.4, r1=7.5, width=0.22, m=k.emission("cr_w", (1, 1, 1), 8.0), seed=4)
    for o in (sp, cr):
        k.tag(o, "spikes")

    # Spiked white-cyan starburst sphere & radiating energy rays at extended hand
    cam = (0.55, -2.75, 1.38)
    cyan_em = k.emission("astra_cyan", (0.15, 0.94, 1.0), 22.0)
    white_em = k.emission("astra_white", (1.0, 1.0, 0.92), 34.0)
    AB = [
        k.sphere("burst_core", 0.22, tuple(burst_pt), white_em, seg=18),
        k.halo(tuple(burst_pt), 1.15, color=(0.18, 0.92, 1.0), strength=18, face_to=cam, rings=2, rays=16, name="burst_halo"),
    ]
    rnd = random.Random(113)
    for i in range(18):
        a = 2 * math.pi * i / 18 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(0.9, 2.4)
        p1 = burst_pt + Vector((math.cos(a) * L, math.sin(a) * 0.25, math.sin(a) * L))
        AB.append(k.ribbon(f"spike_ray{i}", [burst_pt, (burst_pt + p1) * 0.5, p1],
                           [0.14, 0.08, 0.0], white_em if i % 3 == 0 else cyan_em, up=(0, 1, 0)))
    abj = k.join(AB, "astra_burst")
    abj.visible_shadow = False
    k.tag(abj, "astra_burst")

    # Stark black/white and blood-maroon ink-splatter impact shards
    maroon_m = k.emission("ink_maroon", (0.45, 0.02, 0.05), 3.0)
    black_m = k.emission("ink_black", (0.0, 0.0, 0.0), 0.0)
    yellow_m = k.emission("flash_yellow", (0.95, 1.0, 0.35), 14.0)
    IS = []
    for i in range(36):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(0.6, 2.2)
        p0 = burst_pt + Vector((math.cos(a) * r0, rnd.uniform(-0.4, 0.6), math.sin(a) * r0 * 0.85))
        L = rnd.uniform(0.35, 1.1)
        p1 = p0 + Vector((math.cos(a) * L, 0, math.sin(a) * L))
        mm = (black_m, maroon_m, yellow_m)[i % 3]
        IS.append(k.ribbon(f"splat{i}", [p0, p1], [rnd.uniform(0.06, 0.18), 0.0], mm, up=(0, 1, 0)))
    isj = k.join(IS, "ink_splatter")
    isj.visible_shadow = False
    k.tag(isj, "ink_splatter")

    # Explosive cyan point light + white back rim
    k.light("POINT", tuple(burst_pt + Vector((0, -0.3, 0))), color=(0.2, 0.92, 1.0), energy=650, size=0.25)
    k.light("SPOT", (0.0, 4.0, 2.5), color=(1.0, 1.0, 1.0), energy=3600, size=0.4, target=(-0.2, 0.4, 1.4), spot=50)

    k.camera(cam, (0.0, 0.3, 1.45), lens=32)
    k.post(bloom=0.85, bloom_threshold=0.85, posterize=4, ink=1.0, ink_color=(0, 0, 0), contrast=20, saturation=1.15, vignette=0.2)
