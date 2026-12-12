"""CON-0044 Gopuram Corridor Earthquake Flight: dynamic banked camera chase weaving between towering carved sandstone
shikharas while uprooted stones hover under thunderclouds. 3D Lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gopuram Corridor Earthquake Flight"
CHECKLIST = [
    dict(item="Corridor of towering carved sandstone shikharas with bronze crowns", src="description / assets", tags=["shikharas"], min=0.20),
    dict(item="Flying warrior gripping golden Gada weaving down the corridor", src="description / animation", tags=["flyer"], min=0.02, where="center"),
    dict(item="Hovering uprooted rocks and debris streaming mid-air", src="description / assets", tags=["debris"], min=0.015),
    dict(item="Stormy overcast thunderclouds overhead", src="description", tags=["clouds"], min=0.06, where="top"),
    dict(item="Dynamic banked chase camera", src="camera", cam=dict(lens_max=34)),
    dict(item="Overcast slate key with bronze crown speculars", src="lighting", visual=True),
    dict(item="Tectonic upheaval and exhilarating aerial speed", src="story / vfx", visual=True),
]
TARGET_CELL = (3, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def aerial_gada_bank(h):
    """Banked horizontal forward flight gripping golden Gada."""
    import moves
    h.turn("torso", "X", 74)
    h.turn("torso", "Y", -14, keep=True)
    h.turn("head", "X", -56)
    moves.arm(h, "R", (0.25, -0.35, -0.85), (0.15, -0.55, -0.75), (0.1, -0.6, -0.7))
    moves.arm(h, "L", (0.45, -0.25, -0.75), (0.35, -0.45, -0.65), (0.3, -0.5, -0.6))
    h.fingers("R", 80); h.fingers("L", 25)


def build(k):
    k.POSES["aerial_gada_bank"] = aerial_gada_bank
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.08, 0.12), horizon=(0.24, 0.28, 0.34), ground=(0.05, 0.06, 0.07), strength=0.85)
    k.sun(azimuth=155, elevation=28, color=(0.75, 0.82, 0.94), strength=2.4)
    k.ground(c1=(0.06, 0.065, 0.06), c2=(0.11, 0.11, 0.10), scale=0.6)

    # Corridor of towering carved sandstone shikharas & bronze crowns
    sand = k.mat_noise("gopuram_sand", (0.24, 0.18, 0.12), (0.38, 0.28, 0.20), scale=3.0, rough=0.78, bump=0.6)
    bronze = k.mat("kalasha_bronze", (0.85, 0.62, 0.24), rough=0.22, metal=0.92)
    for row, y in enumerate((5.5, 12.0, 19.5, 28.0)):
        for sx in (-1, 1):
            x = sx * (5.8 + row * 0.4)
            sp = k.spire((x, y, 0.0), h=16.0 + (row % 2) * 2.5, r=2.6, m=sand, tiers=9, name=f"shikhara_{row}_{sx}")
            cap = k.sphere(f"kalasha_{row}_{sx}", 0.55, (x, y, 16.0 + (row % 2) * 2.5), bronze, seg=12, scale=(1.0, 1.0, 1.6))
            k.tag(sp, "shikharas"); k.tag(cap, "shikharas")

    # Flying hero gripping golden Gada weaving between the towers
    k.hero("karna", (0.2, 2.2, 9.2), face=180, pose_name="aerial_gada_bank", tag_name="flyer")
    gada = k.join([
        k.cyl("gada_sh", 0.032, 1.05, (-0.15, 2.15, 8.95), bronze, seg=10, rot=(82, 0, 0)),
        k.sphere("gada_hd", 0.16, (-0.15, 3.18, 8.82), bronze, seg=14, scale=(1.0, 1.25, 1.0)),
    ], "flyer_gada")
    k.tag(gada, "flyer")

    # Hovering uprooted rocks & tectonic debris streaming mid-air
    rock_m = k.mat_noise("debris_rock", (0.14, 0.12, 0.10), (0.26, 0.22, 0.18), scale=4.0, rough=0.9, bump=0.7)
    rnd = random.Random(44)
    deb = []
    for i in range(28):
        px = rnd.choice((-1, 1)) * rnd.uniform(1.8, 5.5)
        py = rnd.uniform(1.5, 22.0)
        pz = rnd.uniform(4.5, 14.5)
        s = k.sphere(f"debris{i}", rnd.uniform(0.25, 0.72), (px, py, pz), rock_m, seg=8,
                     scale=(rnd.uniform(0.7, 1.4), rnd.uniform(0.7, 1.3), rnd.uniform(0.6, 1.2)))
        deb.append(s)
    k.tag(k.join(deb, "uprooted_debris"), "debris")

    # Overcast thunderclouds overhead
    cl_m = k.mat_noise("thunder_cloud", (0.05, 0.06, 0.08), (0.12, 0.14, 0.18), scale=0.3, rough=1.0, bump=0.4)
    for i, (cx, cy, cz, sx) in enumerate(((-8, 22, 21, 9), (8, 24, 22, 10), (0, 30, 24, 14))):
        c = k.sphere(f"th_cl{i}", 1.0, (cx, cy, cz), cl_m, seg=14, scale=(sx, 5.0, 3.2))
        k.displace(c, 1.5, 3.0, seed=44 + i)
        c.visible_shadow = False
        k.tag(c, "clouds")

    k.light("AREA", (-4.0, -2.0, 14.0), color=(0.65, 0.76, 0.94), energy=900, size=5.0, target=(0.0, 6.0, 9.5))
    k.camera((1.5, -3.8, 10.0), (0.0, 18.0, 8.8), lens=26, roll=-14)
    k.post(mist=(12, 65, (0.26, 0.30, 0.36), 0.45), bloom=0.45, bloom_threshold=0.9, vignette=0.35, contrast=10)
