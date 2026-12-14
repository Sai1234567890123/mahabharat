"""CON-0234 Hand-drawn impasto sakuga impact: warrior silhouette releasing fiery Astra explosion amid gritty ruins."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Impasto Astra Explosion & Ruined Battlefield"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior silhouette at full draw amidst ruined stone battlefield", src="description / style", tags=["warrior"], min=0.03),
    dict(item="Gandiva bow and fiery Astra arrow release", src="story_purpose", tags=["bow"], min=0.005),
    dict(item="Swirling molten amber, saffron-gold, and vermilion impasto flame plumes", src="lighting_plan / style", tags=["explosion"], min=0.14),
    dict(item="Gritty shattered stone ruins and flying debris chunks", src="style (art_style/vfx_elements)", tags=["ruins"], min=0.22),
    dict(item="Dynamic Dutch-tilted sakuga combat framing", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.5)),
    dict(item="High-contrast fiery orange-gold emission against deep violet-indigo shadows", src="lighting_plan", visual=True),
    dict(item="Raw Arknights-inspired 2D impasto brushwork and cel flame smears", src="style / palette", visual=True),
]
VISUAL = {5: "pass: hot orange-gold burst and plumes against deep violet-maroon shadow, warrior rim-lit at frame left", 6: "partial: kuwahara + ink give painted cel smears and a hand-drawn spike burst, but no real impasto brush texture; the bow reads only as a thin dark arc"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2
    import _agent3
    import _agent5
    rnd = random.Random(234)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.03, 0.02, 0.1), horizon=(0.2, 0.07, 0.16), ground=(0.02, 0.015, 0.03), strength=0.6)

    # wide battlefield: dark ground, broken pillars and shattered walls silhouetted against the blast
    ruin_m = k.mat_noise("grit_ruin", (0.05, 0.04, 0.055), (0.13, 0.1, 0.11), scale=2.2, rough=0.9, bump=0.6)
    k.tag(k.plane("ruin_ground", 140, 140, (0, 30, 0), ruin_m), "ruins")
    for j, (rx, ry, h) in enumerate(((-6.0, 10.0, 4.5), (-3.2, 14.0, 6.0), (1.5, 11.5, 2.2), (10.5, 14.5, 5.0), (13.5, 20.0, 3.0),
                                     (-9.0, 20.0, 7.0))):
        p = k.pillar((rx, ry, 0.0), h=h, r=0.55, m=ruin_m, bands=3, name=f"broken_pil{j}")
        p.rotation_euler = (math.radians(rnd.uniform(-8, 8)), math.radians(rnd.uniform(-8, 8)), 0)
        k.tag(p, "ruins")
    for j, (rx, ry, w, h, rz) in enumerate(((-4.5, 7.0, 4.0, 2.6, 15), (5.0, 9.0, 3.2, 1.6, -20), (-1.0, 22.0, 9.0, 3.5, 0),
                                            (9.0, 24.0, 6.0, 5.0, -10))):
        b = k.box(f"ruin_wall{j}", (w, 0.9, h), (rx, ry, h / 2 - 0.2), ruin_m, rot=(0, rnd.uniform(-6, 6), rz))
        k.tag(b, "ruins")
    for o in _agent5.rocks(k, (2.0, 8.0, 0.0), (6.0, 4.0), 10, r=(0.3, 0.8), m=ruin_m, seed=34, name="rubble"):
        k.tag(o, "ruins")
    # flying debris chunks thrown out of the blast
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(4.5, 9.0)
        c = (6.0 + math.cos(a) * d, 18.0 - rnd.uniform(1, 4), 3.5 + abs(math.sin(a)) * d * 0.7)
        k.tag(k.box(f"chunk_{i}", (rnd.uniform(0.25, 0.7),) * 3, c, ruin_m,
                    rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180))), "ruins")

    # Agneyastra detonation: billowing impasto fireball (vermilion shell, saffron, cream core), stem, charcoal smoke cap
    verm = k.emission("blast_vermilion", (1.0, 0.16, 0.03), 2.2)
    saff = k.emission("blast_saffron", (1.0, 0.5, 0.06), 2.6)
    gold = k.emission("blast_gold", (1.0, 0.78, 0.3), 2.8)
    cream = k.emission("blast_cream", (1.0, 0.93, 0.78), 3.0)
    smoke = k.mat("blast_smoke", (0.07, 0.04, 0.05), rough=1.0)
    blast = [_agent5.blobs(k, "fire_shell", (6.0, 19.0, 4.5), (3.8, 1.6, 2.6), 26, (1.2, 2.4), verm, seed=1),
             _agent5.blobs(k, "fire_saffron", (6.0, 17.6, 4.3), (2.8, 1.0, 2.0), 20, (0.9, 1.7), saff, seed=2),
             _agent5.blobs(k, "fire_gold", (6.0, 16.6, 4.0), (1.8, 0.6, 1.3), 14, (0.6, 1.2), gold, seed=3),
             _agent5.blobs(k, "fire_core", (6.0, 15.9, 3.8), (0.8, 0.3, 0.6), 7, (0.45, 0.8), cream, seed=4),
             _agent5.blobs(k, "fire_stem", (6.0, 18.0, 1.4), (1.4, 0.8, 1.3), 12, (0.7, 1.3), saff, seed=5),
             _agent5.blobs(k, "smoke_cap", (6.0, 20.0, 8.3), (5.0, 1.8, 1.4), 22, (1.3, 2.4), smoke, seed=6)]
    blast.append(_agent5.fire(k, "ground_fire", (6.0, 15.0, 0.0), 3.5, 9.0, (verm, saff, gold), seed=7, n=7))
    for o in blast:
        o.visible_shadow = False
        k.tag(o, "explosion")

    # foreground warrior at full draw, seen over the shoulder, rim-lit by the blast
    war = k.hero("arjuna", (-2.2, 0.6, 0.0), face=62, pose_name="stand", tag_name="warrior")
    war.reset(); moves.bow_draw(war, 1.6); war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    bow = Bow.gandiva(); bow.attach(war); bow.draw_to(moves.bow_string_point(war), bpy.context.scene.frame_current)
    k.tag(bow.obj, "bow")
    # the astra's fiery trail from the bow to the blast
    p0 = Vector(moves.bow_string_point(war)) + Vector((0.6, 0.9, 0.05))
    p1 = Vector((5.6, 15.8, 3.9))
    pts = [p0.lerp(p1, t) + Vector((0, 0, math.sin(math.pi * t) * 0.6)) for t in [i / 16 for i in range(17)]]
    trail = _agent2.flame_ribbon(pts, 0.35, layers=((1.0, 0.95, 0.8, 3.0, 0.3), (1.0, 0.7, 0.15, 2.5, 0.7), (1.0, 0.3, 0.04, 2.0, 1.0)),
                                 name="astra_trail", up=(0, 0, 1))
    for o in trail:
        k.tag(o, "explosion")

    k.light("POINT", (6.0, 15.0, 4.0), color=(1.0, 0.5, 0.12), energy=60000, size=3.0).visible_camera = False
    k.light("AREA", (-6.0, -4.0, 6.0), color=(0.25, 0.25, 0.7), energy=400, size=6.0, target=(-2.2, 0.6, 1.2))

    k.camera((-1.0, -4.5, 1.3), (2.6, 12.0, 3.0), lens=28, roll=-8)
    k.post(mist=(14, 70, (0.22, 0.08, 0.16), 0.35), bloom=0.45, bloom_threshold=0.9, kuwahara=6, ink=0.85,
           ink_color=(0.02, 0.01, 0.03), contrast=12, vignette=0.35)
