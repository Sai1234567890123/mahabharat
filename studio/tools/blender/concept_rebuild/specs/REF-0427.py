"""REF-0427 middle beat as a Mahabharata frame (9:16): Raas-leela rehearsal in a Vrindavan garden. Two dancers in
matching dark charcoal costumes hold the same deep aramandi half-squat with Krishna's flute mudra, side by side on a
fresh green lawn, a crisp white marble chhatri pavilion and a dark olive tree line behind. Locked-off eye-level wide
shot, flat overcast daylight, no VFX. Live-action photoreal look. (One rig: the Krishna rig is posed once and the
second dancer is a baked copy, `_agent2.bake_hero`.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Raas-leela rehearsal on the Vrindavan lawn"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two dancers in matching dark outfits, full body head to toe", src="start_beats / shot_scale", tags=["dancers"], min=0.04, where="center"),
    dict(item="Fresh green lawn ground plane clearly visible", src="shot_scale / palette", tags=["lawn"], min=0.15, where="bottom"),
    dict(item="Crisp white background sculpture", src="palette", tags=["sculpture"], min=0.01),
    dict(item="Deep olive tree line behind", src="palette / lighting", tags=["trees"], min=0.08),
    dict(item="Locked-off eye-level wide shot", src="camera_angle", cam=dict(z_max=1.8, lens_max=40)),
    dict(item="Synchronized deep aramandi squat with flute mudras", src="middle_beats / blender_tasks", visual=True),
    dict(item="Flat even overcast daylight with soft shadows, zero VFX", src="lighting / vfx_elements", visual=True),
]
VISUAL = {
    5: "partial: both dancers hold the same wide-kneed half-squat with a bamboo flute across the hands, synchronized; the squat is shallower than a true aramandi and the flute sits at chest height, not the lips. Costume stays the rig's darkened red/gold (multiply tint), not charcoal polka dots; skin goes blue-grey",
    6: "pass: flat grey overcast sky, soft even light on lawn, trees and white chhatri, no post VFX",
}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2 as a2
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.6, 0.64, 0.68), horizon=(0.82, 0.84, 0.85), ground=(0.2, 0.24, 0.14), strength=1.2)
    k.sun(azimuth=40, elevation=60, color=(1.0, 0.98, 0.95), strength=0.5, angle=30)
    g = k.ground(size=300, c1=(0.12, 0.25, 0.05), c2=(0.18, 0.32, 0.08), scale=0.6, bump=0.2)
    k.tag(g, "lawn")
    gr = k.grass((0, 11), (8, 6), n=5000, h=(0.03, 0.08), m=k.mat("lawn_m", (0.14, 0.3, 0.06), rough=0.9), seed=7)
    k.tag(gr, "lawn")
    olive = k.mat_noise("olive", (0.05, 0.08, 0.03), (0.1, 0.13, 0.05), scale=5, rough=0.85, bump=0.5)
    tl = a1.canopy_blobs(k, (0, 24), (22, 3), 40, r=(2.5, 4.5), m=olive, seed=3, name="treeline", z=1.5)
    k.displace(tl, strength=0.5, size=0.8, seed=2)
    trunks = [k.cyl(f"trunk{i}", 0.25, 3.0, (-18 + i * 4.5, 22.5, 0), k.mat("bark", (0.08, 0.06, 0.04)), seg=8) for i in range(9)]
    k.tag([tl] + trunks, "trees")
    # white marble chhatri (sculptural pavilion) behind the dancers
    marble = k.mat("marble", (0.85, 0.85, 0.83), rough=0.35)
    P = [k.box("ch_plinth", (2.6, 2.6, 0.5), (2.6, 15, 0.25), marble)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(k.cyl(f"ch_col{sx}{sy}", 0.12, 2.2, (2.6 + sx * 1.0, 15 + sy * 1.0, 0.5), marble, seg=12))
    P.append(k.box("ch_slab", (2.8, 2.8, 0.25), (2.6, 15, 2.82), marble))
    P.append(k.sphere("ch_dome", 1.1, (2.6, 15, 2.95), marble, seg=24, scale=(1, 1, 0.85)))
    P.append(k.cyl("ch_final", 0.05, 0.6, (2.6, 15, 3.85), marble, seg=8))
    ch = k.join(P, "chhatri")
    k.tag(ch, "sculpture")
    # dancer: deep aramandi half-squat + flute mudra, then baked copy
    h = k.hero("krishna", (-0.75, 6.0, 0), face=25, pose_name="stand", tag_name="dancers")
    h.move("torso", (0, 0, -0.28))
    h.move("foot_ik.L", (0.22, 0.05, 0)); h.move("foot_ik.R", (-0.22, 0.05, 0))
    a1.flute_pose(h)
    a2.tint_hero(h, (0.22, 0.22, 0.25), fac=0.7, blend="MULTIPLY")
    fl = a1.flute(k, h, k.mat("bamboo", (0.55, 0.42, 0.2), rough=0.5))
    if fl is not None:
        k.tag(fl, "dancers")
    bpy.context.view_layer.update()
    meshes = a2.bake_hero(h)
    cp = a2.place_baked(meshes, (0.85, 6.3, 0), face=0, name="dancer2")
    k.tag(cp, "dancers")
    if fl is not None:
        f2 = fl.copy(); bpy.context.scene.collection.objects.link(f2)
        f2.location = fl.location + __import__("mathutils").Vector((1.6, 0.3, 0))
        k.tag(f2, "dancers")
    k.camera((0.2, 0.9, 1.3), (0.2, 8, 0.95), lens=32)
    k.post(vignette=0.12, saturation=1.0, contrast=4)
