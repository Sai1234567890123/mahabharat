"""CON-0096 Day 17, Karna's chariot wheel sinks (Kurukshetra). Low-angle medium-wide: the great wheel swallowed to the hub in
ochre mud, Karna braced against it, his tilted chariot behind, heavy dust under an overcast sky pierced by golden shafts."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sunken Chariot Wheel, Day 17"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Chariot wheel sunk deep in the mud, framed large (impending doom)", src="camera_plan / description", tags=["wheel"], min=0.04),
    dict(item="Karna braced at the wheel", src="description", tags=["karna"], min=0.02),
    dict(item="His tilted war chariot behind", src="required_assets", tags=["chariot"], min=0.05),
    dict(item="Heavy battlefield dust banks", src="required_assets / vfx_requirements", tags=["dust"], min=0.08),
    dict(item="Dusty golden-amber light shafts piercing the overcast", src="lighting_plan", tags=["shafts"], min=0.01),
    dict(item="Low-angle dramatic framing", src="camera_plan", cam=dict(z_max=1.0, pitch_min=3)),
    dict(item="Overcast diffuse light; desaturated ash-grey, dusty ochre, weathered bronze, muted crimson", src="lighting_plan / palette",
         visual=True),
    dict(item="Exhaustion and fatalistic stillness", src="vfx_requirements", visual=True),
]
VISUAL = {6: "pass: flat overcast ash-grey sky with amber shafts, ochre mud and dust, bronze chariot, muted crimson banner", 7: "partial: wheel buried to the hub with Karna braced against it reads as stillness; the wheel stands slightly apart from the kit chariot's own wheels rather than being one of them"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(17)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.36, 0.36, 0.36), horizon=(0.62, 0.56, 0.46), ground=(0.2, 0.17, 0.13), strength=1.1)
    k.sun(azimuth=150, elevation=25, color=(1.0, 0.75, 0.42), strength=2.0, angle=6)
    mud = k.mat_noise("mud", (0.2, 0.15, 0.09), (0.34, 0.26, 0.15), scale=1.4, rough=0.85, bump=0.6)
    k.tag(k.plane("ground", 400, 400, (0, 100, 0), mud), "ground")
    # the sinking wheel: big spoked bronze-bound wheel, buried to above the hub, mud heaped round it
    wood = k.mat_noise("wheel_wood", (0.22, 0.13, 0.07), (0.32, 0.2, 0.1), scale=3, rough=0.7, bump=0.3)
    bronze = k.mat("bronze", (0.45, 0.3, 0.14), rough=0.35, metal=0.9)
    w = k.wheel((-0.6, 2.0, 0.45), r=1.45, spokes=12, m=wood, rim_m=bronze, face=115, name="sunk_wheel")
    w.rotation_euler.y = math.radians(-9)
    k.tag(w, "wheel")
    lip = [k.sphere(f"mudlip{i}", rnd.uniform(0.25, 0.5), (-0.6 + math.cos(a) * 1.2, 2.0 + math.sin(a) * 0.45, 0.05), mud, seg=10,
                    scale=(1.4, 1.0, 0.45)) for i, a in enumerate([j * 0.55 for j in range(12)])]
    k.tag(k.join(lip, "mud_lip"), "ground")
    # the chariot, listing toward the sunk side
    ch = k.kit("krk_rank_chariot", (0.6, 5.2, -0.3), 75, 1.0)
    ch.rotation_euler.y = math.radians(7)
    k.tag(ch, "chariot")
    # Karna braced, shoulder to the wheel
    k.hero("karna", (0.95, 1.2, 0), face=-80, pose_name="braced", scale=1.0)
    # dust banks and wrecked field behind
    k.tag(A.solid_clouds((0, 22, 2), (26, 5, 2.5), n=22, r=(3, 6), c1=(0.42, 0.36, 0.28), c2=(0.6, 0.52, 0.4), seed=3, emit=0.35,
                         name="dust"), "dust")
    k.tag(A.solid_clouds((-6, 9, 0.6), (5, 2, 0.4), n=8, r=(1.2, 2.2), c1=(0.38, 0.3, 0.22), c2=(0.52, 0.42, 0.3), seed=6, emit=0.3,
                         name="dust_low"), "dust")
    sil = k.silhouette_mat(color=(0.08, 0.06, 0.05))
    k.instance(k.kit("krk_chariot_wreck", (-7, 14, 0), 40, 1.0, sil), (6, 16, 0), 200)
    for o in k.light_rays((6, 30, 22), (-1, 2, 0), n=7, length=34, spread=7, width=(0.3, 1.4), color=(1.0, 0.72, 0.35), strength=0.35,
                          seed=4, name="shafts"):
        k.tag(o, "shafts")
    k.tag(k.motes((0, 3, 1.5), (5, 4, 1.5), n=200, r=(0.006, 0.015), color=(1.0, 0.8, 0.5), strength=6, seed=2, name="motes"), "dust")
    k.camera((2.8, -3.4, 0.35), (-0.2, 2.5, 1.5), lens=28)
    k.post(mist=(8, 50, (0.55, 0.48, 0.38), 0.5), kuwahara=5, saturation=0.75, contrast=8, vignette=0.35,
           tint=(1.0, 0.85, 0.75, 0.1))
