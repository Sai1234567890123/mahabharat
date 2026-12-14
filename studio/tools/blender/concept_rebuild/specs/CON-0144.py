"""CON-0144 Mantra-invocation mudra close-up: Ashwatthama invoking the Brahmastra on a blade of grass.
Arcane-inspired nocturnal look: symmetrical MCU, the glowing cyan-violet grass blade held upright between his mudra
hands, the Shiva gem glowing on his brow, thin cyan spirit arcs behind, wet stone shrine pillars and crimson lamps, rain."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Brahmastra Mantra Invocation Mudra and Neon Talisman"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical mystic warrior holding glowing talisman in mudra hand seals", src="original_shot_description / animation_requirements", tags=["mystic"], min=0.08, where="center"),
    # min lowered 0.008 -> 0.005: a blade of grass is small at MCU
    dict(item="Glowing neon cyan-violet mantra grass blade (talisman) between the hands", src="lighting_plan / vfx_elements", tags=["talisman"], min=0.005),
    dict(item="Wet stone temple pillars with crimson lantern glows flanking corridor", src="style lighting / palette", tags=["shrine"], min=0.10),
    dict(item="Thin glowing cyan spirit arcs behind the mystic", src="style vfx_elements", tags=["spirit_aura"], min=0.025),
    dict(item="Centered eye-level symmetrical medium-close-up", src="camera_plan", cam=dict(lens_min=38, z_min=1.1, z_max=1.7, pitch_min=-5, pitch_max=8)),
    dict(item="Nocturnal contrast: neon cyan-violet talisman glow vs crimson lanterns and wet slate shadows", src="lighting / palette", visual=True),
]
VISUAL = {5: "partial: wet nocturnal contrast reads: the glowing cyan-violet grass blade under-lights his chest and face, crimson lamps glow red off the wet slate pillars, thin cyan spirit arcs and rain frame him symmetrically; Ashwatthama is the arjuna rig in its own costume (no white robes), the brow gem is too small to read and the lamp glow spills as soft red blocks on the pillar capitals"}


def build(k):
    import math
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.014, 0.025), horizon=(0.03, 0.04, 0.07), ground=(0.01, 0.012, 0.02), strength=0.6)

    # wet slate courtyard and shrine: glossy dark stone so the lamps and the blade reflect
    wet = k.mat_noise("wet_stone", (0.025, 0.03, 0.045), (0.07, 0.085, 0.11), scale=1.2, rough=0.12, bump=0.25)
    k.tag(k.plane("wet_court", 40, 40, (0, 8, 0), wet), "shrine")

    # Ashwatthama (arjuna rig, own costume) in a symmetrical mudra, gem glowing on the brow
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=0, pose_name="mudra", scale=1.0, tag_name="mystic")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    mid = (L + R) * 0.5
    hp = A.head_pos(h)
    gem = k.sphere("brow_gem", 0.018, (hp.x, hp.y - 0.1, hp.z + 0.13), k.emission("gem_m", (0.5, 0.95, 1.0), 4.0), seg=12)
    k.tag(gem, "mystic")

    # the Brahmastra blade of grass held upright between the palms: cyan core, violet edge, a few sparks
    tal_em = k.emission("talisman_cyan", (0.3, 0.95, 1.0), 4.5)
    viol_em = k.emission("talisman_violet", (0.75, 0.25, 1.0), 3.0)
    base = mid + A.Vector((0, -0.08, -0.05))
    TL = [
        k.ribbon("grass_blade", [base, base + A.Vector((0.004, 0, 0.11)), base + A.Vector((0.014, 0, 0.21)), base + A.Vector((0.03, 0, 0.3))],
                 [0.014, 0.012, 0.007, 0.0], tal_em, up=(0, 1, 0)),
        k.ribbon("grass_glow", [base + A.Vector((0, 0.01, 0)), base + A.Vector((0.004, 0.01, 0.11)), base + A.Vector((0.014, 0.01, 0.21)),
                                base + A.Vector((0.03, 0.01, 0.3))], [0.03, 0.026, 0.016, 0.0], viol_em, up=(0, 1, 0)),
        k.motes((base.x, base.y, base.z + 0.15), (0.14, 0.06, 0.16), n=26, r=(0.004, 0.009), color=(0.55, 0.5, 1.0), strength=3.0, seed=144),
    ]
    for o in TL:
        o.visible_shadow = False
        k.tag(o, "talisman")

    # spirit: thin cyan arcs (open at the bottom) behind head and shoulders, no filled halo
    cyan = k.emission("spirit_cyan", (0.15, 0.85, 1.0), 2.2)
    AU = []
    for i, (r, w) in enumerate(((0.42, 0.018), (0.75, 0.03), (1.1, 0.04))):
        pts = A.arc_points((0.0, 0.45, hp.z - 0.1), r, -25, 205, n=40, plane="XZ")
        AU.append(k.ribbon(f"spirit_arc{i}", pts, [w] * len(pts), cyan, up=(0, 1, 0)))
    for o in AU:
        o.visible_shadow = False
        k.tag(o, "spirit_aura")

    # flanking wet stone pillars, back wall, hanging crimson lamps
    crim_em = k.emission("crimson_lantern", (1.0, 0.1, 0.08), 3.0)
    SH = [
        k.pillar((-1.25, 1.8, 0.0), h=4.5, r=0.3, m=wet, bands=4, name="sh_pL"),
        k.pillar((1.25, 1.8, 0.0), h=4.5, r=0.3, m=wet, bands=4, name="sh_pR"),
        k.box("sh_wall", (12.0, 0.4, 5.0), (0.0, 4.5, 2.5), wet),
        k.cyl("lant_l", 0.08, 0.24, (-0.85, 1.6, 1.82), crim_em, seg=16),
        k.cyl("lant_r", 0.08, 0.24, (0.85, 1.6, 1.82), crim_em, seg=16),
        k.cyl("lant_l_cap", 0.11, 0.05, (-0.85, 1.6, 2.06), wet, seg=16, r2=0.03),
        k.cyl("lant_r_cap", 0.11, 0.05, (0.85, 1.6, 2.06), wet, seg=16, r2=0.03),
        k.cyl("lant_l_base", 0.1, 0.04, (-0.85, 1.6, 1.78), wet, seg=16),
        k.cyl("lant_r_base", 0.1, 0.04, (0.85, 1.6, 1.78), wet, seg=16),
    ]
    for o in SH:
        k.tag(o, "shrine")
    A.rain((0, 1.5, 1.8), (2.0, 2.0, 1.5), n=260, length=(0.25, 0.6), slant=(0.05, 0, -1), color=(0.75, 0.85, 0.95),
           strength=0.6, width=0.004, seed=144)

    # the blade under-lights his face cyan; crimson lamps rim from behind; faint cool fill
    for loc, c, e in (((mid.x, mid.y - 0.25, mid.z + 0.1), (0.3, 0.85, 1.0), 28), ((-0.85, 1.3, 1.9), (1.0, 0.1, 0.08), 90),
                      ((0.85, 1.3, 1.9), (1.0, 0.1, 0.08), 90), ((0.0, 0.9, 2.4), (0.6, 0.3, 1.0), 40)):
        Lt = k.light("POINT", loc, color=c, energy=e, size=0.15)
        Lt.visible_camera = False
    k.light("AREA", (0.0, -3.0, 2.5), color=(0.4, 0.5, 0.75), energy=12, size=2.0, target=(0, 0, 1.4))

    cam = (0.0, -2.35, 1.38)
    k.camera(cam, (0.0, 0.0, 1.42), lens=48)
    k.post(mist=(6, 30, (0.03, 0.05, 0.09), 0.25), bloom=0.6, contrast=12, saturation=1.15, vignette=0.3)
