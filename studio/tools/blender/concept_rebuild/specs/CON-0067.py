"""CON-0067 Hollow-Tree Natural Frame Safe Haven: static 35 mm interior vignette framing a resting/hiding hero
inside the dark curved mouth of a huge hollow tree trunk looking out onto bright sunlit emerald forest canopy."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hollow-Tree Natural Frame Safe Haven"
CHECKLIST = [
    dict(item="Dark curved hollow tree trunk framing the exterior clearing", src="description / assets", tags=["trunk"], min=0.25, where="edges"),
    dict(item="Resting/hiding hero crouched inside the hollow tree mouth", src="description", tags=["hero"], min=0.025),
    dict(item="Bright sunlit emerald forest canopy visible beyond the opening", src="description / lighting", tags=["canopy"], min=0.14, where="center"),
    dict(item="Static 35 mm interior vignette camera", src="camera", cam=dict(lens_min=28, lens_max=45)),
    dict(item="Warm dark bark bounce inside vs sunlit emerald leaves outside", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "partial: warm brown bark walls with moss frame the mouth and a warm bounce on him, the forest outside is brighter; but the outside reads grey-green and hazy rather than sunlit emerald, and the trunk is visibly faceted ribs",
}
# a2 fix pass (13 Dec): crashed before (k.grass takes a 2-tuple centre). Camera moved back behind the trunk so its walls
# frame the opening (trunk 0.148 -> 0.600), hero brought forward inside, darker bark, warm bounce light.
# Preview 2: auto 4/4, gate pass.


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.44, 0.30), horizon=(0.76, 0.88, 0.62), ground=(0.10, 0.16, 0.08), strength=0.95)
    k.sun(azimuth=150, elevation=38, color=(1.0, 0.93, 0.7), strength=5.0)
    k.ground(c1=(0.08, 0.12, 0.05), c2=(0.16, 0.24, 0.09), scale=0.5)

    # Dark curved hollow tree trunk enclosing camera & hero
    bark_m = k.mat_noise("hollow_bark", (0.03, 0.02, 0.012), (0.07, 0.045, 0.028), scale=3.5, rough=0.92, bump=0.75)
    moss_m = k.mat_noise("hollow_moss", (0.08, 0.16, 0.05), (0.18, 0.30, 0.08), scale=4.0, rough=0.88, bump=0.5)
    trunk = a1.hollow_trunk_frame(k, (0.0, 0.0, 0.0), bark_m, moss_m, name="hollow_haven")
    sub = trunk.modifiers.new("smooth_ribs", "SUBSURF")      # soften the faceted rib primitives into one organic mouth
    sub.levels = sub.render_levels = 2
    for p in trunk.data.polygons:
        p.use_smooth = True
    k.tag(trunk, "trunk")

    # Crouching/kneeling hero inside the hollow tree mouth peering out
    k.hero("arjuna", (-0.8, -0.7, 0.0), face=132, pose_name="kneel", tag_name="hero")

    # Bright sunlit emerald forest canopy outside the opening
    ext_bark = k.mat_noise("ext_bark", (0.16, 0.12, 0.08), (0.28, 0.20, 0.14), scale=3.0, rough=0.85)
    ext_leaf = k.mat("emerald_canopy", (0.08, 0.4, 0.06), rough=0.65)
    for i, (tx, ty, th) in enumerate(((-4.5, 11.0, 10), (3.8, 12.5, 11), (0.2, 16.5, 12), (-2.2, 22.0, 13))):
        tr, ca = k.tree((tx, ty, 0.0), h=th, trunk_r=0.75, canopy_r=6.0, bark=ext_bark, leaf=ext_leaf, seed=67 + i, roots=8, name=f"haven_tree{i}")
        k.tag(tr, "canopy"); k.tag(ca, "canopy")
    k.tag(k.grass((0.0, 8.5), (8, 6), n=3000, h=(0.35, 0.8), m=ext_leaf, seed=67), "canopy")

    k.light("AREA", (0.6, 1.8, 1.6), color=(1.0, 0.8, 0.55), energy=300, size=2.0, target=(-0.8, -0.7, 0.8))   # warm bark bounce on him
    k.camera((0.0, -5.0, 1.2), (0.0, 9.0, 1.5), lens=35)   # a2: back behind the trunk so its walls frame the mouth
    k.post(mist=(14, 60, (0.55, 0.78, 0.45), 0.2), bloom=0.55, bloom_threshold=0.88, vignette=0.45, saturation=1.15)
