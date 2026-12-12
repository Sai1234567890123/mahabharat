"""REF-0211 Colossus over the storm (reel rebuild, original scene): low-angle rear shot from behind tiny Karna on a rock
ridge as he draws a luminous golden bow up at Ghatotkacha's colossal storm-form, a charcoal giant with glowing white
eyes rising out of swirling grey-sepia cloud banks, cream cloud light breaking behind; a radiant golden arrow trail
climbs toward the titan. Thick painterly (kuwahara) chiaroscuro."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna Draws the Golden Bow against Ghatotkacha's Storm Colossus"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny lone archer seen from behind, bow raised", src="middle_beats / camera_angle", tags=["karna"], min=0.01),
    dict(item="Colossal dark giant looming over the clouds", src="start_beats / middle_beats", tags=["colossus"], min=0.12),
    dict(item="Glowing white eyes on the giant", src="start_beats / vfx_elements", tags=["eyes"], min=0.0008),
    dict(item="Swirling charcoal / sepia storm-cloud banks", src="atmosphere / vfx_elements", tags=["clouds"], min=0.1),
    dict(item="Luminous golden bow and rising arrow energy trail", src="end_beats / vfx_elements", tags=["bow_energy"], min=0.006),
    dict(item="Dramatic upward low angle from behind the hero", src="camera_angle", cam=dict(z_max=1.4, pitch_min=15)),
    dict(item="Chiaroscuro storm light: cold dark cloud shadow pierced by blazing gold bowlight", src="lighting", visual=True),
    dict(item="Charcoal grey, smoky sepia, warm cream clouds, alabaster glow, electric gold; thick brushwork", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: dark charcoal colossus and cloud banks with cold shadow, the blazing gold bow and white eyes the only hot lights; but the cloud shadows read warm sepia rather than cold and the arrow trail toward the titan is faint", 7: "partial: charcoal, smoky sepia, cream cloud glow and electric gold all present with kuwahara brushwork; the cream cloud cards read as soft pale blobs, the giant is primitive masses (no rakshasa rig) and Karna reads side-on rather than from behind"}
CAM = (-0.9, -3.2, 0.7)


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    from bows import Bow
    import _agent1
    import _agent2
    import _agent3
    rnd = random.Random(211)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.08, 0.09), horizon=(0.55, 0.45, 0.33), ground=(0.06, 0.05, 0.04), strength=1.0)
    k.sun(azimuth=200, elevation=25, color=(1.0, 0.85, 0.65), strength=2.0, angle=3)
    # dark rock ridge under the archer
    rock = k.mat_noise("ridge", (0.05, 0.045, 0.04), (0.14, 0.11, 0.09), scale=1.5, rough=0.9, bump=0.6)
    k.ground(size=400, c1=(0.05, 0.045, 0.04), c2=(0.12, 0.1, 0.08), scale=0.4)
    for o in _agent3.rocks(k, (0, 1.5, 0), (4, 2.5, 0), 9, r=(0.4, 1.2), m=rock, seed=2, name="ridge_rock"):
        k.tag(o, "ridge")
    # colossus: charcoal storm-giant ~70 m tall rising from the cloud sea
    gm = k.mat_noise("giant", (0.03, 0.03, 0.035), (0.12, 0.11, 0.1), scale=0.15, rough=1.0, bump=0.5)
    b = gm.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.18, 0.14, 0.1, 1); b.inputs["Emission Strength"].default_value = 0.25
    cx, cy = 2.0, 72.0
    G = [k.sphere("g_torso", 1.0, (cx, cy, 42), gm, seg=24, scale=(17, 10, 20)),
         k.sphere("g_chest", 1.0, (cx, cy - 2, 56), gm, seg=24, scale=(22, 11, 11)),
         k.sphere("g_head", 1.0, (cx, cy - 4, 74), gm, seg=24, scale=(7.5, 7.0, 8.5)),
         k.sphere("g_jaw", 1.0, (cx, cy - 7, 69), gm, seg=16, scale=(6, 5, 3.5))]
    for sx in (-1, 1):
        G.append(k.sphere(f"g_shoulder{sx}", 1.0, (cx + sx * 22, cy, 60), gm, seg=16, scale=(9, 8, 8)))
        G.append(k.cyl(f"g_uarm{sx}", 6.5, 26, (cx + sx * 25, cy - 2, 60), gm, seg=16, r2=4.5, rot=(25, sx * 150, 0)))
        G.append(k.sphere(f"g_fist{sx}", 1.0, (cx + sx * 34, cy - 14, 36), gm, seg=16, scale=(6, 6, 7)))
        G.append(k.cyl(f"g_horn{sx}", 2.2, 10, (cx + sx * 4.5, cy - 3, 80), gm, seg=10, r2=0.1, rot=(0, sx * 28, 0)))
    for o in G:
        k.displace(o, strength=0.06, size=0.5, seed=3)
    giant = k.join(G, "colossus")
    k.tag(giant, "colossus")
    eye_m = k.emission("giant_eyes", (1.0, 0.98, 0.9), 20)
    E = [k.sphere(f"g_eye{sx}", 1.3, (cx + sx * 3.0, cy - 10.5, 75.5), eye_m, seg=12, scale=(1.4, 0.6, 0.7)) for sx in (-1, 1)]
    E += [k.sphere(f"g_eyeglow{sx}", 3.5, (cx + sx * 3.0, cy - 11, 75.5), k.glow_falloff("eye_glow", (1.0, 0.95, 0.85), 1.2, 2.5),
                   seg=12) for sx in (-1, 1)]
    for o in E:
        o.visible_shadow = False
        k.tag(o, "eyes")
    # storm-cloud sea around the giant's waist and swirling banks above
    C = [_agent2.solid_clouds((cx, cy - 15, 25), (60, 12, 6), n=18, r=(8, 15), c1=(0.12, 0.11, 0.1), c2=(0.3, 0.26, 0.2),
                              seed=4, name="cloud_sea", emit=0.5),
         _agent2.solid_clouds((cx, cy + 20, 95), (80, 10, 12), n=14, r=(10, 18), c1=(0.08, 0.08, 0.09), c2=(0.22, 0.2, 0.18),
                              seed=5, name="cloud_top", emit=0.4)]
    C += _agent1.cloud_cards(k, (cx, cy + 25, 55), (60, 5, 25), 10, r=(10, 20), c1=(0.9, 0.78, 0.55), c2=(1.0, 0.92, 0.75),
                             strength=0.7, seed=6, name="cloud_cream", squash=0.6)
    for o in C:
        k.tag(o, "clouds")
    # Karna on the ridge, back to camera, drawing up toward the titan
    h = k.hero("karna", (0.0, 0.0, 0.9), face=88, pose_name="bow_full_draw")
    _agent3.no_hero_subsurf()
    h.turn("chest", "X", -14, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    f = bpy.context.scene.frame_current
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    bpy.context.view_layer.update()
    gold = k.emission("bow_gold", (1.0, 0.75, 0.25), 6)
    k.set_mat(bow.obj, gold)
    k.tag(bow.obj, "bow_energy")
    grip = Vector(bow.grip_world())
    # radiant arrow trail climbing toward the giant's heart, golden energy wisps around the bow
    trail = _agent2.bezier(grip, grip + Vector((0.5, 25, 10)), Vector((cx, cy - 12, 55)), n=28)
    B = [_agent3.streak(k, "arrow_trail", trail, [0.05 + 0.6 * (i / 28) ** 1.5 for i in range(29)], k.emission("trail", (1.0, 0.82, 0.4), 5), CAM)]
    for j in range(2):
        pts = _agent2.arc_points(grip, 0.35 + 0.1 * j, 70 + 15 * j, 200 - 10 * j, n=16, plane="XZ", wobble=0.03, seed=j)
        B.append(_agent3.streak(k, f"bow_wisp{j}", pts, [0.0] + [0.02] * 15 + [0.0], k.emission(f"wisp{j}", (1.0, 0.85, 0.45), 4), CAM))
    for o in B:
        o.visible_shadow = False
        k.tag(o, "bow_energy")
    k.light("POINT", tuple(grip + Vector((0, -0.3, 0.2))), color=(1.0, 0.75, 0.3), energy=150, size=0.3)
    k.motes((0, 5, 4), (6, 6, 4), n=80, r=(0.02, 0.05), color=(1.0, 0.8, 0.4), strength=8, seed=7, name="sparks")
    k.camera(CAM, (1.0, 60.0, 40.0), lens=22)
    k.post(mist=(60, 200, (0.45, 0.38, 0.3), 0.3), bloom=0.6, bloom_threshold=1.0, kuwahara=6, vignette=0.35, saturation=1.05,
           contrast=12)
