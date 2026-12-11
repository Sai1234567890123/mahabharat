"""CON-0172 Dwaraka basin overlook (LOOK): extreme wide, elevated compressed view from a ruined parapet framed by dark
foreground pillars, across an outer citadel wall into a dense sandstone city basin with an arena, backed by towering
sunlit sandstone cliffs; raking golden sun, layered desert dust haze separating the depth planes."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dwaraka Basin Overlook"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark ruined foreground pillars framing left and right margins", src="camera_angle / shot_scale", tags=["pillars"], min=0.05),
    dict(item="Foreground parapet / watchtower ledge", src="description", tags=["parapet"], min=0.03),
    dict(item="Outer citadel wall with towers", src="story_purpose (depth planes)", tags=["wall"], min=0.02),
    dict(item="Dense low-rise sandstone city scatter filling the basin", src="description", tags=["city"], min=0.15),
    dict(item="Amphitheater / arena in the city", src="story_purpose (depth planes)", tags=["arena"], min=0.004),
    dict(item="Towering sculpted sandstone cliff backdrop", src="description", tags=["cliffs"], min=0.12),
    dict(item="Elevated compressed (telephoto) overlook", src="camera_plan", cam=dict(z_min=25, lens_min=40, pitch_max=-2)),
    dict(item="Raking golden sun on cliff faces and rooftops, foreground pillars in deep silhouette", src="lighting", visual=True),
    dict(item="Sandstone gold / desert ochre with olive-grey haze layers separating the tiers", src="palette / vfx", visual=True),
]
VISUAL = {7: "partial: foreground pillars and parapet hold deep silhouette and the city/cliffs are sunlit gold, but the low sun reads flat (little raking shadow on rooftops); one wall drum tower blocks lower centre",
          8: "partial: sandstone gold/ochre throughout with warm haze between tiers, but the haze is cream rather than olive-grey and the cliffs read as faceted low-poly cones rather than sculpted cliff faces"}
CAM = (0.0, -70.0, 48.0)


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.45, 0.55), horizon=(0.9, 0.78, 0.55), ground=(0.4, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=-70, elevation=16, color=(1.0, 0.78, 0.45), strength=5.0, angle=1.5)
    k.ground(1600, c1=(0.36, 0.26, 0.15), c2=(0.5, 0.38, 0.22), scale=0.05, bump=0.2)
    sand = k.mat_noise("sandstone", (0.42, 0.28, 0.14), (0.66, 0.48, 0.27), scale=0.4, rough=0.9, bump=0.4)
    dark = k.mat_noise("ruin_dark", (0.03, 0.025, 0.02), (0.08, 0.06, 0.045), scale=3, rough=0.9, bump=0.5)
    # foreground ruin: parapet ledge and two broken pillars at the frame edges
    P = [k.box("parapet", (26, 4, 3), (0, -58, 43.0), dark),
         k.box("parapet_merlon_l", (2, 3, 2.2), (-4.6, -57.5, 45.5), dark),
         k.box("parapet_merlon_r", (2, 3, 2.2), (4.8, -57.5, 45.5), dark)]
    for o in P:
        k.tag(o, "parapet")
    k.box("tower_body", (28, 14, 41), (0, -60, 20.5), dark)
    for x, r, h in ((-3.3, 0.45, 9), (3.4, 0.5, 7)):
        pl = k.pillar((x, -61, 44), h=h, r=r, m=dark, name=f"pillar{x}")
        k.tag(pl, "pillars")
    k.tag(k.box("lintel_broken", (2.2, 0.9, 0.6), (-2.8, -61, 54.5), dark, rot=(0, -8, 0)), "pillars")
    # outer citadel wall with drum towers
    W = [k.box("outer_wall", (420, 5, 14), (0, 72, 7), sand)]
    for i in range(9):
        x = -200 + i * 50
        W.append(k.cyl(f"wall_tower{i}", 6, 22, (x, 72, 0), sand, seg=16))
    for o in W:
        k.tag(o, "wall")
    # dense city basin and an arena
    k.tag(k.city_blocks((0, 190), (230, 150), n=1700, h=(4, 13), m=sand, seed=4, avoid=[(60, 170, 45)], name="city"), "city")
    k.tag(k.city_blocks((0, 110), (200, 25), n=300, h=(3, 9), m=sand, seed=7, name="city_near"), "city")
    arena_m = k.mat_noise("arena_stone", (0.5, 0.36, 0.2), (0.7, 0.54, 0.32), scale=1, rough=0.9, bump=0.3)
    A = []
    for i in range(5):
        A.append(k.torus(f"arena_tier{i}", 30 + i * 3.5, 2.2, (60, 170, 2 + i * 2.6), arena_m, seg=64, minor=6,
                         scale=(1, 0.8, 1)))
    A.append(k.disc("arena_floor", 26, (60, 170, 0.6), k.mat("arena_sand", (0.75, 0.6, 0.38), 0.95), seg=48))
    A[-1].scale = (1, 0.8, 1)
    for o in A:
        k.tag(o, "arena")
    # temple spires punctuating the city
    for i, (x, y) in enumerate(((-90, 160), (-30, 230), (120, 260), (10, 140), (-150, 260))):
        k.tag(k.spire((x, y, 0), h=22, r=5, m=sand, name=f"spire{i}"), "city")
    # monumental sculpted cliffs behind
    cliff = k.mat_noise("cliff_face", (0.45, 0.3, 0.15), (0.75, 0.55, 0.3), scale=0.08, rough=0.95, bump=0.8)
    C = [k.mountains((0, 520), 1100, 130, depth=40, m=cliff, seed=3, name="cliffs", peaks=18),
         k.mountains((0, 680), 1500, 200, depth=60, m=cliff, seed=8, name="cliffs_far", peaks=16),
         k.mountains((0, 420), 1000, 55, depth=30, m=cliff, seed=11, name="foothills", peaks=22)]
    for o in C:
        k.tag(o, "cliffs")
    k.camera(CAM, (0.0, 300.0, -10.0), lens=45)
    k.post(mist=(80, 700, (0.78, 0.66, 0.46), 0.42), bloom=0.4, bloom_threshold=1.0, kuwahara=4, vignette=0.3,
           saturation=1.05, contrast=10)
