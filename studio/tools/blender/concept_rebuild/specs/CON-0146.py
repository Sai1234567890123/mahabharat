"""CON-0146 Bhima vs Hidimba / Bakasura / Kirmira forest-ruin melee choreography & heavy-impact dust FX.
Photorealistic Elden Ring-style dark fantasy melee in sunlit overgrown temple ruins: iron-armored warrior clashing
with a hulking beastly juggernaut over a radial dust shockwave amidst crumbling sandstone columns & banyan roots."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forest Ruin Boss Duel and Heavy Dust Shockwave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored warrior lunging in lateral sword combat stance", src="original_shot_description / style", tags=["warrior"], min=0.025, where="left"),
    dict(item="Hulking dark-iron beastly juggernaut with crimson eye/blade glow", src="original_shot_description / palette", tags=["juggernaut"], min=0.05, where="right"),
    dict(item="Crumbling vine-draped sandstone ruin columns and forest trees", src="style / required_assets", tags=["ruins"], min=0.14),
    dict(item="Radial ground-impact dust shockwave and beige battlefield dust clouds", src="style vfx_elements", tags=["dust"], min=0.03),
    dict(item="Eye-level / lateral medium-wide fight choreography framing", src="camera_plan / style", cam=dict(lens_max=38, z_max=1.8)),
    dict(item="Harsh midday sunlight through ruins with dusty sandstone beige, dark iron, moss, and crimson glint", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: crisp midday sun on sandstone columns, dark-iron warrior and juggernaut with a crimson slash glint and beige dust rings; the sky reads pale haze rather than dappled jungle canopy, moss is barely visible, and the juggernaut is a statue-like brute whose head clips the top edge",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.32, 0.52, 0.72), horizon=(0.78, 0.76, 0.68), ground=(0.24, 0.2, 0.14), strength=1.1,
                sun_dir=(-0.25, 0.85, 0.55), sun_color=(1.0, 0.94, 0.78), sun_glow=0.8, glow_size=0.012)
    k.sun(azimuth=-145, elevation=48, color=(1.0, 0.92, 0.76), strength=4.8, angle=2.0)

    k.ground(size=300, c1=(0.36, 0.28, 0.18), c2=(0.54, 0.44, 0.3), scale=0.45, rough=0.88, bump=0.45)

    # Crumbling vine-draped sandstone ruin columns & jungle trees
    sand = k.mat_noise("ruin_sandstone", (0.44, 0.36, 0.26), (0.64, 0.54, 0.38), scale=0.6, rough=0.82, bump=0.55)
    moss = k.mat_noise("ruin_olive", (0.14, 0.24, 0.1), (0.28, 0.4, 0.16), scale=0.9, rough=0.85, bump=0.35)
    bark = k.mat("banyan_b", (0.2, 0.14, 0.09), rough=0.9)
    RU = [
        k.pillar((-4.2, 3.8, 0.0), h=6.5, r=0.55, m=sand, bands=5, name="rcol1"),
        k.pillar((4.5, 4.2, 0.0), h=5.5, r=0.55, m=sand, bands=4, name="rcol2"),
        k.pillar((-2.2, 8.5, 0.0), h=7.0, r=0.5, m=sand, bands=5, name="rcol3"),
        k.pillar((2.4, 8.8, 0.0), h=7.0, r=0.5, m=sand, bands=5, name="rcol4"),
        k.arch((-2.2, 8.5, 7.2), (2.4, 8.8, 7.2), rise=2.0, thick=0.65, m=sand, name="ruin_arch", pointed=0.6),
        k.box("fallen_block", (2.6, 1.2, 0.9), (-4.8, 1.5, 0.45), sand, rot=(0, 8, 28)),
    ]
    t1, c1 = k.tree((-7.5, 6.5, 0.0), h=12.0, trunk_r=0.85, canopy_r=6.5, bark=bark, leaf=moss, seed=1, roots=16, name="ruin_treeL")
    t2, c2 = k.tree((7.8, 7.0, 0.0), h=12.5, trunk_r=0.85, canopy_r=6.8, bark=bark, leaf=moss, seed=2, roots=16, name="ruin_treeR")
    RU += [t1, c1, t2, c2]
    for o in RU:
        k.tag(o, "ruins")

    # Iron-armored hero warrior lunging right
    iron = k.mat("warrior_iron", (0.14, 0.15, 0.17), rough=0.38, metal=0.85)
    h = k.hero("karna", (-1.55, 0.2, 0.0), face=80, pose_name="sword_draw", scale=1.0, silhouette=iron, tag_name="warrior")
    sw, _, _ = A.hold_sword(h, "R", length=1.15, m=k.mat("steel_b", (0.72, 0.74, 0.78), rough=0.2, metal=0.95), name="hero_blade")
    k.tag(sw, "warrior")

    # Hulking dark-iron beastly juggernaut with crimson eye/blade glow
    brute_m = k.mat_noise("juggernaut_iron", (0.06, 0.06, 0.07), (0.14, 0.13, 0.14), scale=0.8, rough=0.45, bump=0.4)
    crim_em = k.emission("crimson_glint", (1.0, 0.1, 0.16), 16.0)
    jg = k.guardian_statue((1.75, 0.4, 0.0), h=3.4, m=brute_m, face=-85, weapon="gada", name="juggernaut")
    eye_l = k.sphere("jg_eye", 0.06, (1.42, 0.35, 2.72), crim_em, seg=10)
    crim_arc = k.smear((0.9, 0.3, 1.5), 0.85, 120, 230, width=0.1, color=(1.0, 0.12, 0.18), strength=5, plane_rot=(80, 10, 0), name="crimson_slash")
    for o in (jg, eye_l, crim_arc):
        o.visible_shadow = o is jg
        k.tag(o, "juggernaut")

    # Radial dust shockwave & beige battlefield dust clouds
    DS = [
        A.solid_clouds((0.1, 1.9, 0.2), (3.6, 0.6, 0.15), n=12, r=(0.35, 0.75), c1=(0.56, 0.46, 0.32),
                       c2=(0.76, 0.65, 0.48), seed=146, emit=0.45, name="melee_dust"),
    ]
    DS += k.shock_rings((0.1, 0.3, 0.12), [1.8, 3.2], color=(0.85, 0.76, 0.6), strength=5.0, thick=0.06, name="dust_ring")
    for o in DS:
        k.tag(o, "dust")

    k.light("POINT", (0.2, -0.4, 1.6), color=(1.0, 0.22, 0.2), energy=90, size=0.3).visible_camera = False
    k.camera((-0.1, -4.6, 1.2), (0.0, 1.0, 1.8), lens=26)
    k.post(mist=(14, 95, (0.72, 0.64, 0.52), 0.32), bloom=0.55, contrast=10, saturation=1.05, vignette=0.22)
