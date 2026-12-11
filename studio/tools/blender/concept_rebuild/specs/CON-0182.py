"""CON-0182 Extreme wide cosmic scale: two suspended deities silhouetted inside a blinding triangular cosmic light-beam."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Cosmic Light-Beam Pillar & Two Suspended Deities"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blinding triangular cosmic light-beam piercing dark starfields", src="description / lighting", tags=["beam"], min=0.08, where="center"),
    dict(item="Two suspended deities silhouetted inside the radiant beam", src="description / animation", tags=["deities"], min=0.02),
    dict(item="Swirling cosmic nebula cloud banks flanking the void", src="description / palette", tags=["nebula"], min=0.08),
    dict(item="Magenta and gold cosmic stardust specks", src="lighting / palette", tags=["stardust"], min=0.001),
    dict(item="Extreme wide symmetrical cosmic framing", src="camera", cam=dict(lens_max=28)),
    dict(item="Blinding white-violet shaft backlighting deities into sharp silver-blue rim silhouettes", src="lighting", visual=True),
    dict(item="High-contrast Puranic cosmic aesthetic with deep obsidian-navy space", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(21)
    k.render_setup(samples=20, style="3d", exposure=-0.05)
    k.world_sky(zenith=(0.006, 0.008, 0.025), horizon=(0.015, 0.014, 0.042), ground=(0.004, 0.004, 0.015),
                strength=0.75, stars=3.0, star_color=(0.88, 0.92, 1.0))

    # Blinding triangular cosmic light-beam (apex below, flaring wide upward)
    core_m = k.emission("beam_core", (0.94, 0.94, 1.0), 16.0)
    halo_m = k.glow_falloff("beam_halo", (0.58, 0.65, 1.0), 9.0, 1.6)
    tri_core = k.ribbon("beam_tri_core", [(0, 19.0, -9.0), (0, 19.0, 2.5), (0, 19.0, 16.0)], [0.4, 5.8, 12.5], core_m, up=(0, -1, 0))
    tri_glow = k.ribbon("beam_tri_glow", [(0, 19.5, -10.0), (0, 19.5, 2.5), (0, 19.5, 17.0)], [1.2, 10.0, 20.0], halo_m, up=(0, -1, 0))
    for o in (tri_core, tri_glow):
        o.visible_shadow = False
        k.tag(o, "beam")
    for r in k.light_rays((0, 18.5, -7.0), (0, 18.5, 14.0), n=10, length=26, spread=16, width=(0.4, 1.6),
                          color=(0.75, 0.82, 1.0), strength=4.5, seed=4, name="beam_rays"):
        k.tag(r, "beam")

    # Swirling dark slate-charcoal & violet-magenta nebula cloud banks flanking left and right
    neb_m = k.mat_noise("nebula_dark", (0.015, 0.015, 0.028), (0.08, 0.04, 0.14), scale=1.4, rough=0.95, bump=0.4)
    neb_rim = k.glow_falloff("nebula_rim", (0.42, 0.18, 0.55), 3.0, 2.2)
    for side in (-1, 1):
        for i in range(9):
            cx = side * rnd.uniform(6.5, 18.0)
            cy = rnd.uniform(11.0, 22.0)
            cz = rnd.uniform(-6.0, 11.0)
            rr = rnd.uniform(2.8, 5.2)
            c = k.sphere(f"neb_{side}_{i}", rr, (cx, cy, cz), neb_m, seg=14, scale=(1.5, 0.8, 0.9))
            k.displace(c, rr * 0.25, rr * 0.7, i + (10 if side > 0 else 0))
            k.tag(c, "nebula")
            g = k.sphere(f"nebg_{side}_{i}", rr * 1.12, (cx * 0.9, cy + 0.5, cz), neb_rim, seg=12, scale=(1.4, 0.6, 0.85))
            k.tag(g, "nebula")

    # Two suspended deities silhouetted inside the central beam
    sil = k.silhouette_mat("deity_sil", (0.015, 0.015, 0.03))
    d1 = k.hero("krishna", (-1.5, 13.8, 1.6), face=18, pose_name="levitate", scale=1.55, tag_name="deities", silhouette=sil)
    d1.rig.rotation_euler.rotate_axis("Y", math.radians(-16))
    d1.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Second tumbling deity silhouette (sculpted stylized figure)
    d2_parts = [
        k.cyl("d2_robe", 0.35, 1.35, (0, 0, 0), sil, seg=12, r2=0.22),
        k.sphere("d2_chest", 0.32, (0, 0, 1.45), sil, seg=12, scale=(1.1, 0.7, 1.1)),
        k.sphere("d2_head", 0.18, (0, 0, 1.95), sil, seg=12),
        k.cyl("d2_crown", 0.16, 0.38, (0, 0, 2.08), sil, seg=10, r2=0.05),
        k.cyl("d2_armL", 0.08, 0.85, (-0.42, 0, 1.5), sil, seg=8, rot=(25, 55, 0)),
        k.cyl("d2_armR", 0.08, 0.85, (0.42, 0, 1.5), sil, seg=8, rot=(-20, -60, 0)),
    ]
    d2 = k.join(d2_parts, "deity2")
    d2.location = (1.6, 14.2, 4.6)
    d2.scale = (1.45, 1.45, 1.45)
    d2.rotation_euler = (math.radians(22), math.radians(38), math.radians(-15))
    k.tag(d2, "deities")

    # Stardust specks (magenta & gold)
    st1 = k.motes((0, 12.0, 2.5), (14, 6, 8), n=220, r=(0.025, 0.065), color=(0.95, 0.72, 0.28), strength=10.0, seed=1, name="stardust_g")
    st2 = k.motes((0, 12.0, 2.5), (15, 6, 8), n=180, r=(0.025, 0.06), color=(0.85, 0.32, 0.85), strength=9.0, seed=2, name="stardust_m")
    k.tag(st1, "stardust")
    k.tag(st2, "stardust")

    # Intense central white-violet backlight creating silver-blue rim on silhouettes
    k.light("AREA", (0.0, 17.5, 3.5), color=(0.78, 0.86, 1.0), energy=14000, size=6.0, target=(0.0, 14.0, 3.0))
    k.light("POINT", (0.0, 13.5, 3.0), color=(0.65, 0.75, 1.0), energy=120, size=1.0)

    k.camera((0.0, -14.0, 2.0), (0.0, 15.0, 2.5), lens=24)
    k.post(mist=(18, 80, (0.04, 0.03, 0.09), 0.35), bloom=0.85, bloom_threshold=0.75, contrast=14, vignette=0.45)
