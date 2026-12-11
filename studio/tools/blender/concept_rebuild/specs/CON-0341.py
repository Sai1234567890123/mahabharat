"""CON-0341 Moody crimson-lit Hastinapura Sabha / Duryodhana hall: eye-level symmetrical one-point perspective
looking down a dark charcoal colonnaded aisle with red overhead canopy drapes toward a blinding crimson-blush
backlit archway and a lone dark silhouette figure."""
import math

TITLE = "Hastinapura Sabha: dark charcoal hall, crimson overhead canopy & backlit silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical charcoal stone pillared hall and central raised walkway", src="description / assets", tags=["hall"], min=0.35),
    dict(item="Crimson overhead canopy drapes hanging along the nave", src="description / palette", tags=["canopy"], min=0.04, where="upper_half"),
    dict(item="Bright crimson-blush backlit archway at the far focal point", src="lighting / description", tags=["arch_glow"], min=0.04, where="center"),
    dict(item="Backlit central figure standing in silhouette before the archway", src="description", tags=["silhouette"], min=0.006, where="center"),
    dict(item="Eye-level symmetrical one-point hall perspective", src="camera", cam=dict(lens_max=34, z_min=1.2, z_max=2.4, pitch_min=-5, pitch_max=6)),
    dict(item="High-contrast crimson rim lighting and red atmospheric mist against obsidian stone shadows", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.015, 0.005, 0.008), horizon=(0.08, 0.015, 0.02), ground=(0.01, 0.005, 0.005), strength=0.5)

    charcoal = k.mat_noise("sabha_charcoal", (0.04, 0.04, 0.045), (0.10, 0.09, 0.10), scale=2.0, rough=0.75, bump=0.45)
    obsidian = k.mat_noise("sabha_obs", (0.018, 0.016, 0.02), (0.05, 0.045, 0.05), scale=1.5, rough=0.55, bump=0.35)
    crimson_cloth = k.mat("sabha_crimson", (0.55, 0.03, 0.04), rough=0.72)

    # Symmetrical charcoal pillared hall + central raised walkway
    for o in k.hall(length=40, width=13, h=8.5, spacing=5, m=charcoal, wall_m=obsidian, arches=True, back_wall=False, roof=True):
        k.tag(o, "hall")
    floor = k.plane("sabha_floor", 30.0, 56.0, (0.0, 18.0, 0.0), obsidian)
    walkway = k.box("walkway", (4.2, 48.0, 0.25), (0.0, 18.0, 0.125), charcoal)
    k.tag(floor, "hall")
    k.tag(walkway, "hall")

    # Overhead crimson canopy drapes / banners along the nave
    for i in range(6):
        y = 3.0 + i * 5.2
        for sx in (-1, 1):
            dr = A.drape(k, f"canopy{sx}_{i}", 2.2, 2.8, (sx * 4.5, y, 5.8), 90 * sx, crimson_cloth, folds=4, depth=0.12)
            k.tag(dr, "canopy")
        swag = k.box(f"swag{i}", (8.6, 0.9, 0.22), (0.0, y, 8.2), crimson_cloth, rot=(8, 0, 0))
        k.tag(swag, "canopy")

    # Bright crimson-blush backlit archway at far end
    arch_bg = k.plane("arch_backdrop", 10.5, 11.5, (0.0, 38.5, 5.5),
                      A.gradient_emit("crimson_blush", (0.98, 0.42, 0.44), (0.45, 0.02, 0.04), 3.8,
                                      axis="Y", lo=-5.0, hi=5.0, noise=1.2, noise_scale=0.3),
                      rot=(90, 0, 0))
    end_arch = k.arch((-5.0, 36.5, 0.0), (5.0, 36.5, 0.0), 10.5, 1.1, obsidian, name="end_arch", pointed=1.0)
    k.tag(arch_bg, "arch_glow")
    k.tag(end_arch, "hall")

    # Backlit central silhouette figure standing on the aisle
    karna = k.hero("karna", (0.0, 24.0, 0.25), 0, "stand", tag_name="silhouette",
                   silhouette=k.silhouette_mat("dury_sil", (0.01, 0.004, 0.005)))
    A.slim(karna, 1)

    # Crimson rim lights & cool charcoal fill so pillars read cleanly
    k.light("AREA", (0.0, 35.0, 5.0), (1.0, 0.14, 0.16), 9000, 5.0, target=(0.0, 12.0, 1.8))
    k.light("SPOT", (0.0, 32.0, 3.5), (1.0, 0.45, 0.48), 5500, 1.5, target=(0.0, 24.0, 1.2), spot=42.0)
    k.light("AREA", (0.0, -2.0, 6.5), (0.28, 0.22, 0.25), 450, 6.0, target=(0.0, 10.0, 1.5))

    k.camera((0.0, -5.0, 1.7), (0.0, 30.0, 2.2), lens=26)
    k.post(mist=(8, 42, (0.36, 0.03, 0.04), 0.55), bloom=0.65, contrast=12, saturation=1.15, vignette=0.35)
