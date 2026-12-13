"""CON-0218 Cosmic macro multiverse cosmology: star-veined ocean, luminous rose-gold lotus mandala, and Narayana silhouette."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Cosmic Ocean, Lotus Mandala & Multiverse"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Luminous star-veined Karanodaka cosmic ocean below", src="lighting_plan / style", tags=["ocean"], min=0.25, where="bottom"),
    dict(item="Giant glowing rose-gold sacred lotus mandala floating over ocean", src="style (lighting/vfx)", tags=["lotus"], min=0.06, where="center"),
    dict(item="Radiant cosmic Narayana deity silhouette rising above lotus", src="description / lighting_plan", tags=["deity"], min=0.02),
    dict(item="Spiral galaxy nebulae and golden astral stars in cosmic sky", src="style (vfx_elements)", tags=["galaxies"], min=0.04, where="upper_half"),
    dict(item="Extreme wide cosmic horizon vista framing", src="camera_plan / style", cam=dict(lens_max=28)),
    dict(item="Emissive rose-gold lotus core against deep cosmic sapphire ocean darkness", src="lighting_plan / style", visual=True),
    dict(item="Transcendental Puranic multiverse cosmology CGI aesthetic", src="style / palette", visual=True),
]
VISUAL = {5: "pass: glowing rose-gold lotus and golden deity against a deep sapphire starfield and reflective ocean", 6: "partial: lotus, mandala rings and colossal deity read as Puranic cosmology, but the three galaxies are flat glowing ovals rather than spiral nebulae and the deity is gold, not blue-skinned Narayana"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(218)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.008, 0.015, 0.065), horizon=(0.035, 0.04, 0.14), ground=(0.005, 0.008, 0.03),
                strength=0.75, stars=3.5, star_color=(0.95, 0.88, 0.72))

    # Luminous star-veined cosmic ocean
    ocean_m = k.mat_noise("cosmic_ocean", (0.01, 0.025, 0.09), (0.04, 0.12, 0.34), scale=0.35, rough=0.08, bump=0.25)
    k.tag(k.plane("karanodaka_ocean", 320, 320, (0, 60, 0), ocean_m), "ocean")

    # Luminous rose-gold sacred lotus mandala floating on cosmic ocean
    rose_m = k.emission("lotus_rose", (1.0, 0.55, 0.65), 2.4)
    gold_m = k.emission("lotus_gold", (1.0, 0.78, 0.30), 3.0)
    for ring_r, n_pet, z_off, tilt, m in ((4.2, 12, 0.35, 18, rose_m), (2.8, 10, 0.75, 32, gold_m)):
        for i in range(n_pet):
            a = 2 * math.pi * i / n_pet
            px, py = math.cos(a) * ring_r, 14.0 + math.sin(a) * ring_r
            pt = k.sphere(f"lpet_{n_pet}_{i}", ring_r * 0.42, (px, py, z_off), m, seg=12, scale=(1.5, 0.55, 0.25))
            pt.rotation_euler = (0, math.radians(-tilt), a)
            pt.visible_shadow = False
            k.tag(pt, "lotus")
    cam_pos = (0.0, -4.0, 2.2)
    # thin emissive mandala rings behind the deity (a face-on k.halo renders as a solid disc that swallowed him)
    ring_m = k.emission("lotus_ring", (1.0, 0.76, 0.38), 3.0)
    for i, rr in enumerate((3.6, 5.0, 6.4)):
        rg = k.torus(f"lotus_ring{i}", rr, 0.06, (0.0, 17.0, 5.0), ring_m, rot=(90, 0, 0), seg=96, minor=6)
        rg.visible_shadow = False
        k.tag(rg, "lotus")

    # Radiant cosmic Narayana deity silhouette emerging above lotus
    gold_sil = k.mat("narayana_gold", (0.85, 0.62, 0.18), rough=0.25, metal=0.85, emit=(1.0, 0.72, 0.25), emit_strength=1.4)
    deity = k.hero("krishna", (0.0, 14.0, 1.0), face=0, pose_name="levitate", scale=4.0, tag_name="deity", silhouette=gold_sil)
    deity.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Spiral galaxy nebulae & multiverse orbs in upper sky
    gal_specs = [((-9.5, 24.0, 10.0), 3.6, (0.65, 0.42, 1.0)), ((10.5, 26.0, 10.5), 4.2, (1.0, 0.62, 0.38)), ((0.0, 32.0, 13.5), 5.0, (0.48, 0.78, 1.0))]
    for i, (gc, gr, col) in enumerate(gal_specs):
        gd = k.disc(f"galaxy_{i}", gr, gc, k.glow_falloff(f"gal_m_{i}", col, 6.0, 1.5), rot=(68, rnd.uniform(-20, 20), 0))
        gt = k.torus(f"gal_ring_{i}", gr * 0.72, gr * 0.04, gc, k.glow_falloff(f"gal_rm_{i}", col, 8.0, 1.2), rot=(68, rnd.uniform(-20, 20), 0), seg=48, minor=6)
        gd.visible_shadow = gt.visible_shadow = False
        k.tag(gd, "galaxies"); k.tag(gt, "galaxies")
    k.tag(k.motes((0, 18, 9), (18, 10, 7), n=220, r=(0.03, 0.08), color=(1.0, 0.85, 0.45), strength=10.0, seed=18), "galaxies")

    k.light("AREA", (0.0, 6.0, 16.0), color=(1.0, 0.75, 0.35), energy=9500, size=8.0, target=(0, 14, 3))
    k.light("AREA", (0.0, 2.0, 6.0), color=(0.35, 0.55, 1.0), energy=800, size=6.0, target=(0, 14, 3))

    k.camera(cam_pos, (0.0, 14.0, 5.0), lens=22)
    k.post(mist=(18, 95, (0.04, 0.06, 0.18), 0.45), bloom=0.5, bloom_threshold=0.85, contrast=10, vignette=0.35)
