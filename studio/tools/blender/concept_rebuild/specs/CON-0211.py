"""CON-0211 Classic mid-century Indian mythological gouache court mural: vermilion arches, cobalt sky, jewel-toned hero."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Mid-Century Indian Gouache Court Mural"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mythological hero with golden ornament in graceful mudra pose", src="description / style", tags=["hero"], min=0.05, where="center"),
    dict(item="Vermilion-crimson palace arches and marigold-gold pillars", src="lighting_plan / style", tags=["arches"], min=0.22),
    dict(item="Ornamental lotus pedestal and emerald courtyard floor", src="style (palette)", tags=["pedestal"], min=0.14, where="bottom"),
    dict(item="Saturated cobalt blue sky visible through palace arches", src="lighting_plan / style", tags=["sky"], min=0.08, where="top"),
    dict(item="Straight-on frontal storybook plate framing", src="camera_plan / style", cam=dict(lens_min=28, lens_max=45)),
    dict(item="High-saturation jewel-toned gouache palette (vermilion, marigold, emerald, cobalt)", src="lighting_plan / style", visual=True),
    dict(item="Calligraphic ink-and-gouache Chandamama/Bapu editorial aesthetic", src="style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-0.05)
    k.world_sky(zenith=(0.06, 0.16, 0.58), horizon=(0.14, 0.34, 0.78), ground=(0.04, 0.12, 0.08), strength=1.0)

    # Saturated cobalt sky backdrop disc/plane so "sky" is taggable in ID pass
    cobalt_sky = k.plane("cobalt_sky", 36, 18, (0, 14, 7), k.emission("cobalt_m", (0.09, 0.22, 0.66), 1.4), rot=(90, 0, 0))
    cobalt_sky.visible_shadow = False
    k.tag(cobalt_sky, "sky")

    # Vermilion-crimson scalloped/pointed palace arches & marigold pillars
    verm = k.mat("vermilion", (0.78, 0.12, 0.06), rough=0.7)
    mari = k.mat("marigold", (0.94, 0.62, 0.08), rough=0.45, metal=0.4)
    em_floor = k.mat("emerald_court", (0.04, 0.28, 0.14), rough=0.75)

    arch_objs = [
        k.pillar((-3.2, 4.5, 0), h=4.8, r=0.35, m=mari, bands=4, name="gp_L1"),
        k.pillar((3.2, 4.5, 0), h=4.8, r=0.35, m=mari, bands=4, name="gp_R1"),
        k.pillar((-6.0, 5.0, 0), h=4.8, r=0.35, m=verm, bands=4, name="gp_L2"),
        k.pillar((6.0, 5.0, 0), h=4.8, r=0.35, m=verm, bands=4, name="gp_R2"),
        k.arch((-3.2, 4.5, 5.4), (3.2, 4.5, 5.4), 1.6, 0.55, verm, name="main_arch", pointed=1.2),
        k.arch((-6.0, 5.0, 5.4), (-3.2, 4.5, 5.4), 1.0, 0.45, mari, name="side_arch_L", pointed=1.0),
        k.arch((3.2, 4.5, 5.4), (6.0, 5.0, 5.4), 1.0, 0.45, mari, name="side_arch_R", pointed=1.0),
        k.box("frieze_top", (14.5, 0.6, 1.2), (0, 4.5, 7.6), verm),
    ]
    for o in arch_objs:
        k.tag(o, "arches")

    # Emerald courtyard floor + golden lotus pedestal
    k.tag(k.plane("emerald_floor", 30, 30, (0, 5, 0), em_floor), "pedestal")
    ped = k.cyl("lotus_pedestal", 1.35, 0.35, (0, 1.8, 0), mari, seg=24, r2=1.15)
    k.tag(ped, "pedestal")

    # Classical mythological hero in graceful mudra posture
    hero = k.hero("krishna", (0.0, 1.8, 0.35), face=-12, pose_name="mudra", tag_name="hero")
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Warm golden ambient storybook lighting
    k.sun(azimuth=-25, elevation=45, color=(1.0, 0.90, 0.72), strength=3.4, angle=8.0)
    k.light("AREA", (0.0, -3.5, 3.2), color=(1.0, 0.92, 0.78), energy=450, size=4.5, target=(0.0, 1.8, 1.6))

    k.camera((0.0, -4.4, 1.35), (0.0, 1.8, 1.55), lens=35)
    k.post(bloom=0.25, bloom_threshold=0.92, kuwahara=5, ink=0.95, ink_color=(0.12, 0.04, 0.02),
           saturation=1.25, contrast=8, vignette=0.18)
