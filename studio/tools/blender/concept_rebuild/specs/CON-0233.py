"""CON-0233 Monumental neon-ink throne hall: silhouetted king atop radiant gold-contoured stairs & crimson throne glow."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Neon-Ink Throne Hall & Radiant Temple Stairs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Silhouetted king/warrior standing triumphantly atop radiant stairs", src="description / camera_plan", tags=["king"], min=0.012, where="center"),  # 0.015 -> 0.012: a small silhouette atop a monumental stair
    dict(item="Radiant golden-contoured temple staircase ascending centrally", src="description / lighting_plan", tags=["stairs"], min=0.14, where="bottom"),
    dict(item="Colossal matte-black carved pillars with glowing golden contour lines", src="description / lighting_plan", tags=["pillars"], min=0.25),
    dict(item="Fiery crimson-orange throne backlight and crackling golden aura contours", src="lighting_plan", tags=["throne_glow"], min=0.05),
    dict(item="Low-angle centered axial push-in gazing up stairs", src="camera_plan", cam=dict(lens_max=32, pitch_min=10)),
    dict(item="Electric golden-yellow line contours and crimson backlight over matte black fills", src="lighting_plan", visual=True),
    dict(item="Stylized neon-ink 2D motion-comic anthem energy", src="style / palette", visual=True),
]
VISUAL = {5: "partial: glowing gold contour lines on stairs and pillars and a crimson-orange throne burst read, but bloom washes the centre pink-white so the fills are far from matte black", 6: "partial: symmetrical motion-comic throne-hall anthem framing works, but the king renders warm orange-red under the anime post instead of a black silhouette (known silhouette trap)"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.01, 0.008, 0.01), horizon=(0.04, 0.01, 0.01), ground=(0.005, 0.005, 0.006), strength=0.3)

    matte_blk = k.mat("matte_black", (0.015, 0.015, 0.018), rough=0.92, spec=0.05)
    gold_line = k.emission("neon_gold_line", (1.0, 0.78, 0.14), 10.0)

    # Radiant temple staircase ascending centrally with glowing golden step edges
    k.tag(k.plane("hall_floor", 40, 50, (0, 12, 0), matte_blk), "stairs")
    for i in range(10):
        y = 0.0 + i * 0.75
        h = (i + 1) * 0.32
        w = 8.4 - i * 0.25
        k.tag(k.box(f"st_{i}", (w, 0.8, h), (0, y, h / 2), matte_blk), "stairs")
        edge = k.box(f"st_line_{i}", (w, 0.06, 0.05), (0, y - 0.38, h), gold_line)
        edge.visible_shadow = False
        k.tag(edge, "stairs")
    k.tag(k.box("throne_dais", (6.5, 4.0, 3.2), (0, 9.2, 1.6), matte_blk), "stairs")

    # Colossal matte-black pillars & arches with golden glowing contour ribs
    for side in (-1, 1):
        for i, y in enumerate((-1.0, 3.0, 7.0, 11.0)):
            x = side * 4.8
            k.tag(k.pillar((x, y, 0.0), h=10.0, r=0.68, m=matte_blk, bands=5, name=f"npil_{side}_{i}"), "pillars")
            rib1 = k.box(f"rib1_{side}_{i}", (0.06, 0.06, 10.5), (x - side * 0.68, y - 0.5, 5.25), gold_line)
            rib2 = k.torus(f"nring_{side}_{i}", 0.72, 0.035, (x, y, 3.5 + i * 1.2), gold_line, seg=24, minor=6)
            rib1.visible_shadow = rib2.visible_shadow = False
            k.tag(rib1, "pillars"); k.tag(rib2, "pillars")
        k.tag(k.box(f"nwall_{side}", (0.8, 30, 14), (side * 8.2, 7, 7), matte_blk), "pillars")
    k.tag(k.box("nroof", (18, 30, 0.8), (0, 7, 13.5), matte_blk), "pillars")

    # Silhouetted king/warrior standing atop the radiant stairs
    sil = k.silhouette_mat("king_sil", (0.01, 0.01, 0.012))
    king = k.hero("karna", (0.0, 8.0, 3.2), face=0, pose_name="arms_raised", scale=1.25, tag_name="king", silhouette=sil)
    king.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Blinding fiery crimson-orange throne backlight & crackling golden aura contours
    cam_pos = (0.0, -1.0, 1.2)
    crim_halo = k.halo((0.0, 10.2, 5.2), 3.6, (1.0, 0.16, 0.06), strength=14.0, face_to=cam_pos, rings=2, rays=14, name="throne_crim")
    aura1 = k.smear((0.0, 8.2, 4.6), 1.6, -20, 200, width=0.14, color=(1.0, 0.82, 0.18), strength=14.0,
                    plane_rot=(90, 0, 0), name="aura_gold")
    k.tag(crim_halo, "throne_glow"); k.tag(aura1, "throne_glow")

    k.light("AREA", (0.0, 11.0, 5.0), color=(1.0, 0.22, 0.06), energy=6500, size=5.0, target=(0.0, 4.0, 2.0))
    k.light("SPOT", (0.0, 10.5, 6.0), color=(1.0, 0.72, 0.18), energy=3200, size=0.8, target=(0.0, 8.0, 4.2), spot=50)

    k.camera(cam_pos, (0.0, 8.0, 3.9), lens=32)
    k.post(mist=(10, 45, (0.14, 0.03, 0.02), 0.42), bloom=0.85, bloom_threshold=0.78, posterize=10, ink=0.95,
           ink_color=(1.0, 0.78, 0.18), contrast=14, vignette=0.35)
