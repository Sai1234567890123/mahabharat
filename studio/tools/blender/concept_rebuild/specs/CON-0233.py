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
    cam_pos = (0.0, -1.0, 1.2)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.01, 0.004, 0.004), ground=(0.0, 0.0, 0.0), strength=0.1)

    # neon-ink look: every fill is flat matte black emission, the form comes only from glowing gold contours
    matte_blk = k.emission("matte_black", (0.012, 0.010, 0.012), 1.0)
    gold_line = k.emission("neon_gold_line", (1.0, 0.74, 0.12), 2.6)
    gold_dim = k.emission("neon_gold_dim", (0.95, 0.6, 0.1), 1.4)

    def line(name, p0, p1, w, m, tag):
        from mathutils import Vector
        a, b = Vector(p0), Vector(p1)
        o = k.ribbon(name, [tuple(a), tuple(b)], [w, w], m, up=tuple((Vector(cam_pos) - (a + b) / 2).normalized()))
        o.visible_shadow = False
        k.tag(o, tag)
        return o

    # Radiant temple staircase: black treads, glowing gold nosings and stringers
    k.tag(k.plane("hall_floor", 40, 50, (0, 12, 0), matte_blk), "stairs")
    for i in range(10):
        y = i * 0.75
        h = (i + 1) * 0.32
        w = 8.4 - i * 0.25
        k.tag(k.box(f"st_{i}", (w, 0.8, h), (0, y, h / 2), matte_blk), "stairs")
        line(f"st_line_{i}", (-w / 2, y - 0.41, h), (w / 2, y - 0.41, h), 0.045, gold_line, "stairs")
        line(f"st_rise_{i}", (-w / 2, y - 0.41, h - 0.31), (w / 2, y - 0.41, h - 0.31), 0.02, gold_dim, "stairs")
    for sx in (-1, 1):
        line(f"stringer_{sx}", (sx * 4.2, -0.4, 0.32), (sx * 3.08, 6.4, 3.2), 0.05, gold_line, "stairs")
    k.tag(k.box("throne_dais", (6.5, 4.0, 3.2), (0, 9.2, 1.6), matte_blk), "stairs")

    # Colossal black pillars with gold contour edges and carved ring bands
    for side in (-1, 1):
        for i, y in enumerate((-1.0, 3.0, 7.0, 11.0)):
            x = side * 4.8
            k.tag(k.pillar((x, y, 0.0), h=10.0, r=0.68, m=matte_blk, bands=5, name=f"npil_{side}_{i}"), "pillars")
            for ex in (-0.7, 0.7):
                line(f"rib_{side}_{i}_{ex}", (x + ex, y - 0.72, 0.6), (x + ex, y - 0.72, 9.6), 0.035, gold_line, "pillars")
            for zb in (1.2, 3.4, 5.6, 7.8, 9.6):
                line(f"band_{side}_{i}_{zb}", (x - 0.75, y - 0.75, zb), (x + 0.75, y - 0.75, zb), 0.03, gold_dim, "pillars")
        k.tag(k.box(f"nwall_{side}", (0.8, 30, 14), (side * 8.2, 7, 7), matte_blk), "pillars")
    k.tag(k.box("nroof", (18, 30, 0.8), (0, 7, 13.5), matte_blk), "pillars")
    k.tag(k.box("nback", (18, 0.6, 14), (0, 12.0, 7), matte_blk), "pillars")

    # Crimson-orange throne core: glowing niche behind the throne, gold arch contour, radiating aura lines
    crim = _agent3.noise_emission_mat("throne_crim_m", (0.55, 0.03, 0.02), (1.0, 0.32, 0.06), strength=2.2, scale=1.4, lo=0.3, hi=0.8)
    niche = k.plane("throne_niche", 4.2, 5.4, (0, 11.65, 5.9), crim, rot=(90, 0, 0))
    k.tag(niche, "throne_glow")
    arch = k.torus("niche_arch", 2.3, 0.05, (0, 11.6, 7.4), gold_line, rot=(90, 0, 0), seg=64, minor=6)
    k.tag(arch, "throne_glow")
    for sx in (-1, 1):
        line(f"niche_side_{sx}", (sx * 2.3, 11.6, 3.2), (sx * 2.3, 11.6, 7.4), 0.05, gold_line, "throne_glow")
    burst = _agent3.starburst(k, (0.0, 10.6, 5.6), 22, r=(2.2, 4.2), w=0.05, m=gold_line, cam=cam_pos, seed=3, name="aura")
    k.tag(burst, "throne_glow")
        # throne: gold-contoured seat outline only, so the king's black silhouette stays clean against the niche
    line("throne_seat", (-1.3, 10.4, 4.0), (1.3, 10.4, 4.0), 0.04, gold_line, "throne_glow")
    for sx in (-1, 1):
        line(f"throne_post_{sx}", (sx * 1.3, 10.4, 3.2), (sx * 1.3, 10.4, 6.6), 0.04, gold_line, "throne_glow")

    # Silhouetted king atop the stairs: flat black against the crimson niche
    king_m = k.emission("king_black", (0.0, 0.0, 0.0), 1.0)
    king = k.hero("karna", (0.0, 8.0, 3.2), face=0, pose_name="arms_raised", scale=1.25, tag_name="king", silhouette=king_m)
    king.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    k.camera(cam_pos, (0.0, 8.0, 3.9), lens=32)
    k.post(bloom=0.35, bloom_threshold=0.85, posterize=10, ink=0.6, contrast=10, vignette=0.3)
