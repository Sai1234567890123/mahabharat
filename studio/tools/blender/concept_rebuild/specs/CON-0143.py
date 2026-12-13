"""CON-0143 Aerial shockwave & lightning-trail FX for Indrastra / Vajra / Karna's Shakti Astra dive. High-gloss
stylized 3D donghua / anime realism: Dutch-tilted extreme high-angle bird's-eye looking down at a cracked circular
stone arena platform glowing with molten magma fissures while an electric-cyan lightning warrior streaks across."""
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
    5: "partial: neon cyan rings, violet streak and molten-orange fissures dominate as asked; the stone reads teal-blue under posterize rather than charcoal, and the arena is more a glowing disc than a cracked ruin",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.05, 0.09), horizon=(0.14, 0.16, 0.24), ground=(0.03, 0.03, 0.04), strength=0.9)
    k.sun(azimuth=45, elevation=50, color=(0.75, 0.85, 1.0), strength=2.6, angle=5.0)

    k.ground(size=250, c1=(0.05, 0.055, 0.07), c2=(0.12, 0.12, 0.14), scale=0.4, rough=0.88, bump=0.45)

    # Cracked circular stone arena platform with glowing magma fissures & displaced slabs
    stone = k.mat_noise("arena_slate", (0.1, 0.11, 0.14), (0.2, 0.21, 0.24), scale=0.6, rough=0.82, bump=0.6)
    magma = k.emission("magma_fissure", (1.0, 0.42, 0.06), 2.6)
    AR = [
        k.cyl("arena_plat", 9.5, 0.6, (0.0, 0.0, 0.0), stone, seg=48),
        k.torus("arena_rim", 9.6, 0.35, (0.0, 0.0, 0.45), stone, seg=48, minor=8),
        A.slabs((0.5, 0.5, 0.6), n=18, r=(1.2, 6.5), size=(0.6, 1.6), m=stone, seed=143),
        A.radial_lines((0.5, 0.5, 0.63), n=18, r0=0.5, r1=8.5, width=0.16, m=magma, z=0.0, seed=143, name="fissures"),
    ]
    for o in AR:
        k.tag(o, "arena")

    # Electric-blue lightning warrior streaking diagonally across the crater
    w_m = k.mat("cyan_armor", (0.06, 0.12, 0.24), rough=0.25, metal=0.85, emit=(0.15, 0.85, 1.0), emit_strength=0.9)
    h = k.hero("arjuna", (1.8, 1.4, 1.8), face=-125, pose_name="slash_up", scale=1.1, silhouette=w_m, tag_name="warrior")
    sw, _, _ = A.hold_sword(h, "R", length=1.3, m=k.emission("ice_blade", (0.55, 0.98, 1.0), 2.8), name="plasma_blade")
    k.tag(sw, "warrior")

    # Supersonic shockwave rings, lightning pillars & streak trails
    cyan_em = k.emission("plasma_cyan", (0.14, 0.88, 1.0), 2.6)
    violet_em = k.emission("plasma_violet", (0.72, 0.22, 1.0), 2.4)
    FX = [
        k.ribbon("streak_trail", [(-4.5, -2.5, 0.9), (-1.2, -0.4, 1.4), (1.8, 1.4, 1.9)], [0.05, 0.35, 0.12], cyan_em, up=(0, 0, 1)),
        k.ribbon("streak_v", [(-4.2, -2.2, 0.95), (-1.0, -0.2, 1.45), (1.7, 1.3, 1.95)], [0.03, 0.2, 0.06], violet_em, up=(0, 0, 1)),
        k.smear((1.8, 1.4, 1.8), 2.3, 20, 210, width=0.35, color=(0.35, 0.95, 1.0), strength=2.6, plane_rot=(20, 10, 0), name="dive_arc"),
        # pillars stand off to the sides so they never cross between camera and warrior
        k.cyl("bolt_pillar", 0.16, 9.0, (-5.5, 4.0, 0.6), violet_em, seg=12, r2=0.04),
        k.cyl("bolt_pillar2", 0.12, 8.0, (5.5, -1.5, 0.6), cyan_em, seg=12, r2=0.03),
    ]
    # thin emissive rings instead of k.shock_rings (its soft under-torus reads as a milky band, wave 10 trap)
    FX += [k.torus(f"dive_shock{i}", r, 0.07, (0.5, 0.5, 0.72), cyan_em, seg=64, minor=6) for i, r in enumerate((2.2, 4.2, 6.5))]
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "lightning_fx")

    import random
    rnd = random.Random(1430)
    DB = []
    for i in range(10):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(1.0, 3.8)
        DB.append(k.box(f"debris{i}", (rnd.uniform(0.15, 0.35),) * 3, (0.5 + rr * math.cos(a), 0.5 + rr * math.sin(a), rnd.uniform(1.0, 3.0)),
                        stone, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
    for o in DB:
        k.tag(o, "debris")

    k.light("POINT", (1.6, 1.2, 2.2), color=(0.2, 0.88, 1.0), energy=650, size=0.5)
    k.light("POINT", (0.5, 0.5, 1.2), color=(1.0, 0.45, 0.08), energy=350, size=0.6)

    k.camera((-0.6, -2.6, 8.0), (1.4, 1.1, 1.3), lens=32, roll=18)
    k.post(mist=(18, 95, (0.14, 0.16, 0.24), 0.3), bloom=0.4, posterize=9, ink=0.8, contrast=12, saturation=1.15, vignette=0.22)
