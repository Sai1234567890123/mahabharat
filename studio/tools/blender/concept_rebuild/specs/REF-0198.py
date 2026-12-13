"""REF-0198 Post-war Kurukshetra twilight: a black wet crag with a ruined watch-post towers on the left; past it a
narrow vertical silver-white break in the storm clouds glows, cold slate mist drifting, tiny birds crossing the shaft;
Ashwatthama (primitive silhouette) stands alone on the crag. The reel is pillarboxed (black side bars) and almost
static, so any cell works: TARGET_CELL (4, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Ashwatthama's Crag against the Silver Storm Break"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark crag / ruin mass on the left", src="start_beats", tags=["crag"], min=0.15),
    dict(item="Glowing vertical silver mist gap / light shaft", src="start_beats / vfx", tags=["shaft"], min=0.04),
    dict(item="Slate storm clouds around the break", src="palette", tags=["clouds"], min=0.15),
    dict(item="Lone silhouette on the crag", src="mahabharata_application", tags=["figure"], min=0.0008),
    dict(item="Tiny distant birds crossing the bright shaft", src="end_beats", tags=["birds"], min=0.0002),
    dict(item="Low-to-eye-level locked tableau", src="camera_angle", cam=dict(z_max=4, pitch_min=-5, pitch_max=15)),
    dict(item="Harsh silver backlight on charcoal rock; charcoal / slate / silver palette", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: harsh silver-white break silhouettes the charcoal crag, ruin post and lone figure, slate/silver palette right; the shaft reads as a solid glowing pillar rather than a mist gap and the storm clouds are soft pale blobs; pillarbox bars not built (frame kept full 9:16)"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    cam = Vector((0, -20, 2.0))
    k.world_sky(zenith=(0.08, 0.085, 0.1), horizon=(0.3, 0.32, 0.35), ground=(0.02, 0.02, 0.025), strength=1.0)
    rock = k.mat_noise("wet_rock", (0.01, 0.01, 0.012), (0.06, 0.06, 0.07), scale=3, rough=0.35, bump=0.6)
    crag = k.box("crag_main", (14, 10, 40), (-10.5, 10, 0), rock)
    sub = crag.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 4
    sub.subdivision_type = "SIMPLE"
    k.displace(crag, strength=2.5, size=2.0, seed=3)
    crag.modifiers.move(1, 0)
    C = [crag, k.box("ruin_post", (0.8, 0.8, 3), (-4.6, 8, 21.0), rock), k.box("ruin_beam", (3.0, 0.4, 0.4), (-4.2, 8, 22.3), rock)]
    _s5.tag_all(k, C, "crag")
    C.append(k.box("crag_ledge", (2.6, 2.2, 3.0), (-4.6, 4.6, 19.6), rock))  # ledge at the front edge so the low camera sees him
    _s5.tag_all(k, C, "crag")
    k.tag(_s5.figure(k, (-4.6, 4.4, 21.1), k.silhouette_mat(), h=2.2, cloak=True, name="ashwatthama"), "figure")
    k.ground(c1=(0.015, 0.015, 0.02), c2=(0.04, 0.04, 0.05), scale=0.4)
    S = [k.sphere("shaft", 1.0, (4.5, 120, 35), k.glow_falloff("shaft_m", (0.85, 0.9, 1.0), 4.0, 1.3), seg=32, scale=(10, 4, 70)),
         k.sphere("shaft_core", 1.0, (4.5, 118, 30), k.glow_falloff("shaft_core_m", (1.0, 1.0, 1.0), 6.0, 2.0), seg=32,
                  scale=(3.5, 2, 45))]
    for o in S:
        o.visible_shadow = False
    _s5.tag_all(k, S, "shaft")
    rnd = random.Random(8)
    CL = []
    for i in range(30):
        side = rnd.choice((-1, 1))
        g = rnd.uniform(0.25, 0.5)
        CL.append(k.sphere(f"cloud{i}", rnd.uniform(10, 20), (4.5 + side * rnd.uniform(14, 40), rnd.uniform(128, 145), rnd.uniform(-10, 90)),
                           k.glow_falloff(f"storm_m{i}", (g, g * 1.04, g * 1.1), 0.5, 0.8), seg=16, scale=(1.0, 0.6, 1.3)))
    for o in CL:
        o.visible_shadow = False
    _s5.tag_all(k, CL, "clouds")
    bm = k.mat("bird", (0.02, 0.02, 0.02), 1.0)
    B = [k.sphere(f"bird{i}", 0.35, (rnd.uniform(1, 8), 60, rnd.uniform(15, 35)), bm, seg=6, scale=(2.5, 0.5, 0.4)) for i in range(10)]
    _s5.tag_all(k, B, "birds")
    k.sun(180, 8, color=(0.85, 0.9, 1.0), strength=2.5)
    k.light("AREA", (6, 30, 15), color=(0.85, 0.9, 1.0), energy=6000, size=10, target=(-6, 6, 10))
    k.camera(tuple(cam), (0, 10, 7.5), lens=24)
    k.post(mist=(30, 150, (0.25, 0.27, 0.3), 0.3), bloom=0.6, bloom_threshold=0.9, vignette=0.5, saturation=0.5, contrast=14)
