"""CON-0143 Aerial shockwave & lightning-trail FX for Indrastra / Vajra / Karna's Shakti Astra dive. Stylized donghua
look: Dutch-tilted high-angle shot down onto a cracked circular stone duel platform ringed by broken pillars, molten
fissures radiating from a charred impact crater, while a cyan-armoured warrior streaks away on a plasma trail."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Bird's-Eye Cracked Arena and Lightning Warrior Dive"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cracked stone arena platform with glowing molten magma floor fissures", src="original_shot_description / lighting_plan", tags=["arena"], min=0.22),
    dict(item="Electric-blue lightning warrior streaking across the crater", src="original_shot_description / style", tags=["warrior"], min=0.015),
    dict(item="Supersonic shockwave rings, vertical lightning pillars, and cyan/violet energy trails", src="lighting_plan / vfx_elements", tags=["lightning_fx"], min=0.04),
    dict(item="Flung stone debris chunks around the impact point", src="atmosphere / vfx_elements", tags=["debris"], min=0.004),
    dict(item="Dutch-tilted extreme high-angle bird's-eye tracking framing", src="camera_plan / original_shot_description", cam=dict(lens_max=34, z_min=8.0, pitch_max=-35.0)),
    dict(item="Moody charcoal stone overpowered by neon cyan/violet plasma and molten orange fissures", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: "partial: reads as a top-down Dutch-tilted shot of a cracked circular stone duel platform ringed by broken pillars, molten-orange fissures from a charred crater, flung slabs and a cyan-violet plasma streak to the warrior leaping away; the slate is lit too pale (twilight grey, not charcoal), posterize mottles it, and the warrior sits at the top-right edge",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.05), horizon=(0.1, 0.1, 0.13), ground=(0.03, 0.03, 0.035), strength=0.7)
    k.sun(azimuth=30, elevation=58, color=(0.75, 0.78, 0.9), strength=5.0, angle=8.0)   # dull overcast twilight

    k.ground(size=200, c1=(0.04, 0.04, 0.045), c2=(0.09, 0.085, 0.085), scale=0.5, rough=0.9, bump=0.5)

    # cracked circular stone duel platform, broken ring of pillars, molten fissures from the impact point
    stone = k.mat_noise("arena_slate", (0.26, 0.255, 0.25), (0.45, 0.43, 0.4), scale=0.9, rough=0.85, bump=0.6)
    magma = k.emission("magma_fissure", (1.0, 0.38, 0.05), 2.4)
    imp = (-2.5, -0.5)
    AR = [
        k.cyl("arena_plat", 9.0, 0.6, (0.0, 0.0, 0.0), stone, seg=48),
        k.torus("arena_rim", 9.1, 0.3, (0.0, 0.0, 0.5), stone, seg=48, minor=8),
        A.slabs((imp[0], imp[1], 0.6), n=16, r=(0.8, 3.5), size=(0.5, 1.3), m=stone, seed=143),
        A.radial_lines((imp[0], imp[1], 0.63), n=14, r0=0.6, r1=7.5, width=0.07, m=magma, z=0.0, seed=143, name="fissures"),
        k.cyl("crater", 1.0, 0.04, (imp[0], imp[1], 0.6), k.mat("crater_char", (0.03, 0.025, 0.02), rough=0.9), seg=24),
    ]
    rnd = random.Random(143)
    import math
    for i in range(12):
        a = 2 * math.pi * i / 12
        hgt = rnd.choice((4.5, 3.0, 1.6, 4.5, 2.2))
        AR.append(k.pillar((10.6 * math.cos(a), 10.6 * math.sin(a), 0), hgt, 0.4, stone, name=f"ring_pillar{i}"))
    for o in AR:
        k.tag(o, "arena")

    # lightning warrior: obsidian armour with cyan plasma rim, sprinting off the impact up and away to screen right
    w_m = k.mat("cyan_armor", (0.03, 0.04, 0.06), rough=0.25, metal=0.85, emit=(0.15, 0.85, 1.0), emit_strength=0.7)
    wloc = (1.4, 0.6, 4.0)
    h = k.hero("arjuna", wloc, face=70, pose_name="dash", scale=1.1, silhouette=w_m, tag_name="warrior")
    sw, _, _ = A.hold_sword(h, "R", length=1.3, m=k.emission("ice_blade", (0.55, 0.98, 1.0), 2.6), name="plasma_blade")
    k.tag(sw, "warrior")

    # streak trail from the crater to his back, lightning crawling along it, thin shock rings at the impact
    cyan_em = k.emission("plasma_cyan", (0.14, 0.88, 1.0), 2.4)
    violet_em = k.emission("plasma_violet", (0.72, 0.22, 1.0), 2.2)
    P = [(imp[0], imp[1], 0.8), (-0.8, 0.0, 1.5), (0.4, 0.3, 2.9), (1.0, 0.4, 4.0)]
    FX = [
        k.ribbon("streak_trail", P, [0.05, 0.45, 0.55, 0.2], cyan_em, up=(0, 0, 1)),
        k.ribbon("streak_v", [(x, y + 0.25, z + 0.02) for x, y, z in P], [0.02, 0.18, 0.22, 0.05], violet_em, up=(0, 0, 1)),
        A.bolt((imp[0], imp[1], 0.9), (1.0, 0.4, 4.0), n=16, amp=0.5, width=0.07, color=(0.75, 0.4, 1.0), strength=2.4, seed=143,
               name="trail_bolt", branches=4, up=(0, 0, 1)),
        A.bolt((imp[0], imp[1], 0.7), (imp[0] - 3.0, imp[1] + 3.5, 0.7), n=12, amp=0.4, width=0.06, color=(0.3, 0.9, 1.0),
               strength=2.4, seed=144, name="floor_bolt", branches=3, up=(0, 0, 1)),
    ]
    FX += [k.torus(f"dive_shock{i}", r, 0.025, (imp[0], imp[1], 0.75 + 0.2 * i), cyan_em, seg=64, minor=6)
           for i, r in enumerate((1.5, 2.8))]
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "lightning_fx")

    DB = []
    for i in range(16):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(1.0, 4.0)
        DB.append(k.box(f"debris{i}", (rnd.uniform(0.18, 0.4),) * 3, (imp[0] + rr * math.cos(a), imp[1] + rr * math.sin(a),
                        rnd.uniform(0.9, 2.4)), stone, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
    for o in DB:
        k.tag(o, "debris")

    for loc, c, e in (((1.2, 0.2, 4.8), (0.2, 0.88, 1.0), 110), ((imp[0], imp[1], 1.4), (1.0, 0.42, 0.08), 300)):
        L = k.light("POINT", loc, color=c, energy=e, size=0.5)
        L.visible_camera = False

    k.camera((-1.2, -5.0, 9.5), (0.5, 0.5, 2.3), lens=30, roll=16)
    k.post(mist=(20, 80, (0.1, 0.1, 0.13), 0.25), bloom=0.45, posterize=10, ink=0.8, contrast=6, saturation=1.1, vignette=0.25)
