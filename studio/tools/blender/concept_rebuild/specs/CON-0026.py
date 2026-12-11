"""CON-0026 Curse Crack Propagation on Stone: steep 60-degree overhead shot as dark spiderwebbing shadow fissures
race across pale sandstone tiles beneath standing feet. 3D Lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Curse Crack Propagation on Stone"
CHECKLIST = [
    dict(item="Pale sandstone floor tiles across the causeway/plaza", src="description / assets", tags=["tiles"], min=0.25),
    dict(item="Dark spiderwebbing shadow fissures racing across the stone", src="description / assets", tags=["cracks"], min=0.03, where="center"),
    dict(item="Standing figure caught as fissures spread under feet", src="description", tags=["hero"], min=0.025, where="center"),
    dict(item="Subtle dark dusty curse wisps rising from fissures", src="lighting / vfx", tags=["wisps"], min=0.004),
    dict(item="Steep 60-degree overhead danger-reveal camera", src="camera", cam=dict(lens_min=22, lens_max=38, pitch_max=-45)),
    dict(item="Warm sunset sandstone vs creeping black-violet shadow curse", src="lighting / palette", visual=True),
    dict(item="Sudden eerie dread shattering serenity", src="story / vfx", visual=True),
]
TARGET_CELL = (4, 6)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(
        zenith=(0.14, 0.10, 0.20),
        horizon=(0.82, 0.46, 0.22),
        ground=(0.12, 0.08, 0.06),
        strength=0.9,
    )
    k.sun(azimuth=160, elevation=14, color=(1.0, 0.65, 0.30), strength=4.2)

    # Dark river edges framing the tiled sandstone walkway
    water_m = k.mat("dark_water", (0.025, 0.025, 0.045), rough=0.06, spec=0.9)
    k.tag(k.plane("river_floor", 200, 200, (0, 0, 0.0), water_m), "water")

    # Tiled pale golden sandstone deck (warm tan/ochre, avoiding white void)
    sand_a = k.mat_noise("sand_tile_a", (0.42, 0.31, 0.20), (0.56, 0.42, 0.28), scale=4.0, rough=0.78, bump=0.5)
    sand_b = k.mat_noise("sand_tile_b", (0.36, 0.26, 0.17), (0.49, 0.37, 0.24), scale=4.5, rough=0.82, bump=0.55)
    tiles = []
    rnd = random.Random(26)
    for ix in range(-4, 5):
        for iy in range(-5, 7):
            m = sand_a if (ix + iy) % 2 == 0 else sand_b
            tiles.append(k.box(f"tile_{ix}_{iy}", (0.94, 0.94, 0.26), (ix * 1.0, iy * 1.0, 0.13 + rnd.uniform(-0.005, 0.005)), m))
    deck = k.join(tiles, "sandstone_tiles")
    k.tag(deck, "tiles")

    # Dark spiderwebbing shadow fissures racing across the tiles under feet
    fissure_m = k.mat("curse_crack", (0.006, 0.004, 0.010), rough=0.95, spec=0.05)
    rim_m = k.mat("curse_stain", (0.03, 0.018, 0.035), rough=0.92, spec=0.1)
    cracks_main = a1.crack_web(k, (0.0, 0.2, 0.272), r=5.2, rays=11, segs=9, m=fissure_m, seed=26, name="curse_cracks")
    cracks_outer = a1.crack_web(k, (0.0, 0.2, 0.267), r=5.4, rays=11, segs=9, m=rim_m, seed=26, name="curse_stain")
    k.tag(cracks_main, "cracks")
    k.tag(cracks_outer, "cracks")

    # Standing hero startled as cracks spread under feet
    k.hero("krishna", (0.0, 0.65, 0.26), face=180, pose_name="stand", tag_name="hero")

    # Subtle dusty curse wisps rising from the fissures
    wisp_m = k.glow_falloff("curse_wisp_m", (0.14, 0.08, 0.18), 0.85, 1.8)
    for i, (wx, wy, sx) in enumerate(((-1.2, -0.4, 1.3), (1.1, 0.1, 1.4), (-0.4, 1.6, 1.5), (0.8, -1.2, 1.2))):
        w = k.sphere(f"curse_wisp{i}", 1.0, (wx, wy, 0.42), wisp_m, seg=14, scale=(sx, 0.7, 0.28))
        w.visible_shadow = False
        k.tag(w, "wisps")

    k.light("AREA", (0.0, -3.5, 4.5), color=(0.5, 0.48, 0.75), energy=220, size=4.0, target=(0.0, 0.4, 0.3))
    # Steep ~60 degree overhead camera looking down at tiles & standing feet
    k.camera((0.0, -3.2, 6.2), (0.0, 0.4, 0.26), lens=28)
    k.post(mist=(10, 60, (0.28, 0.18, 0.16), 0.2), bloom=0.4, vignette=0.4, contrast=12, saturation=1.05)
