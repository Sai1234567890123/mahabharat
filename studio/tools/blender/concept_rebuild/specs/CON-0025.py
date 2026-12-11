"""CON-0025 Sunset Yamuna Stone Causeway: low 35 mm rear follow shot along a narrow weathered sandstone walkway
cutting across mirror-still sunset water reflecting violet-gold clouds. 3D Lookdev."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sunset Yamuna Stone Causeway"
CHECKLIST = [
    dict(item="Narrow weathered stone causeway receding into sunset", src="description / assets", tags=["causeway"], min=0.08, where="bottom"),
    dict(item="Mirror-still Yamuna river plane reflecting sunset clouds", src="description / lighting", tags=["water"], min=0.14),
    dict(item="Walkers moving away along the causeway", src="description / animation", tags=["walkers"], min=0.02, where="center"),
    dict(item="Distant riverbank trees framing the sunset horizon", src="set", tags=["trees"], min=0.01),
    dict(item="Low gentle dolly 35 mm camera behind walkers", src="camera", cam=dict(lens_min=28, lens_max=42, z_max=1.6)),
    dict(item="Golden-hour sunset sky with violet-gold cloud reflections", src="lighting / palette", visual=True),
    dict(item="Warm nostalgic rural serenity", src="story / vfx", visual=True),
]
TARGET_CELL = (1, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build_calf(k, loc, m_body, m_spot, name="calf"):
    """Simple stylized calf silhouette walking beside Krishna on the causeway."""
    P = [
        k.sphere(name + "_torso", 0.22, (0, 0, 0.62), m_body, seg=14, scale=(0.85, 1.6, 0.95)),
        k.sphere(name + "_head", 0.14, (0, 0.40, 0.82), m_body, seg=12, scale=(0.85, 1.15, 0.95)),
        k.sphere(name + "_spot", 0.16, (0.06, -0.05, 0.65), m_spot, seg=10, scale=(0.8, 1.1, 0.85)),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}{sy}", 0.04, 0.56, (sx * 0.11, sy * 0.22, 0.0), m_body, seg=8, r2=0.03))
        P.append(k.box(name + f"_ear{sx}", (0.12, 0.05, 0.04), (sx * 0.13, 0.36, 0.88), m_spot, rot=(0, 15 * sx, 0)))
    c = k.join(P, name)
    c.location = loc
    return c


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = Vector((0.05, 1.0, 0.11)).normalized()
    k.world_sky(
        zenith=(0.14, 0.08, 0.24),
        horizon=(0.98, 0.52, 0.16),
        ground=(0.16, 0.10, 0.14),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.72, 0.32),
        sun_glow=8.0,
        glow_size=0.08,
    )
    k.sun(azimuth=183, elevation=6.5, color=(1.0, 0.62, 0.22), strength=5.0)

    # Mirror-still Yamuna river plane
    water_m = k.mat("yamuna_water", (0.03, 0.025, 0.05), rough=0.025, metal=0.08, spec=0.95)
    water = k.plane("yamuna_river", 400, 400, (0, 80, 0.0), water_m)
    k.tag(water, "water")

    # Narrow weathered sandstone causeway modular slabs
    stone = k.mat_noise("causeway_stone", (0.32, 0.22, 0.14), (0.48, 0.34, 0.22), scale=3.5, rough=0.82, bump=0.55)
    curb = k.mat_noise("causeway_curb", (0.22, 0.15, 0.10), (0.35, 0.24, 0.16), scale=4.0, rough=0.88, bump=0.6)
    cw_parts = [k.box("cw_base", (2.2, 70.0, 0.32), (0, 29.0, 0.08), curb)]
    for i in range(32):
        y = -4.0 + i * 2.0
        cw_parts.append(k.box(f"cw_slab{i}", (2.1, 1.92, 0.08), (0, y, 0.25), stone))
        for sx in (-1, 1):
            cw_parts.append(k.box(f"cw_edge{i}_{sx}", (0.22, 1.90, 0.14), (sx * 1.04, y, 0.26), curb))
    cw = k.join(cw_parts, "stone_causeway")
    k.tag(cw, "causeway")

    # Walkers: Krishna walking away (+Y) with calf beside him
    k.hero("krishna", (0.28, 3.6, 0.29), face=180, pose_name="stand", tag_name="walkers")
    calf = build_calf(k, (-0.34, 2.9, 0.29), k.mat("calf_cream", (0.85, 0.78, 0.68), 0.65),
                      k.mat("calf_brown", (0.38, 0.22, 0.12), 0.7))
    k.tag(calf, "walkers")

    # Distant riverbank trees & sunset cloud wisps
    bark = k.mat("bank_bark", (0.12, 0.08, 0.05), 0.9)
    leaf = k.mat("bank_leaf", (0.06, 0.07, 0.04), 0.85)
    for i, (tx, ty, th) in enumerate(((-14, 62, 9), (-6, 65, 11), (8, 66, 10), (16, 63, 8.5), (-24, 64, 9.5), (25, 65, 10))):
        tr, ca = k.tree((tx, ty, 0), h=th, trunk_r=0.45, canopy_r=4.2, bark=bark, leaf=leaf, seed=i + 25, name=f"bank_tree{i}")
        k.tag(tr, "trees"); k.tag(ca, "trees")
    k.tag(k.box("far_bank", (140, 8, 1.2), (0, 68, 0.4), curb), "trees")

    # Violet-gold sunset clouds high in the sky for water reflection
    cl_gold = k.glow_falloff("sunset_cl_gold", (1.0, 0.58, 0.22), 1.8, 1.5)
    cl_viol = k.glow_falloff("sunset_cl_viol", (0.45, 0.22, 0.55), 1.4, 1.6)
    for i, (x, y, z, sx, m) in enumerate(((-12, 95, 18, 22, cl_viol), (14, 100, 16, 20, cl_gold), (0, 110, 22, 28, cl_gold), (-26, 90, 24, 18, cl_viol))):
        c = k.sphere(f"sky_cloud{i}", 1.0, (x, y, z), m, seg=16, scale=(sx, 4.0, 2.8))
        c.visible_shadow = False

    k.light("AREA", (0.0, -3.5, 2.2), color=(0.45, 0.38, 0.7), energy=120, size=4.0, target=(0.2, 3.6, 1.1))
    k.camera((0.08, -2.2, 1.05), (0.0, 20.0, 1.2), lens=35)
    k.post(mist=(30, 140, (0.72, 0.42, 0.32), 0.25), bloom=0.65, bloom_threshold=0.9, vignette=0.3, saturation=1.15)
