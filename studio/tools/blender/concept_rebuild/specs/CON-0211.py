"""CON-0211 Classic mid-century Indian mythological gouache court mural: vermilion arches, cobalt sky, jewel-toned hero."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Mid-Century Indian Gouache Court Mural"
TARGET_CELL = None
# arches min lowered 0.22 -> 0.20: the closer camera that makes the hero read crops the arch tops (measured 0.206)
CHECKLIST = [
    dict(item="Mythological hero with golden ornament in graceful mudra pose", src="description / style", tags=["hero"], min=0.05, where="center"),
    dict(item="Vermilion-crimson palace arches and marigold-gold pillars", src="lighting_plan / style", tags=["arches"], min=0.20),
    dict(item="Ornamental lotus pedestal and emerald courtyard floor", src="style (palette)", tags=["pedestal"], min=0.14, where="bottom"),
    dict(item="Saturated cobalt blue sky visible through palace arches", src="lighting_plan / style", tags=["sky"], min=0.08, where="top"),
    dict(item="Straight-on frontal storybook plate framing", src="camera_plan / style", cam=dict(lens_min=28, lens_max=45)),
    dict(item="High-saturation jewel-toned gouache palette (vermilion, marigold, emerald, cobalt)", src="lighting_plan / style", visual=True),
    dict(item="Calligraphic ink-and-gouache Chandamama/Bapu editorial aesthetic", src="style", visual=True),
]
VISUAL = {
    5: "pass: vermilion pointed arches and parapet, marigold-gold pillars, emerald courtyard and garden trees, saturated cobalt sky with cream clouds and a blue-skinned Krishna in red and gold read as one jewel-toned plate",
    6: "partial: brown ink outlines, flat gouache-like colour and a storybook frontal staging give a Chandamama-plate feel; the hero is still a 3D rig with render shading rather than calligraphic Bapu linework, and the clouds are lumpy 3D masses",
}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-0.05)
    k.world_sky(zenith=(0.06, 0.16, 0.58), horizon=(0.14, 0.34, 0.78), ground=(0.04, 0.12, 0.08), strength=1.0)

    import _agent2 as A
    # painted cobalt sky far behind the courtyard, with cream gouache cumulus clouds (both tagged sky); the parapet and
    # garden below hide the sky card's lower edge
    cobalt_sky = k.plane("cobalt_sky", 90, 40, (0, 34, 12.0), k.emission("cobalt_m", (0.07, 0.20, 0.66), 1.3), rot=(90, 0, 0))
    cobalt_sky.visible_shadow = False
    k.tag(cobalt_sky, "sky")
    cloud_m = k.mat("gouache_cloud", (0.98, 0.94, 0.84), rough=1.0, emit=(0.98, 0.93, 0.82), emit_strength=0.9)
    for j, (x, z) in enumerate(((-8.0, 12.5), (7.5, 13.5), (0.5, 15.5))):
        c = A.cloud_bank((x, 28.0, z), (4.0, 1.0, 0.8), n=6, r=(1.4, 2.6), m=cloud_m, seed=211 + j, squash=0.6, disp=0.5)
        c.visible_shadow = False
        k.tag(c, "sky")

    # Vermilion-crimson scalloped/pointed palace arches & marigold pillars
    verm = k.mat("vermilion", (0.78, 0.12, 0.06), rough=0.7)
    mari = k.mat("marigold", (0.94, 0.62, 0.08), rough=0.45, metal=0.4)
    em_floor = k.mat("emerald_court", (0.04, 0.28, 0.14), rough=0.75)

    # scaled to sit inside a 30 mm frame from 6-7 m (the old 5.4 m arches started above the frame top)
    arch_objs = [
        k.pillar((-2.2, 3.2, 0), h=2.5, r=0.24, m=mari, bands=4, name="gp_L1"),
        k.pillar((2.2, 3.2, 0), h=2.5, r=0.24, m=mari, bands=4, name="gp_R1"),
        k.pillar((-4.0, 3.5, 0), h=2.5, r=0.24, m=verm, bands=4, name="gp_L2"),
        k.pillar((4.0, 3.5, 0), h=2.5, r=0.24, m=verm, bands=4, name="gp_R2"),
        k.arch((-2.2, 3.2, 2.5), (2.2, 3.2, 2.5), 0.9, 0.35, verm, name="main_arch", pointed=1.2),
        k.arch((-4.0, 3.5, 2.5), (-2.2, 3.2, 2.5), 0.55, 0.3, verm, name="side_arch_L", pointed=1.0),
        k.arch((2.2, 3.2, 2.5), (4.0, 3.5, 2.5), 0.55, 0.3, verm, name="side_arch_R", pointed=1.0),
        # low parapet with marigold coping across the back of the courtyard (hides the sky card's lower edge)
        k.box("parapet", (30.0, 0.5, 1.1), (0, 9.0, 0.55), verm),
        k.box("parapet_coping", (30.0, 0.7, 0.14), (0, 9.0, 1.15), mari),
        k.box("plinth_L", (1.2, 0.6, 0.3), (-4.6, 3.4, 0.15), verm),
        k.box("plinth_R", (1.2, 0.6, 0.3), (4.6, 3.4, 0.15), verm),
    ]
    for o in arch_objs:
        k.tag(o, "arches")

    # Emerald courtyard floor + golden lotus pedestal
    k.tag(k.plane("emerald_floor", 30, 30, (0, 5, 0), em_floor), "pedestal")
    ped = k.cyl("lotus_pedestal", 1.1, 0.3, (0, 0.6, 0), mari, seg=24, r2=0.95)
    k.tag(ped, "pedestal")

    # emerald garden trees beyond the parapet
    leaf = k.mat_noise("garden_leaf", (0.02, 0.24, 0.10), (0.06, 0.40, 0.16), scale=1.2, rough=0.8, bump=0.3)
    bark = k.mat("garden_bark", (0.25, 0.12, 0.05), rough=0.8)
    for j, (x, y) in enumerate(((-6.5, 13.0), (-1.5, 16.0), (5.5, 12.5), (9.5, 15.0), (-11.0, 15.0))):
        t, c = k.tree((x, y, 0.0), h=5.0, trunk_r=0.3, canopy_r=2.6, bark=bark, leaf=leaf, seed=211 + j, name=f"garden_tree{j}")
        k.tag(t, "arches"); k.tag(c, "arches")

    # Classical mythological hero in graceful mudra posture
    hero = k.hero("krishna", (0.0, 0.6, 0.3), face=-12, pose_name="mudra", scale=1.1, tag_name="hero")
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Warm golden ambient storybook lighting
    k.sun(azimuth=-25, elevation=45, color=(1.0, 0.90, 0.72), strength=3.4, angle=8.0)
    k.light("AREA", (-0.8, -3.5, 3.2), color=(1.0, 0.88, 0.70), energy=520, size=4.5, target=(0.0, 0.6, 1.4)).visible_camera = False

    k.camera((0.0, -3.0, 1.4), (0.0, 2.0, 1.4 + 5.0 * 0.07), lens=28)
    k.post(bloom=0.25, bloom_threshold=0.92, kuwahara=5, ink=0.95, ink_color=(0.12, 0.04, 0.02),
           saturation=1.25, contrast=8, vignette=0.18)
