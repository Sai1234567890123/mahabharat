"""REF-0222 Leaf-rider on the Yamuna (reel rebuild, original scene): young Krishna crouched on a curved green leaf, carving
across a turquoise river in a sunlit mossy canyon, throwing a white spray wake, a giant waterfall and round tree canopies
behind; low side-tracking angle near the water, dappled midday sun (feature-CG look, 9:16)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Leaf-Rider on the Yamuna"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young Krishna crouched in a carving balance pose", src="mahabharata_application / animation_style", tags=["krishna"], min=0.02),
    dict(item="Curved green leaf board under him", src="start_beats / blender_tasks", tags=["leaf"], min=0.01),
    dict(item="Turquoise river surface", src="palette / middle_beats", tags=["river"], min=0.15),
    dict(item="Crisp white spray wake behind the leaf", src="vfx_elements", tags=["spray"], min=0.005),
    dict(item="Giant waterfall in the background", src="end_beats / vfx_elements", tags=["waterfall"], min=0.03),
    dict(item="Mossy canyon cliffs and spherical tree canopies", src="start_beats / atmosphere", tags=["canyon"], min=0.15),
    dict(item="Low-angle side tracking near the water surface", src="camera_angle", cam=dict(z_max=1.5)),
    dict(item="Bright midday sun filtering through canopy, misty waterfall rim glow", src="lighting", visual=True),
    dict(item="Moss green, turquoise teal, foam white, cream tunic, deep forest shadow green", src="palette", visual=True),
]
VISUAL = {7: "partial: bright overhead sun and saturated greens, but no visible canopy dapple or waterfall rim glow (preview 4: waterfall now visible at left as a pale cascade with spray beads, but flat and without a misty rim glow)",
          8: "pass: moss green canyon, turquoise teal river, white spray, Krishna in cream-gold and red; foam wake ribbons read as stiff white planks"}
CAM = (-2.0, -1.0, 1.0)


def build(k):
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.25, 0.55, 0.85), horizon=(0.75, 0.9, 0.9), ground=(0.1, 0.25, 0.15), strength=1.2)
    k.sun(azimuth=200, elevation=62, color=(1.0, 0.95, 0.82), strength=5.0, angle=2)
    river = k.mat_noise("turquoise", (0.0, 0.22, 0.25), (0.04, 0.48, 0.48), scale=0.6, rough=0.04, bump=0.15, detail=4)
    k.tag(k.plane("river", 300, 300, (0, 60, 0), river), "river")
    # curved leaf board
    leafm = k.mat_noise("leaf", (0.12, 0.38, 0.06), (0.35, 0.62, 0.14), scale=5, rough=0.45, bump=0.2)
    L = [k.sphere("leaf_blade", 1.0, (0, 0, 0.1), leafm, seg=24, scale=(1.25, 0.55, 0.06)),
         k.cyl("leaf_rib", 0.025, 2.4, (0, 0, 0.16), k.mat("rib", (0.5, 0.65, 0.2), 0.5), seg=6, rot=(0, 90, 0)),
         k.sphere("leaf_tip", 0.3, (1.3, 0, 0.3), leafm, seg=12, scale=(1.2, 0.4, 0.15))]
    leaf = k.join(L, "leaf")
    leaf.location = (0, 1.5, 0.02)
    leaf.rotation_euler = (math.radians(-12), 0, math.radians(10))
    k.tag(leaf, "leaf")
    kr = k.hero("krishna", (0, 1.5, 0.18), face=-70, pose_name="braced", scale=0.95)
    kr.rig.rotation_euler.x = math.radians(-10)
    _agent3.no_hero_subsurf()
    # white spray wake
    foam = k.mat("foam", (0.95, 0.98, 1.0), 0.3)
    S = [k.motes((-1.8, 1.9, 0.35), (1.4, 0.5, 0.35), n=260, r=(0.015, 0.05), color=(0.95, 0.98, 1.0), strength=2.5, seed=2,
                 name="spray"),
         k.ribbon("wake_l", [(-0.9, 1.2, 0.03), (-3, 0.6, 0.03), (-7, 0.4, 0.03)], [0.1, 0.25, 0.45], foam),
         k.ribbon("wake_r", [(-0.9, 1.8, 0.03), (-3, 2.6, 0.03), (-7, 3.6, 0.03)], [0.1, 0.25, 0.45], foam)]
    for o in S:
        k.tag(o, "spray")
    # giant waterfall at the canyon end, with mist
    fallm = k.mat_noise("falls", (0.8, 0.9, 0.95), (1.0, 1.0, 1.0), scale=0.3, rough=0.3, bump=0.3)
    W = [k.plane("waterfall", 34, 60, (3, 56, 30), fallm, rot=(90, 0, 0)),
         k.motes((3, 53, 3), (15, 3, 3), n=300, r=(0.15, 0.4), color=(0.9, 0.95, 1.0), strength=1.5, seed=5, name="falls_mist")]
    for o in W:
        k.tag(o, "waterfall")
    # mossy canyon walls and round canopies
    moss = k.mat_noise("moss_rock", (0.08, 0.22, 0.05), (0.34, 0.6, 0.17), scale=1.2, rough=0.9, bump=0.6)
    bark = k.mat("bark", (0.15, 0.1, 0.06), 0.9)
    leaf2 = k.mat_noise("canopy", (0.1, 0.32, 0.06), (0.3, 0.6, 0.12), scale=1.5, rough=0.8, bump=0.4)
    C = _agent3.rocks(k, (-24, 30, 0), (3, 26), 12, r=(5, 9), m=moss, seed=3, name="cliff_l", flat=1.6) + \
        _agent3.rocks(k, (30, 30, 0), (3, 26), 12, r=(5, 9), m=moss, seed=4, name="cliff_r", flat=1.6) + \
        _agent3.rocks(k, (3, 78, 0), (30, 3), 9, r=(10, 16), m=moss, seed=6, name="cliff_b", flat=2.6)
    for i, (x, y, z) in enumerate(((-22, 18, 0), (-20, 40, 0), (27, 30, 0), (25, 46, 0), (-9, 80, 22), (17, 82, 24))):
        C.extend(k.tree((x, y, z), h=20, trunk_r=0.8, canopy_r=6, bark=bark, leaf=leaf2, seed=i, name=f"tree{i}",
                        canopy_blobs=6, flat=0.9))
    for o in C:
        k.tag(o, "canyon")
    k.light("AREA", (-2, -1, 3), color=(1.0, 0.95, 0.85), energy=300, size=3, target=(0, 1.5, 1))
    k.camera(CAM, (0.4, 3.0, 0.9), lens=26)
    k.post(mist=(35, 90, (0.7, 0.88, 0.85), 0.25), bloom=0.5, bloom_threshold=0.95, vignette=0.2, saturation=1.2,
           contrast=6)
