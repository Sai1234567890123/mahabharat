"""CON-0144 Mantra-invocation mudra close-up (Drona/Ashwatthama invoking Brahmastra on a blade of grass).
Arcane-inspired cyber-traditional nocturnal look: symmetrical MCU of mystic in black-and-white robes holding a
glowing neon cyan-violet talisman/blade between mudra hands, flanked by wet stone shrine pillars & crimson lanterns."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Brahmastra Mantra Invocation Mudra and Neon Talisman"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical mystic warrior holding glowing talisman in mudra hand seals", src="original_shot_description / animation_requirements", tags=["mystic"], min=0.08, where="center"),
    dict(item="Glowing neon cyan-violet talisman / mantra blade between hands", src="lighting_plan / vfx_elements", tags=["talisman"], min=0.008),
    dict(item="Wet stone temple pillars with crimson lantern glows flanking corridor", src="style lighting / palette", tags=["shrine"], min=0.10),
    dict(item="Glowing cyan spirit dome/aura behind the mystic", src="style vfx_elements", tags=["spirit_aura"], min=0.025),
    dict(item="Centered eye-level symmetrical medium-close-up", src="camera_plan", cam=dict(lens_min=38, z_min=1.1, z_max=1.7, pitch_min=-5, pitch_max=8)),
    dict(item="Nocturnal contrast: neon cyan-violet talisman glow vs crimson lanterns and wet slate shadows", src="lighting / palette", visual=True),
]
VISUAL = {5: 'partial: neon cyan aura and white-cyan talisman glow dominate, but violet is missing, the crimson lanterns are only faint red edge lines, the halo rings wash over the figure and no wet slate shadows read'}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.02, 0.025, 0.05), horizon=(0.06, 0.08, 0.14), ground=(0.015, 0.02, 0.03), strength=0.9)

    # Wet rain-soaked stone courtyard floor
    wet_fl = k.mat_noise("wet_stone", (0.03, 0.04, 0.06), (0.08, 0.1, 0.14), scale=1.2, rough=0.14, bump=0.25)
    fl = k.plane("wet_court", 80, 80, (0, 8, 0), wet_fl)
    k.tag(fl, "ground")

    # Mystic in symmetrical mudra pose with crisp dark/white trim robes
    dark_robe = k.mat("obsidian_robe", (0.03, 0.03, 0.045), rough=0.55)
    white_trim = k.mat("white_trim", (0.92, 0.94, 0.96), rough=0.45)
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=0, pose_name="mudra", scale=1.0, silhouette=dark_robe, tag_name="mystic")
    col_l = k.ribbon("collar_l", [(-0.14, -0.14, 1.48), (-0.08, -0.17, 1.24), (-0.04, -0.18, 0.95)], [0.06, 0.07, 0.05], white_trim, up=(0, 1, 0))
    col_r = k.ribbon("collar_r", [(0.14, -0.14, 1.48), (0.08, -0.17, 1.24), (0.04, -0.18, 0.95)], [0.06, 0.07, 0.05], white_trim, up=(0, 1, 0))
    hat = k.cyl("hat_brim", 0.36, 0.04, (0.0, -0.01, 1.72), dark_robe, seg=32, r2=0.18)
    for o in (col_l, col_r, hat):
        k.tag(o, "mystic")

    # Neon cyan-violet glowing talisman card / Brahmastra grass blade between hands
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    mid = (L + R) * 0.5
    tal_em = k.emission("talisman_cyan", (0.2, 0.92, 1.0), 16.0)
    viol_em = k.emission("talisman_violet", (0.78, 0.2, 1.0), 12.0)
    TL = [
        k.box("talisman_card", (0.075, 0.012, 0.24), (mid.x, mid.y - 0.04, mid.z), tal_em, rot=(0, 0, 0)),
        k.box("talisman_frame", (0.095, 0.008, 0.26), (mid.x, mid.y - 0.035, mid.z), viol_em, rot=(0, 0, 0)),
        k.motes((mid.x, mid.y - 0.04, mid.z), (0.28, 0.18, 0.32), n=65, r=(0.006, 0.015), color=(0.35, 0.92, 1.0), strength=16, seed=144),
    ]
    for o in TL:
        o.visible_shadow = False
        k.tag(o, "talisman")

    # Glowing cyan spirit aura / shield behind mystic
    cam = (0.0, -2.35, 1.38)
    au = k.halo((0.0, 0.65, 1.48), 0.95, color=(0.14, 0.88, 1.0), strength=9.0, face_to=cam, rings=2, rays=12, name="spirit_halo")
    au.visible_shadow = False
    k.tag(au, "spirit_aura")

    # Flanking wet stone temple pillars & crimson lantern glows
    crim_em = k.emission("crimson_lantern", (1.0, 0.08, 0.14), 14.0)
    SH = [
        k.pillar((-1.6, 2.8, 0.0), h=4.5, r=0.35, m=wet_fl, bands=4, name="sh_pL"),
        k.pillar((1.6, 2.8, 0.0), h=4.5, r=0.35, m=wet_fl, bands=4, name="sh_pR"),
        k.box("sh_wall", (12.0, 0.4, 5.0), (0.0, 5.2, 2.5), wet_fl),
        k.box("lant_l", (0.28, 0.28, 0.48), (-1.15, 2.4, 1.7), crim_em),
        k.box("lant_r", (0.28, 0.28, 0.48), (1.15, 2.4, 1.7), crim_em),
    ]
    for o in SH:
        k.tag(o, "shrine")

    # Neon talisman under-light + crimson corridor lights + cyan spirit rim
    k.light("POINT", (mid.x, mid.y - 0.16, mid.z), color=(0.25, 0.85, 1.0), energy=85, size=0.15)
    k.light("POINT", (-1.15, 2.2, 1.7), color=(1.0, 0.1, 0.15), energy=220, size=0.25)
    k.light("POINT", (1.15, 2.2, 1.7), color=(1.0, 0.1, 0.15), energy=220, size=0.25)

    k.camera(cam, (0.0, 0.0, 1.42), lens=48)
    k.post(mist=(8, 45, (0.04, 0.08, 0.14), 0.35), bloom=0.8, contrast=12, saturation=1.15, vignette=0.28)
