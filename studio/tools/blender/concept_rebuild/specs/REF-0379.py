"""REF-0379 Kurukshetra concept-art mood key (9:16 vertical painterly/illustrated plate): lone warrior silhouette
viewed from behind standing in smoky dark Kurukshetra dust facing a colossal glowing amber Surya/wheel temple relief
shrouded in warm volumetric fog."""
import math

TITLE = "Kurukshetra elegy: warrior silhouette facing monumental amber sun-wheel relief"
TARGET_CELL = (3, 5)
CHECKLIST = [
    dict(item="Lone warrior standing in rear silhouette facing the monumental relief", src="middle_beats / shot_scale", tags=["warrior"], min=0.04, where="center"),
    dict(item="Colossal carved amber Surya/wheel temple relief towering behind", src="middle_beats / lighting", tags=["amber_relief"], min=0.22),
    dict(item="Smoky dark Kurukshetra earth and broken chariot wheel rubble", src="atmosphere / blender_tasks", tags=["dust_ground"], min=0.16, where="bottom"),
    dict(item="Glowing amber volumetric fog halo illuminating the relief center", src="lighting / vfx_elements", tags=["halo_glow"], min=0.06),
    dict(item="Low-angle heroic rear silhouette framing", src="camera_angle", cam=dict(lens_max=34, z_max=1.8, pitch_min=2)),
    dict(item="Warm burnt-amber volumetric fog backlighting against smoky sepia dust and dark charcoal silhouette", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.025, 0.02), horizon=(0.45, 0.22, 0.08), ground=(0.04, 0.025, 0.015), strength=0.7)
    k.sun(azimuth=180, elevation=18, color=(1.0, 0.58, 0.18), strength=3.8)

    # Smoky dark Kurukshetra ground + broken wheel rubble
    mud = k.mat_noise("smoky_dust", (0.04, 0.03, 0.025), (0.14, 0.09, 0.05), scale=1.4, rough=0.92, bump=0.55)
    gnd = k.plane("dust_ground", 90.0, 90.0, (0.0, 14.0, 0.0), mud)
    broken_wh = k.wheel((-1.3, 3.2, 0.35), r=0.75, spokes=10, m=mud, face=45, name="rubble_wheel")
    broken_wh.rotation_euler = (math.radians(65), math.radians(20), math.radians(30))
    k.tag(gnd, "dust_ground")
    k.tag(broken_wh, "dust_ground")

    # Colossal carved amber Surya/wheel temple relief at y = 11.5
    amber_stone = k.mat_noise("amber_relief_m", (0.28, 0.14, 0.06), (0.58, 0.32, 0.12), scale=1.2, rough=0.78, bump=0.55)
    rel_parts = [
        k.box("relief_wall", (11.0, 1.4, 13.0), (0.0, 12.2, 6.5), amber_stone),
        k.torus("rel_ring1", 3.8, 0.35, (0.0, 11.4, 5.2), amber_stone, rot=(90, 0, 0), seg=48, minor=10),
        k.torus("rel_ring2", 2.4, 0.25, (0.0, 11.3, 5.2), amber_stone, rot=(90, 0, 0), seg=40, minor=8),
    ]
    for si in range(12):
        ang = 2 * math.pi * si / 12
        rel_parts.append(k.cyl(f"rel_sp{si}", 0.14, 3.5, (math.cos(ang) * 0.4, 11.3, 5.2 + math.sin(ang) * 0.4),
                               amber_stone, seg=8, rot=(0, 90 - math.degrees(ang), 0)))
    relief = k.join(rel_parts, "amber_relief")
    k.tag(relief, "amber_relief")

    # Glowing amber fog halo behind the relief core
    halo = k.halo((0.0, 10.6, 5.2), 3.2, (1.0, 0.62, 0.18), 10.0, face_to=(0.0, -5.8, 1.35), rings=1, rays=12, name="relief_halo")
    dust_b = A.blobs(k, "fog_drifts", (0.0, 7.5, 0.9), (3.5, 2.5, 0.7), 10, (0.8, 1.6),
                     k.mat("amber_fog", (0.48, 0.24, 0.09), 0.95), seed=79)
    k.tag(halo, "halo_glow")
    k.tag(dust_b, "dust_ground")

    # Lone warrior silhouette seen from behind
    war_sil = k.silhouette_mat("war_charcoal", (0.015, 0.012, 0.012))
    ka = k.hero("karna", (0.0, 1.2, 0.0), 180, "stand", tag_name="warrior", silhouette=war_sil)
    A.slim(ka, 1)

    k.light("AREA", (0.0, 9.5, 5.5), (1.0, 0.58, 0.16), 5500, 5.0, target=(0.0, 2.0, 1.5))
    k.camera((0.0, -5.8, 1.35), (0.0, 8.0, 2.8), lens=28)
    k.post(mist=(8, 38, (0.45, 0.22, 0.08), 0.48), kuwahara=5, bloom=0.60, contrast=10, saturation=1.15, vignette=0.32)
