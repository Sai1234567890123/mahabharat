"""CON-0130 300-style graphic-novel chariot duel tableau: a low, symmetrical wide panorama at scorched dusk, a giant
blazing orange sun disc behind a centred warrior at full draw, chariot-and-horse lineups crushed to black silhouette on
either side, flaming arrow smoke trails, dense embers, battlefield smoke banks, crimson banner accents, sepia grade."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sepia-Crimson Chariot Duel Tableau"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heroic warrior silhouetted at the centre of the tableau", src="original_shot_description / camera_angle", tags=["warrior"], min=0.02, where="center"),
    dict(item="Chariot and horse lineups on the battlefield", src="hero_focus / camera_angle", tags=["chariots"], min=0.04),
    dict(item="Blazing solar halo disc backlight", src="lighting / vfx_elements", tags=["sun"], min=0.03),
    dict(item="Flaming arrow smoke trails and floating embers", src="vfx_elements", tags=["arrows", "embers"], min=0.003),
    dict(item="Swirling battlefield smoke clouds", src="atmosphere / vfx_elements", tags=["smoke"], min=0.04),
    dict(item="Low-angle wide graphic-novel framing", src="camera_plan / camera_angle", cam=dict(z_max=1.6, pitch_min=-2, lens_max=40)),
    dict(item="Harsh chiaroscuro rim light, crushed blacks; sepia, bronze, deep crimson accents", src="lighting_plan / palette", visual=True),
    dict(item="Brutal hyper-stylized 300-like graphic-novel war look with grain", src="vfx_requirements / art_style", visual=True),
]
VISUAL = {
    6: "pass: crushed-black silhouettes of warrior, chariots and banners against a blazing amber sun disc, sepia-bronze grade with crimson banner accents; no teal split light (backlit wide, not a close-up)",
    7: "partial: symmetrical 300-style graphic-novel tableau with grain and flaming arrow trails; the chariot lineups merge into dark smoke masses and the embers read as soft pale flecks rather than sparks",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(130)
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    k.world_sky(zenith=(0.08, 0.035, 0.02), horizon=(0.9, 0.38, 0.1), ground=(0.04, 0.025, 0.02), strength=1.0)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.5, 0.18), strength=4.0)
    k.ground(size=600, c1=(0.09, 0.06, 0.04), c2=(0.16, 0.1, 0.06), scale=0.4, bump=0.6)
    cam = Vector((0, -6.0, 0.6))
    sil = k.silhouette_mat("crush", (0.012, 0.009, 0.008))
    # giant sun disc low on the horizon behind the warrior (solid emission core + thin hot ring)
    S = [k.disc("sun_core", 18.5, (0, 140, 24), k.emission("sun_m", (1.0, 0.55, 0.16), 5.0), rot=(90, 0, 0), seg=96),
         k.torus("sun_ring", 20, 0.35, (0, 139, 24), k.emission("sunr_m", (1.0, 0.75, 0.35), 5.0), rot=(90, 0, 0), seg=128, minor=6)]
    k.tag(k.join(S, "sun"), "sun")
    k.tag(k.disc("sun_glow", 34, (0, 142, 24), k.glow_falloff("sung_m", (1.0, 0.35, 0.08), 1.2, 1.6), rot=(90, 0, 0), seg=64), "sunglow")
    # centred warrior at full draw, crushed to black
    k.hero("karna", (0, 0, 0), face=0, pose_name="bow_full_draw", scale=1.05, silhouette=sil, tag_name="warrior")
    # chariot + horse lineups, both flanks, side-on silhouettes
    for i, (x, y, f) in enumerate([(-11, 20, 90), (12, 22, -90), (-24, 34, 90), (25, 36, -90)]):
        k.tag(k.kit("krk_arjuna_chariot" if i % 2 == 0 else "krk_rank_chariot", (x, y, 0), f, 1.0, m=sil), "chariots")
        k.tag(k.kit("krk_horse_team_dark", (x, y, 0), f, 1.0, m=sil), "chariots")
        # crimson banner on each chariot
        bx = x + (1.0 if f > 0 else -1.0)
        k.cyl(f"bpole{i}", 0.04, 6.0, (bx, y, 0), sil, seg=6)
        k.tag(k.ribbon(f"banner{i}", [(bx, y, 5.9), (bx + (1.6 if f < 0 else -1.6), y + 0.3, 5.6), (bx + (3.0 if f < 0 else -3.0), y, 5.75)],
                       [0.9, 0.7, 0.35], k.mat(f"crim{i}", (0.5, 0.03, 0.03), 0.6, emit=(0.7, 0.03, 0.02), emit_strength=1.2), up=(0, 1, 0)), "banners")
    # distant infantry line on the horizon
    k.soldier_line(-40, 40, 45, 40, kind="krk_kaurava_soldier", m=sil, seed=3, tag_name="crowd")
    # smoke banks: dark umber masses low across the field, lit amber on top by the sun
    smoke_m = k.mat_noise("smoke_m", (0.08, 0.05, 0.035), (0.22, 0.12, 0.06), scale=0.1, rough=1.0, bump=0.1)
    sm = A.cloud_bank((0, 70, 4), (70, 15, 2), n=18, r=(6, 12), m=smoke_m, seed=4, name="smoke", squash=0.45, disp=2.5)
    sm.visible_shadow = False
    k.tag(sm, "smoke")
    # flaming arrow trails arcing over the field (fire head + grey smoke tail)
    fire = k.emission("fire_m", (1.0, 0.45, 0.08), 8.0)
    smk = k.glow_falloff("trail_m", (0.35, 0.22, 0.14), 0.8, 1.5)
    AR = []
    for i in range(9):
        x0 = rnd.uniform(-28, 28); z0 = rnd.uniform(7, 14); y0 = rnd.uniform(25, 50)
        d = Vector((rnd.choice((-1, 1)) * rnd.uniform(5, 9), rnd.uniform(-3, 3), -rnd.uniform(1, 3)))
        p0 = Vector((x0, y0, z0)); p1 = p0 + d
        AR.append(k.ribbon(f"trail{i}", [p0, p0 + d * 0.5, p1], [0.02, 0.25, 0.5], smk, up=(0, 1, 0)))
        AR.append(k.sphere(f"fhead{i}", 0.35, tuple(p0), fire, seg=8))
    ao = k.join(AR, "arrows"); ao.visible_shadow = False
    k.tag(ao, "arrows")
    k.tag(k.motes((0, 4, 2.5), (9, 6, 2.5), n=200, r=(0.02, 0.045), color=(1.0, 0.36, 0.05), strength=3, seed=5, name="embers"), "embers")
    # rim kicker so the silhouette edges catch hot light
    k.light("SPOT", (0, 12, 2.5), color=(1.0, 0.5, 0.2), energy=1500, size=0.5, target=(0, 0, 1.3), spot=12)
    k.camera(tuple(cam), (0, 20, 5.2), lens=32)
    k.post(mist=(30, 120, (0.75, 0.32, 0.1), 0.45), bloom=0.35, grain=0.08, vignette=0.45,
           tint=(1.0, 0.72, 0.45, 0.3), saturation=0.85, contrast=18)
