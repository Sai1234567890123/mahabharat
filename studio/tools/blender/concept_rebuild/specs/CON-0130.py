"""CON-0130 High-contrast sepia/crimson color-grade & speed-ramp combat reference (300 look). Gritty hyper-stylized
mythic cinema tableau: crisp dark warrior & war-chariot silhouettes against a blazing burnt-orange solar halo disc,
saturated bronze-amber rim light, sharp cyan-teal shadow split, flaming arrow trails, embers, and battle smoke."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sepia and Burnt-Orange 300-Style Heroic Silhouette Tableau"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heroic warrior silhouette with drawn blade in center foreground", src="original_shot_description / camera_angle", tags=["hero"], min=0.03, where="center"),
    dict(item="War chariot and horse team silhouettes framing the battlefield", src="style camera_angle", tags=["chariot"], min=0.05),
    dict(item="Blazing solar halo disc centered behind the warrior", src="style vfx_elements", tags=["sun_halo"], min=0.04),
    dict(item="Flaming arrow smoke trails and dense floating golden embers", src="style vfx_elements", tags=["embers"], min=0.004),
    dict(item="Heavy swirling sepia-orange battlefield smoke clouds", src="style atmosphere / vfx_elements", tags=["smoke"], min=0.03),
    dict(item="Dramatic low-angle symmetrical silhouette framing", src="camera_angle", cam=dict(lens_max=38, z_max=1.3, pitch_min=2)),
    dict(item="Crushed blacks, burnt orange solar backlight, and sharp cyan-teal shadow split", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.03, 0.02), horizon=(1.0, 0.42, 0.08), ground=(0.04, 0.02, 0.015), strength=1.15,
                sun_dir=(0.0, 1.0, 0.07), sun_color=(1.0, 0.52, 0.1), sun_glow=4.5, glow_size=0.18)
    k.sun(azimuth=180, elevation=7, color=(1.0, 0.54, 0.14), strength=7.0, angle=2.0)

    k.ground(size=350, c1=(0.05, 0.025, 0.018), c2=(0.12, 0.05, 0.025), scale=0.45, rough=0.88, bump=0.4)

    # Central heroic warrior silhouette with drawn bronze sword
    sil_b = k.mat("bronze_sil", (0.04, 0.025, 0.018), rough=0.35, metal=0.75)
    h = k.hero("karna", (0.0, -0.4, 0.0), face=10, pose_name="sword_draw", scale=1.05, silhouette=sil_b, tag_name="hero")
    sw, _, _ = A.hold_sword(h, "R", length=1.15, m=k.mat("sw_bronze", (0.72, 0.45, 0.18), rough=0.22, metal=0.95), name="hero_sword")
    k.tag(sw, "hero")

    # Flanking war chariot & horse team silhouettes
    sil = k.silhouette_mat((0.02, 0.012, 0.01))
    CH = [
        k.kit("krk_rank_chariot", (-2.9, 4.5, 0.0), face=18, scale=1.0, m=sil),
        k.kit("krk_horse_team", (2.8, 3.8, 0.0), face=-18, scale=1.0, m=sil),
    ]
    for o in CH:
        k.tag(o, "chariot")

    # Blazing giant solar disc & halo behind warrior
    cam = (0.0, -5.2, 0.9)
    sd = k.disc("sun_disc", 4.6, (0.0, 42.0, 4.8), k.emission("sun_300", (1.0, 0.78, 0.25), 11.0), rot=(90, 0, 0))
    sh = k.halo((0.0, 40.0, 4.8), 6.5, color=(1.0, 0.55, 0.12), strength=7.0, face_to=cam, rings=1, rays=12, name="solar_halo")
    for o in (sd, sh):
        o.visible_shadow = False
        k.tag(o, "sun_halo")

    # Flaming arrow trails & dense golden ember sparks
    em_hot = k.emission("ember_300", (1.0, 0.65, 0.15), 24.0)
    EM = [
        A.embers((0.0, 1.5, 1.5), (4.5, 3.5, 1.8), n=240, color=(1.0, 0.55, 0.12), strength=24, seed=130,
                 streak=0.22, dirn=(0.35, 0.05, 0.8), name="sparks"),
    ]
    for i, (x0, z0, x1, z1) in enumerate([(-3.5, 4.2, -0.8, 2.2), (3.8, 4.6, 1.0, 2.4), (-2.4, 5.2, 0.4, 3.1)]):
        EM.append(k.arrow((x0, 3.5, z0), (x1, 1.8, z1), r=0.015, m=em_hot, head_m=em_hot, name=f"farr_{i}"))
        EM.append(k.ribbon(f"atrail_{i}", [(x0, 3.5, z0), ((x0 + x1) * 0.5, 2.6, (z0 + z1) * 0.5), (x1, 1.8, z1)],
                           [0.01, 0.04, 0.06], k.glow_falloff(f"tr_{i}", (1.0, 0.48, 0.12), 6.0, 1.2), up=(0, 1, 0)))
    for o in EM:
        o.visible_shadow = False
        k.tag(o, "embers")

    # Swirling sepia-orange battlefield smoke
    sm = A.solid_clouds((0.0, 10.5, 1.6), (8.0, 3.0, 1.0), n=12, r=(1.4, 2.8), c1=(0.24, 0.1, 0.04),
                        c2=(0.55, 0.24, 0.07), seed=8, emit=0.45, name="sepia_smoke")
    k.tag(sm, "smoke")

    # Sharp cyan-teal key/split vs burnt orange rim
    k.light("SPOT", (0.0, 5.0, 2.8), color=(1.0, 0.52, 0.1), energy=3000, size=0.5, target=(0, -0.4, 1.3), spot=45)
    k.light("AREA", (-2.2, -3.5, 1.6), color=(0.15, 0.72, 0.82), energy=95, size=2.0, target=(0, -0.4, 1.35))

    k.camera(cam, (0.0, 2.0, 1.55), lens=32)
    k.post(mist=(12, 85, (0.72, 0.3, 0.07), 0.48), bloom=0.75, contrast=18, saturation=1.08, vignette=0.38)
