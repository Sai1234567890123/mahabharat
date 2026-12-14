"""CON-0067 Hollow-Tree Natural Frame Safe Haven: static 35 mm interior vignette framing a resting/hiding hero
inside the dark curved mouth of a huge hollow tree trunk looking out onto bright sunlit emerald forest canopy."""
import pathlib
import math
import random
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
    4: "partial: furrowed dark bark walls with a warm bounce on the inner wall and the resting hero frame a sunlit clearing of bright emerald ferns; the leaf canopy sits mostly above the opening so the outside reads as grey trunks against a pale sky, and the moss pads on the lip read as smooth lumps",
}
# a4 redo (14 Dec): faceted rib trunk replaced by a smooth furrowed hollow tube (_agent4.hollow_tube), sunlit ferns.
# a2 fix pass (13 Dec): crashed before (k.grass takes a 2-tuple centre). Camera moved back behind the trunk so its walls
# frame the opening (trunk 0.148 -> 0.600), hero brought forward inside, darker bark, warm bounce light.
# Preview 2: auto 4/4, gate pass.


def build(k):
    import _agent4 as a4
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.30, 0.50, 0.70), horizon=(0.70, 0.82, 0.68), ground=(0.10, 0.16, 0.08), strength=1.0)
    k.sun(azimuth=20, elevation=48, color=(1.0, 0.93, 0.74), strength=4.5, angle=2.0)  # from behind the trunk: leaves sunlit
    k.ground(c1=(0.07, 0.12, 0.04), c2=(0.16, 0.26, 0.08), scale=0.5)

    # gnarled hollow trunk around the camera, ragged flared mouth at y=1 (smooth noisy wall, no ribs)
    bark_m = k.mat_noise("hollow_bark", (0.035, 0.022, 0.012), (0.13, 0.08, 0.045), scale=9.0, rough=0.92, bump=1.0)
    trunk = a4.hollow_tube(k, -7.0, 1.0, 1.8, bark_m, center=(0.0, 1.2), sx=1.35, rough=0.22, mouth=-0.18, seed=67, rings=70, seg=140, furrow=0.09,
                           name="hollow_haven")
    k.tag(trunk, "trunk")
    litter_m = k.mat_noise("trunk_litter", (0.05, 0.035, 0.02), (0.13, 0.09, 0.05), scale=5.0, rough=0.95, bump=0.8)
    k.tag(k.plane("trunk_floor", 3.8, 8.0, (0.0, -3.0, 0.03), litter_m), "trunk")
    moss_m = k.mat_noise("hollow_moss", (0.03, 0.07, 0.015), (0.09, 0.17, 0.04), scale=14.0, rough=0.95, bump=1.0)
    rnd = random.Random(67)
    for j in range(18):  # flat moss patches hugging the lip of the mouth
        a = rnd.uniform(0, 2 * math.pi)
        k.tag(k.sphere(f"moss{j}", rnd.uniform(0.12, 0.28), (math.cos(a) * 1.95, rnd.uniform(0.5, 1.0), 1.2 + math.sin(a) * 1.45),
                       moss_m, seg=10, scale=(1.6, 0.35, 0.6)), "trunk")

    # hero resting, half-turned to the light, just inside the mouth
    k.hero("arjuna", (-0.9, -1.0, 0.03), face=150, pose_name="kneel", tag_name="hero")

    # sunlit emerald forest outside: big canopies close enough to fill the opening, ferns and a clearing
    ext_bark = k.mat_noise("ext_bark", (0.14, 0.10, 0.06), (0.26, 0.19, 0.12), scale=3.0, rough=0.85)
    leafs = [k.mat_noise("emerald_canopy", (0.10, 0.34, 0.06), (0.32, 0.62, 0.12), scale=3.0, rough=0.7, bump=0.6),
             k.mat_noise("emerald_canopy2", (0.08, 0.28, 0.08), (0.24, 0.52, 0.16), scale=3.0, rough=0.7, bump=0.6)]
    for i, (tx, ty, th, cr) in enumerate(((-4.5, 9.0, 6.5, 4.0), (4.5, 10.0, 7.0, 4.5), (0.8, 15.0, 9, 5.5),
                                          (-3.5, 20.0, 12, 6.5), (4.0, 22.0, 12, 6.0), (-8.0, 16.0, 10, 5.5))):
        tr, ca = k.tree((tx, ty, 0.0), h=th, trunk_r=0.6, canopy_r=cr, bark=ext_bark, leaf=leafs[i % 2], seed=67 + i,
                        roots=8, name=f"haven_tree{i}")
        k.tag(tr, "canopy"); k.tag(ca, "canopy")
    fern_m = k.mat("fern_m", (0.12, 0.38, 0.07), rough=0.6)
    for j in range(14):
        f = k.fern_card((rnd.uniform(-6, 6), rnd.uniform(3.5, 12.0), 0.0), size=rnd.uniform(0.9, 1.6), m=fern_m,
                        rot=(0, 0, rnd.uniform(-40, 40)), seed=j, name=f"fern{j}")
        k.tag(f, "canopy")
    k.tag(k.grass((0.0, 8.0), (7, 5), n=1500, h=(0.15, 0.4), m=fern_m, seed=67), "canopy")

    # warm bark bounce inside: a low warm area light reflecting off the floor onto the hero and the inner wall
    for L in (k.light("AREA", (0.8, -0.2, 0.4), color=(1.0, 0.62, 0.32), energy=220, size=1.5, target=(-0.9, -1.0, 1.0)),
              k.light("POINT", (0.5, -2.5, 2.0), color=(1.0, 0.6, 0.3), energy=60, size=0.5)):
        L.visible_camera = False
        L.visible_glossy = False
    k.camera((0.2, -4.0, 1.25), (-0.2, 6.0, 1.6), lens=35)
    k.post(mist=(12, 50, (0.60, 0.78, 0.55), 0.25), bloom=0.5, bloom_threshold=0.9, vignette=0.4, contrast=8)
