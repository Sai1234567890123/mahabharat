"""CON-0148 Anamorphic 2.33:1 cel-shaded close-up framing for young Abhimanyu / Nakula in battle. High-contrast
modern 2D OVA anime look: tight MCU of young warrior with slate-teal scarf & bandaged hand gripping sword hilt with
neon-crimson glowing blade edge against swirling rust-canyon terracotta dust clouds and branching white lightning."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Anamorphic Cel-Shaded Young Warrior Battle Close-Up"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tight MCU of young warrior with slate-teal scarf in battle pose", src="original_shot_description / lighting_plan", tags=["warrior"], min=0.08, where="center"),
    dict(item="Sword hilt and neon-crimson glowing blade edge in foreground", src="style vfx_elements / palette", tags=["blade"], min=0.008),
    dict(item="Swirling rust-canyon terracotta and crimson dust storm clouds", src="original_shot_description / style", tags=["dust"], min=0.06),
    dict(item="Branching blinding-white storm lightning bolts behind", src="style vfx_elements", tags=["lightning"], min=0.005),
    dict(item="Eye-level tight anamorphic medium-close-up framing", src="camera_plan", cam=dict(lens_min=42, z_min=1.2, z_max=1.8)),
    dict(item="Smoky rust terracotta storm light with neon crimson glow, slate-teal scarf, and core white", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.08, 0.06), horizon=(0.66, 0.24, 0.14), ground=(0.14, 0.05, 0.03), strength=1.05,
                sun_dir=(0.2, 1.0, 0.12), sun_color=(1.0, 0.42, 0.2), sun_glow=2.2, glow_size=0.18)
    k.sun(azimuth=160, elevation=14, color=(1.0, 0.48, 0.25), strength=4.2, angle=2.5)

    k.ground(size=250, c1=(0.18, 0.07, 0.04), c2=(0.35, 0.13, 0.07), scale=0.45, bump=0.35)

    # Young warrior in tight MCU with slate-teal scarf
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=-18, pose_name="sword_draw", scale=1.0, tag_name="warrior")
    teal = k.mat("slate_teal_scarf", (0.14, 0.36, 0.42), rough=0.65)
    scarf = k.ribbon("teal_scarf", [(-0.18, -0.1, 1.48), (0.0, -0.15, 1.44), (0.2, -0.08, 1.46), (0.55, 0.18, 1.32), (0.95, 0.4, 1.18)],
                     [0.14, 0.16, 0.14, 0.18, 0.08], teal, up=(0, 1, 0))
    k.tag(scarf, "warrior")

    # Drawn sword with neon-crimson glowing edge & blinding white core
    sw, grip, tip = A.hold_sword(h, "R", length=1.15, m=k.mat("dark_hilt", (0.08, 0.08, 0.1), rough=0.3, metal=0.9), name="ova_sword")
    crimson_em = k.emission("neon_crimson", (1.0, 0.06, 0.08), 18.0)
    edge = k.ribbon("blade_glow", [tuple(grip), tuple(tip)], [0.045, 0.015], crimson_em, up=(0, 1, 0))
    edge.visible_shadow = False
    for o in (sw, edge):
        k.tag(o, "blade")

    # Swirling rust-canyon terracotta dust storm clouds
    dc1 = A.solid_clouds((-2.5, 4.5, 1.4), (3.5, 1.5, 1.0), n=8, r=(1.1, 2.2), c1=(0.45, 0.14, 0.08),
                         c2=(0.72, 0.25, 0.14), seed=1, emit=0.5, name="rust_dustL")
    dc2 = A.solid_clouds((2.8, 5.2, 1.6), (3.5, 1.5, 1.0), n=8, r=(1.1, 2.2), c1=(0.42, 0.12, 0.08),
                         c2=(0.68, 0.22, 0.12), seed=2, emit=0.5, name="rust_dustR")
    for o in (dc1, dc2):
        k.tag(o, "dust")

    # Branching white storm lightning bolts
    w_bolt = k.emission("ova_bolt", (0.98, 0.98, 1.0), 32.0)
    LT = [
        k.ribbon("wbolt1", [(-1.8, 8.0, 4.2), (-1.4, 8.0, 2.8), (-1.7, 8.0, 1.9), (-1.2, 8.0, 0.8)], [0.1, 0.07, 0.05, 0.01], w_bolt, up=(0, 1, 0)),
        k.ribbon("wbolt2", [(1.6, 8.5, 4.4), (1.2, 8.5, 3.0), (1.5, 8.5, 2.1), (1.1, 8.5, 0.9)], [0.09, 0.06, 0.04, 0.01], w_bolt, up=(0, 1, 0)),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    k.light("POINT", tuple(tip), color=(1.0, 0.12, 0.15), energy=220, size=0.25)
    k.light("AREA", (-1.2, -1.8, 1.7), color=(0.85, 0.48, 0.34), energy=95, size=1.4, target=(0, 0, 1.46))

    k.camera((-0.32, -2.18, 1.46), (0.0, 0.0, 1.5), lens=50)
    k.post(mist=(8, 55, (0.62, 0.22, 0.12), 0.42), bloom=0.8, posterize=8, ink=0.9, contrast=12, saturation=1.12, vignette=0.28)
