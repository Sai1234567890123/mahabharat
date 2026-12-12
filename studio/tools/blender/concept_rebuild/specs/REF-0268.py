"""REF-0268 Cycles beauty pass of the archery look-dev turntable: Arjuna (rigged hero) frozen in a mid-air leaping
full-draw pose on pure obsidian black, low heroic three-quarter angle, sculptural warm bronze-amber key and twin rim
lights, the Gandiva bow and drawn string glowing molten gold, star-flare sparks strung along the nocked arrow, warm
rim bloom. 3D lookdev look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gandiva Leap: Bronze Lookdev Beauty Pass"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body hero in a mid-air leaping archery pose", src="middle_beats / shot_scale", tags=["arjuna"], min=0.06,
         where="center"),
    dict(item="Emissive golden bow arc and bowstring", src="vfx_elements / end_beats", tags=["gandiva"], min=0.006),
    dict(item="Star-flare sparkles along the arrow shaft", src="vfx_elements", tags=["arrow_sparks"], min=0.002),
    dict(item="Low heroic turntable angle on the full body", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Sculptural chiaroscuro bronze-amber key/rim light on pure black", src="lighting / end_beats", visual=True),
    dict(item="Warm bronze skin, saffron dhoti, molten gold bow, obsidian black", src="palette", visual=True),
    dict(item="Sacred heroic transcendence isolated in golden darkness", src="atmosphere", visual=True),
]
VISUAL = {
    4: "pass: warm bronze-amber key and twin rims carve the figure out of pure black, gold bow light spills onto the arm and chest",
    5: "partial: bronze skin, molten gold bow and sparks on obsidian black read; the Arjuna rig's costume is its own baked olive/brown, not a saffron-terracotta dhoti",
    6: "pass: lone glowing archer suspended in golden darkness with a soft amber halo behind him",
}
# mins: the full-body hero fills ~85 % of the frame height but is slim in 9:16 (covers ~0.066), so min is 0.06;
# the star flares are thin crosses (~0.003). Leap = IK feet lifted (front knee tucked, back leg trailing); a frozen
# turntable frame, no clay/grey breakdown passes; tilak too small to read at full-body scale


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent4 as A4
    rnd = random.Random(268)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    Z = 0.9
    h = k.hero("arjuna", (0, 0, Z), face=-20, pose_name="bow_full_draw", tag_name="arjuna")
    # leaping: front knee tucked high, back leg trailing
    h.move("foot_ik.L", (0.12, -0.35, 0.7))
    h.move("foot_ik.R", (-0.1, 0.45, 0.3))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A4.no_hero_subsurf()
    grip, sp = A1.drawn_bow(k, h, tag_name="gandiva")
    gold = k.emission("molten_gold", (1.0, 0.68, 0.18), 6.0)
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and ("bow" in o.name.lower() or "gandiva" in o.name.lower() or "string" in o.name.lower()):
            o.data.materials.clear(); o.data.materials.append(gold)
            k.tag(o, "gandiva")
    # nocked arrow from the string through the grip, with star-flare sparks along it
    d = (grip - sp).normalized()
    tip = grip + d * 0.35
    am = k.emission("arrow_gold", (1.0, 0.8, 0.4), 4.0)
    k.tag(A4.line_bar(k, sp, tip, 0.014, am, "arrow"), "gandiva")
    fm = k.emission("flare", (1.0, 0.88, 0.6), 14.0)
    F = []
    for i in range(9):
        p = sp.lerp(tip, (i + 0.5) / 9) + Vector([rnd.uniform(-0.03, 0.03) for _ in range(3)])
        s = rnd.uniform(0.05, 0.11) * (1.8 if i == 8 else 1.0)
        F.append(k.box(f"flare_h{i}", (s, 0.004, 0.008), tuple(p), fm, rot=(0, 0, 20)))
        F.append(k.box(f"flare_v{i}", (0.008, 0.004, s), tuple(p), fm, rot=(0, 0, 20)))
        F.append(k.sphere(f"flare_c{i}", s * 0.18, tuple(p), fm, seg=8))
    fl = k.join(F, "arrow_sparks"); fl.visible_shadow = False
    k.tag(fl, "arrow_sparks")
    pts = [sp.lerp(tip, rnd.random()) + Vector([rnd.gauss(0, 0.12) for _ in range(3)]) for _ in range(40)]
    k.tag(A4.point_glows(k, pts, r=(0.006, 0.015), color=(1.0, 0.75, 0.35), strength=10, seed=2, name="spark_motes"),
          "arrow_sparks")
    # chiaroscuro: bronze key low front-left, twin warm rims behind, gold bounce from the bow
    c = Vector((0, 0, Z + 0.9))
    k.light("SPOT", (-2.5, -3.0, 0.6), color=(1.0, 0.62, 0.3), energy=1400, size=0.4, target=tuple(c), spot=35)
    k.light("SPOT", (2.2, 2.4, 3.2), color=(1.0, 0.7, 0.35), energy=2000, size=0.3, target=tuple(c), spot=30)
    k.light("SPOT", (-2.4, 2.2, 2.6), color=(1.0, 0.55, 0.25), energy=1600, size=0.3, target=tuple(c), spot=30)
    k.light("POINT", tuple(grip + Vector((0, -0.3, 0))), color=(1.0, 0.7, 0.3), energy=25, size=0.1)
    bg = k.disc("rim_glow", 2.6, (0.2, 1.6, Z + 0.9), A4.soft_glow("rim_glow_m", (1.0, 0.5, 0.15), strength=0.35, power=1.6),
                rot=(90, 0, 0))
    bg.visible_shadow = False
    k.tag(bg, "glow")
    k.camera((0.6, -3.5, 0.75), (0.1, 0, Z + 0.8), lens=36)
    k.post(bloom=0.6, bloom_threshold=1.0, contrast=10, saturation=1.1, vignette=0.2)
