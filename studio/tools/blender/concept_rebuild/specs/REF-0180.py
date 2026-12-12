"""REF-0180 (reel: cel-shaded 3v1 martial-arts previs in a grey arena) as a Mahabharata frame: Abhimanyu alone inside
the Chakravyuha, a flat-white previs fighter dodging under a staff sweep while three Maharathis close in, coded warm
peach and cool grey. One rig (Arjuna, standing in for his son Abhimanyu: no Abhimanyu rig exists) posed twice: first
baked as the attackers' strike pose, then re-posed as Abhimanyu. Slate-grey ring of shields and chariot wheels as the
arena, overcast light with one crisp sun for ground shadows, yellow impact dust, black ink outlines. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Abhimanyu vs the Maharathis: cel-shaded 3v1 previs in the Chakravyuha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Flat-white lead fighter (Abhimanyu) dodging at the centre", src="art_style / start_beats",
         tags=["abhimanyu"], min=0.03),
    dict(item="Peach and cool-grey attackers flanking him (3v1)", src="start_beats / palette", tags=["attackers"],
         min=0.03),
    dict(item="Foreground back-to-camera blocker in over-the-shoulder framing", src="middle_beats / camera_angle",
         tags=["blocker"], min=0.05),
    dict(item="Staff and short-blade weapon props", src="blender_tasks / end_beats", tags=["weapons"], min=0.004),
    dict(item="Yellow ground-impact dust puffs and motion accent lines", src="vfx_elements / middle_beats",
         tags=["dust"], min=0.004),
    dict(item="Waist-level medium-wide combat camera", src="camera_angle / shot_scale",
         cam=dict(z_max=1.4, z_min=0.6, lens_max=40)),
    dict(item="Uniform overcast grey previs light with crisp directional ground shadows", src="lighting", visual=True),
    dict(item="Slate-grey arena, white lead, peach and light-grey attackers, crisp black ink lines",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: flat cool-grey overcast fill with one crisp sun, clear hard ground shadows under every fighter",
    7: "pass: slate-grey arena, flat white lead, peach and cool-grey attackers, black ink outlines; Abhimanyu is the Arjuna rig (no Abhimanyu rig), toon re-skin keeps faint texture hatching",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as A5
    from moves import arm
    rnd = random.Random(180)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.58, 0.62), horizon=(0.7, 0.72, 0.74), ground=(0.35, 0.36, 0.38), strength=1.0)
    k.sun(azimuth=35, elevation=50, color=(1.0, 0.98, 0.94), strength=2.2)
    cam = Vector((0.3, -4.5, 1.1))

    # ---------------------------------------------------------------- arena: slate floor, ring of shields and wheels
    slate = k.mat("slate_floor", (0.3, 0.32, 0.35), rough=0.95, spec=0.05)
    k.box("arena_floor", (40, 40, 0.2), (0, 0, -0.1), slate)
    ring_m = A5.toon_mat("ring_wall", (0.3, 0.32, 0.36), flat=0.15, outline_w=0.1)
    wheel_m = A5.toon_mat("ring_wheel", (0.22, 0.23, 0.26), flat=0.1, outline_w=0.1)
    for i in range(22):                                     # Chakravyuha wall: tall shields in a ring behind the fight
        a = math.radians(30 + i * (120 / 21))
        x, y = 7.5 * math.cos(a), 7.5 * math.sin(a) - 0.5
        s = k.box(f"ring_shield{i}", (1.0, 0.2, 3.6), (x, y, 1.8), ring_m)
        s.rotation_euler[2] = a + math.pi / 2
    for i, (x, y) in enumerate(((-3.4, 5.4), (2.4, 6.2), (5.2, 3.8))):    # broken chariot wheels against the wall
        k.wheel((x, y, 1.15), r=1.1, m=wheel_m, rim_m=wheel_m, face=90 - x * 6, name=f"ring_wheel{i}")
    # spear tips above the wall
    spear_m = A5.toon_mat("spear", (0.15, 0.15, 0.17), flat=0.1, outline_w=0.05)
    for i in range(30):
        a = math.radians(32 + i * 4)
        x, y = 7.9 * math.cos(a), 7.9 * math.sin(a) - 0.5
        k.cyl(f"spear{i}", 0.03, rnd.uniform(4.0, 4.8), (x, y, 0), spear_m, seg=6, r2=0.005)

    # ---------------------------------------------------------------- one rig: bake the attackers' strike pose first
    white = A5.toon_mat("abhi_white", (0.92, 0.92, 0.9), flat=0.35, outline_w=0.22)
    peach = A5.toon_mat("att_peach", (0.95, 0.66, 0.5), flat=0.3, outline_w=0.22)
    grey = A5.toon_mat("att_grey", (0.66, 0.69, 0.74), flat=0.3, outline_w=0.22)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="sword_draw", scale=1.0)
    meshes = A5.bake_hero(h)
    # attackers: left (peach, staff), right (grey, blade), foreground blocker (peach, back to camera)
    att = []
    att.append(A5.place_baked(meshes, (-1.15, 1.1, 0), face=-120, name="att_left", m=peach))
    att.append(A5.place_baked(meshes, (1.25, 1.9, 0), face=140, name="att_right", m=grey))
    for r in att:
        for c in r.children:
            k.tag(c, "attackers")
    blk = A5.place_baked(meshes, (1.0, -2.45, 0), face=205, name="blocker", m=peach, scale=(1.0, 1.0, 1.0))
    for c in blk.children:
        k.tag(c, "blocker")

    # Abhimanyu: re-pose the rig as a ducking dodge with sword low, re-key
    h.reset()
    h.move("torso", (0, 0, -0.32))
    h.move("foot_ik.L", (0.32, -0.25, 0)); h.move("foot_ik.R", (-0.3, 0.35, 0))
    h.turn("chest", "X", 34)
    h.turn("head", "X", -14, keep=True)
    arm(h, "R", (0.55, -0.45, -0.3), (0.7, -0.5, 0.1), (0.75, -0.4, 0.2))
    arm(h, "L", (-0.2, -0.7, 0.35), (-0.1, -0.6, 0.75), (0.0, -0.4, 0.9))
    h.fingers("R", 80); h.fingers("L", 30)
    h.key_all(bpy.context.scene.frame_current)
    h.rig.location = (0.1, 0.6, 0)
    h.rig.rotation_euler[2] = math.radians(-20)
    k.set_mat(h.rig, white)
    k.tag(h.rig, "abhimanyu")
    bpy.context.view_layer.update()
    # spiky crest of hair (the lead's silhouette mark)
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    hair_m = A5.toon_mat("abhi_hair", (0.08, 0.07, 0.07), flat=0.05, outline_w=0.05)
    for i in range(7):
        a = math.radians(-60 + i * 20)
        k.tag(k.cyl(f"abhi_spike{i}", 0.05, 0.22, (head.x, head.y + 0.03, head.z + 0.08), hair_m, seg=6, r2=0.0,
                    rot=(10, a * 57.3 * 0.7, 0)), "abhimanyu")

    # ---------------------------------------------------------------- weapons
    wood = A5.toon_mat("staff_wood", (0.45, 0.3, 0.18), flat=0.2, outline_w=0.1)
    steel = A5.toon_mat("blade_steel", (0.85, 0.87, 0.9), flat=0.4, outline_w=0.1)
    W = []
    # staff sweeping low over Abhimanyu's head from the left attacker
    st = A5.beam(k, "staff", (-1.0, 1.0, 1.5), (1.2, 0.3, 1.7), 0.03, 0.03, wood)
    W.append(st)
    # short blades: right attacker raised, Abhimanyu low, blocker held out
    W.append(A5.beam(k, "blade_right", (1.05, 1.6, 1.35), (0.7, 1.0, 2.1), 0.03, 0.006, steel))
    W.append(A5.beam(k, "blade_abhi", (0.75, 0.35, 0.95), (1.25, -0.1, 0.8), 0.03, 0.006, steel))
    W.append(A5.beam(k, "blade_blocker", (0.65, -2.1, 1.2), (0.3, -1.35, 1.45), 0.035, 0.008, steel))
    for o in W:
        k.tag(o, "weapons")

    # ---------------------------------------------------------------- VFX: yellow impact dust + motion accent lines
    dust_m = A5.toon_mat("dust_yel", (1.0, 0.82, 0.25), flat=0.8, outline_w=0.08)
    D = A5.blobs(k, "dust_l", (0.5, 0.45, 0.06), (0.45, 0.25, 0.04), 7, (0.05, 0.11), dust_m, seed=1)
    D2 = A5.blobs(k, "dust_r", (-0.35, 1.0, 0.05), (0.3, 0.2, 0.03), 5, (0.04, 0.09), dust_m, seed=2)
    for o in (D, D2):
        for oo in (o if isinstance(o, (list, tuple)) else [o]):
            k.tag(oo, "dust")
    line_m = k.emission("speed_line", (0.05, 0.05, 0.06), 1.0)
    for i in range(3):                                      # motion accents trailing the staff sweep
        z = 1.8 + i * 0.07
        k.tag(k.ribbon(f"accent{i}", [Vector((-0.9, 1.0, z)), Vector((0.1, 0.7, z + 0.1)), Vector((1.0, 0.4, z + 0.12))],
                       [0.002, 0.008, 0.002], line_m, up=Vector((0, -1, 0))), "dust")

    k.light("AREA", (0, -8, 6), color=(0.95, 0.97, 1.0), energy=600, size=10, target=(0, 0, 1))
    k.camera(tuple(cam), (0.1, 0.8, 1.15), lens=30)
    k.post(posterize=10, ink=0.9, saturation=1.05, contrast=8, vignette=0.15)
