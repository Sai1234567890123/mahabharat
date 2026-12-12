"""CON-0345 Young Krishna leaf-surfing the Yamuna (feature-CG look): low side-tracking 16:9 shot near the water as the
boy Krishna, crouched on a curved green leaf, bursts out from under a dark mossy rock arch into midday sun, throwing a
crisp white spray wake across the turquoise river; mossy canyon walls, round tree canopies and a misty waterfall behind."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Boy Krishna leaf-surfing out of the mossy arch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young Krishna crouched in a carving balance pose", src="story_purpose / animation", tags=["krishna"], min=0.01),
    dict(item="Curved green leaf board under him", src="description / required_assets", tags=["leaf"], min=0.004),
    dict(item="Turquoise river surface", src="palette / description", tags=["river"], min=0.15),
    dict(item="Crisp white spray wake", src="vfx", tags=["spray"], min=0.004),
    dict(item="Dark mossy arch / tunnel he bursts out of", src="description / lighting", tags=["arch"], min=0.04),
    dict(item="Misty waterfall and mossy canyon behind", src="vfx / atmosphere", tags=["waterfall", "canyon"], min=0.02),
    dict(item="Low-angle side tracking near the water surface", src="camera_plan", cam=dict(z_max=1.4)),
    dict(item="Midday sun through canopy, dark arch contrast; moss/turquoise/foam/cream palette", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: bright midday sun, a deep-shadow tunnel inside the mossy arch and moss green / turquoise / foam white / cream-gold palette read; no canopy dapple on the water, the waterfall is a flat pale panel without a misty rim glow, and the toon arch is lumpy blobs rather than sculpted mossy rock"}


def build(k):
    import _agent5 as _agent3   # local copies of rocks / no_hero_subsurf
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.25, 0.55, 0.85), horizon=(0.75, 0.9, 0.9), ground=(0.1, 0.25, 0.15), strength=1.0)
    k.sun(azimuth=160, elevation=60, color=(1.0, 0.95, 0.82), strength=5.0, angle=2)
    river = k.mat_noise("turquoise", (0.0, 0.25, 0.27), (0.05, 0.52, 0.5), scale=0.6, rough=0.04, bump=0.15, detail=4)
    k.tag(k.plane("river", 300, 300, (0, 60, 0), river), "river")
    moss = k.mat_noise("moss_rock", (0.06, 0.2, 0.04), (0.3, 0.58, 0.15), scale=1.2, rough=0.9, bump=0.6)
    # mossy rock arch over the river, just behind and left of the rider: displaced boulders along a ragged arc
    A = []
    for i in range(15):
        t = math.pi * i / 14
        rr = 1.5 + 0.4 * math.sin(i * 1.7)
        o = k.sphere(f"arch_rock{i}", rr, (-5.0 + 4.2 * math.cos(t), 8 + 0.3 * math.sin(i * 2.3), 6.6 * math.sin(t) + 0.3), moss,
                     seg=12, scale=(1.1, 1.3, 0.9))
        k.displace(o, rr * 0.3, rr * 0.8, 20 + i)
        A.append(o)
    # shadowed tunnel interior seen through the arch: dark moss walls receding
    dk = k.mat_noise("tunnel_moss", (0.005, 0.02, 0.008), (0.02, 0.06, 0.02), scale=1.5, rough=0.9, bump=0.4)
    A.append(k.plane("tunnel_back", 8, 8, (-5.0, 16, 3.5), dk, rot=(90, 0, 0)))
    A.append(k.plane("tunnel_roof", 8, 9, (-5.0, 12, 6.8), dk))
    for sx in (-1, 1):
        A.append(k.plane(f"tunnel_wall{sx}", 9, 8, (-5.0 + sx * 3.9, 12, 3.5), dk, rot=(90, 0, 90)))
    for o in A:
        k.tag(o, "arch")
    # curved leaf board, carving toward +X
    leafm = k.mat_noise("leaf", (0.12, 0.38, 0.06), (0.35, 0.62, 0.14), scale=5, rough=0.45, bump=0.2)
    L = [k.sphere("leaf_blade", 1.0, (0, 0, 0.1), leafm, seg=24, scale=(1.15, 0.5, 0.06)),
         k.cyl("leaf_rib", 0.025, 2.2, (-1.1, 0, 0.16), k.mat("rib", (0.5, 0.65, 0.2), 0.5), seg=6, rot=(0, 90, 0)),
         k.sphere("leaf_tip", 0.28, (1.2, 0, 0.28), leafm, seg=12, scale=(1.2, 0.4, 0.15))]
    leaf = k.join(L, "leaf")
    leaf.location = (0.5, 2.0, 0.03)
    leaf.rotation_euler = (math.radians(-12), 0, 0)
    k.tag(leaf, "leaf")
    kr = k.hero("krishna", (0.5, 2.0, 0.16), face=80, pose_name="braced", scale=0.75)
    import bpy
    from moves import arm
    kr.move("torso", (0, 0, -0.25))
    arm(kr, "L", (0.85, 0.1, -0.5), (0.9, -0.1, 0.1), (0.9, -0.2, 0.2))
    arm(kr, "R", (0.85, -0.1, -0.4), (0.9, 0.1, -0.1), (0.9, 0.2, 0.0))
    kr.key_all(bpy.context.scene.frame_current)
    _agent3.no_hero_subsurf()
    foam = k.mat("foam", (0.95, 0.98, 1.0), 0.3)
    S = [k.motes((-1.1, 2.0, 0.2), (0.9, 0.6, 0.25), n=280, r=(0.006, 0.02), color=(0.95, 0.98, 1.0), strength=2.0, seed=2,
                 name="spray"),
         k.ribbon("wake_l", [(-0.5, 1.6, 0.03), (-3, 1.0, 0.03), (-7, 0.6, 0.03)], [0.12, 0.3, 0.5], foam),
         k.ribbon("wake_r", [(-0.5, 2.4, 0.03), (-3, 3.0, 0.03), (-7, 3.8, 0.03)], [0.12, 0.3, 0.5], foam)]
    for o in S:
        k.tag(o, "spray")
    fallm = k.mat_noise("falls", (0.8, 0.9, 0.95), (1.0, 1.0, 1.0), scale=0.3, rough=0.3, bump=0.3)
    W = [k.plane("waterfall", 22, 50, (12, 60, 25), fallm, rot=(90, 0, 0)),
         k.motes((12, 57, 3), (11, 3, 3), n=250, r=(0.2, 0.5), color=(0.9, 0.95, 1.0), strength=1.5, seed=5, name="falls_mist")]
    for o in W:
        k.tag(o, "waterfall")
    bark = k.mat("bark", (0.15, 0.1, 0.06), 0.9)
    leaf2 = k.mat_noise("canopy", (0.1, 0.32, 0.06), (0.3, 0.6, 0.12), scale=1.5, rough=0.8, bump=0.4)
    C = _agent3.rocks(k, (-14, 40, 0), (12, 14), 10, r=(5, 9), m=moss, seed=3, name="cliff_l", flat=1.8) + \
        _agent3.rocks(k, (34, 45, 0), (4, 14), 6, r=(6, 10), m=moss, seed=4, name="cliff_r", flat=1.8) + \
        _agent3.rocks(k, (8, 78, 0), (30, 3), 8, r=(10, 16), m=moss, seed=6, name="cliff_b", flat=2.6)
    for i, (x, y, z) in enumerate(((-6, 14, 7), (6, 26, 0), (-18, 34, 10), (26, 40, 10), (-2, 76, 24), (24, 80, 26))):
        C.extend(k.tree((x, y, z), h=14, trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf2, seed=i, name=f"tree{i}",
                        canopy_blobs=6, flat=0.9))
    for o in C:
        k.tag(o, "canyon")
    k.light("AREA", (2, -2, 3), color=(1.0, 0.95, 0.85), energy=250, size=3, target=(0.5, 2, 0.8))
    k.camera((0.6, -2.2, 0.6), (-1.2, 6.0, 1.9), lens=24)
    k.post(mist=(30, 90, (0.7, 0.88, 0.85), 0.25), bloom=0.5, bloom_threshold=0.95, vignette=0.2, saturation=1.2, contrast=6)
