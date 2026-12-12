"""CON-0111 EP01 Arjuna vs Karna: Karna's Rangabhoomi defiance. Low heroic medium-wide on Karna at full draw in the
golden-hour sandstone tournament arena, his Kavach glowing with solar gold, an emerald-green arrow streak racing to a
golden solar target flare, tiered sandstone stands and crowd behind, light landing dust."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rangabhoomi: Karna's Golden Draw"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna at full bow draw, low heroic medium-wide", src="original_shot_description / camera_plan", tags=["karna"], min=0.05),
    dict(item="Radiant Surya Kavach glow on his chest", src="art_style / vfx_elements", tags=["kavach"], min=0.003),
    dict(item="Grand sandstone arena architecture with tiered stands", src="art_style / atmosphere", tags=["arena"], min=0.15),
    dict(item="Emerald-green arrow trajectory streak", src="vfx_elements", tags=["arrow_streak"], min=0.003),
    dict(item="Golden solar target flare", src="vfx_elements", tags=["target"], min=0.004),
    dict(item="Crowd in the stands", src="atmosphere", tags=["crowd"], min=0.01),
    dict(item="Low heroic angle", src="camera_plan / camera_angle", cam=dict(z_max=1.3, pitch_min=2)),
    dict(item="Warm dusty golden-hour sandstone, bronze skin, burnt sienna/ochre; gold bloom on the Kavach", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: warm dusty golden-hour sandstone arena, bronze Karna in saffron dhoti, gold Kavach glow, emerald streak into a gold target flare; the sky is a flat haze, the crowd is simple coloured posts and the kavach halo sits over his chest like a disc"}


def build(k):
    import random
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(6)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.45, 0.6), horizon=(1.0, 0.75, 0.45), ground=(0.3, 0.2, 0.12), strength=1.0,
                sun_dir=(-0.6, 0.6, 0.25), sun_color=(1.0, 0.75, 0.4), sun_glow=4.0)
    k.ground(size=200, c1=(0.45, 0.3, 0.17), c2=(0.6, 0.42, 0.25), scale=0.6, bump=0.3)
    k.sun(azimuth=220, elevation=16, color=(1.0, 0.72, 0.42), strength=5.0)
    # sandstone arena: tiered rings of stands, a pillared gallery and gateway towers
    sand = k.mat_noise("sand_m", (0.55, 0.36, 0.2), (0.75, 0.55, 0.33), scale=3, bump=0.4)
    shade = k.mat_noise("sand_d", (0.35, 0.22, 0.12), (0.5, 0.33, 0.18), scale=3, bump=0.4)
    R = []
    for i in range(6):
        t = k.cyl(f"tier{i}", 32.2 + i * 2.2, 1.4 * (i + 1), (0, 12, 0), sand if i % 2 else shade, seg=96)
        cut = k.cyl(f"tier_cut{i}", 30 + i * 2.2, 12, (0, 12, -1), None, seg=96)
        bm = t.modifiers.new("cut", "BOOLEAN"); bm.object = cut; bm.operation = "DIFFERENCE"
        cut.hide_render = True; cut.hide_viewport = True
        k.tag(t, "arena")
    for i in range(28):
        a = math.radians(-20 + 220 * i / 27)
        p = (math.cos(a) * 43.6, 12 + math.sin(a) * 43.6, 8.4)
        k.tag(k.pillar(p, h=6, r=0.6, m=sand, name=f"gallery{i}"), "arena")
    for x in (-14, 14):
        k.tag(k.spire((x, 52, 0.0), h=16, r=4, m=sand, name=f"gate{x}"), "arena")
    # crowd silhouettes on the tiers (cheap capsules in sienna / saffron / blue cloth)
    cols = [(0.5, 0.2, 0.08), (0.85, 0.5, 0.1), (0.15, 0.2, 0.45), (0.6, 0.12, 0.1), (0.9, 0.85, 0.75)]
    C = []
    for i in range(900):
        tier = rnd.randint(0, 5)
        a = math.radians(rnd.uniform(-25, 205))
        r = 31.1 + tier * 2.2 + rnd.uniform(-0.5, 0.5)
        C.append(k.cyl(f"spec{i}", 0.28, 1.2, (math.cos(a) * r, 12 + math.sin(a) * r, tier * 1.4 + 1.4), k.mat(f"cl{i % 5}", cols[i % 5]), seg=6))
    k.tag(k.join(C, "crowd"), "crowd")
    # Karna at full draw, arrow toward +X, Kavach glowing
    f = bpy.context.scene.frame_current
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="bow_full_draw")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "karna")
    bpy.context.view_layer.update()
    grip = bow.grip_world(); sp = moves.bow_string_point(h)
    d = (grip - sp).normalized()
    cam = Vector((-1.2, -3.4, 0.85))
    chest = Vector((0.0, -0.12, 1.38))
    k.tag(k.halo(tuple(chest), 0.14, color=(1.0, 0.7, 0.2), strength=3.5, face_to=tuple(cam), rays=8, name="kavach"), "kavach")
    k.light("POINT", tuple(chest + Vector((0, -0.3, 0))), color=(1.0, 0.75, 0.3), energy=30, size=0.1)
    # emerald arrow already loosed: a green streak from the bow toward the far target
    tgt = Vector((22, 18, 3.2))
    head = k.mat("emerald_head", (0.1, 0.9, 0.4), rough=0.2, emit=(0.1, 1.0, 0.4), emit_strength=6)
    k.tag(k.arrow(tuple(sp), tuple(grip + d * 0.35), r=0.007, m=k.mat("shaft", (0.4, 0.28, 0.14)), head_m=head), "karna")
    p0 = grip + d * 0.6
    k.tag(k.ribbon("streak", [p0, p0.lerp(tgt, 0.5), tgt], [0.02, 0.6, 0.25], k.glow_falloff("streak_m", (0.15, 1.0, 0.45), 10, 0.8),
                   up=tuple((cam - p0).normalized())), "arrow_streak")
    k.tag(k.halo(tuple(tgt), 1.6, color=(1.0, 0.8, 0.3), strength=14, face_to=tuple(cam), rays=16, name="target_flare"), "target")
    k.tag(k.disc("target_disc", 0.9, tuple(tgt + Vector((0, 0.3, 0))), k.mat("target_m", (0.9, 0.7, 0.2), metal=1.0, rough=0.2),
                 rot=(90, 0, 0)), "target")
    # rim and fill
    k.light("AREA", (-2.5, 3.5, 3), color=(1.0, 0.7, 0.35), energy=600, size=2, target=(0, 0, 1.4))
    k.light("AREA", (2.0, -4, 2), color=(0.9, 0.75, 0.6), energy=200, size=3, target=(0, 0, 1.3))
    k.tag(k.motes((0, 1, 0.3), (3, 2, 0.3), n=120, r=(0.01, 0.03), color=(0.9, 0.7, 0.45), strength=1.5, seed=2, name="dust"), "dust")
    k.camera(tuple(cam), (1.2, 2.0, 1.55), lens=30)
    k.post(mist=(20, 120, (0.95, 0.72, 0.45), 0.3), bloom=0.6, saturation=1.1, contrast=10, vignette=0.3)
