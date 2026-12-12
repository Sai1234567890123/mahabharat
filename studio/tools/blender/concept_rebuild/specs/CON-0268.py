"""CON-0268 Arjuna invoking Shiva's Pashupata: full-body warrior centred between two distant temple shikharas, a golden
trishul in hand, backed by a towering translucent ten-armed spectral form outlined in electric cyan, against a smoky
sunset with drifting embers. Symmetrical low-angle hero framing, anime cel look."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "The Ten-Armed Shadow Behind Arjuna"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body warrior centred in the frame", src="description", tags=["warrior"], min=0.008, where="center"),
    dict(item="Towering translucent ten-armed spectral avatar behind him", src="description / vfx", tags=["avatar"], min=0.12),
    dict(item="Glowing golden trishul held by the warrior", src="lighting", tags=["trishul"], min=0.0015),
    dict(item="Distant temple shikharas either side", src="description / assets (stone_temple_kit)", tags=["temples"], min=0.01),
    dict(item="Warm smoky sunset embers in the air", src="lighting", tags=["embers"], min=0.001),
    dict(item="Symmetrical low-angle hero framing", src="camera_plan", cam=dict(z_max=1.2, pitch_min=10)),
    dict(item="Electric-cyan outline light on the astral giant, golden trishul, smoky sunset embers", src="lighting", visual=True),
    dict(item="Deep crimson silk, charcoal-indigo skin, neon cyan astral energy, fiery orange horizon", src="palette", visual=True),
]
VISUAL = {6: "pass: cyan-rimmed translucent ten-armed giant, golden trishul with readable prongs at Arjuna's side, orange sunset sky with drifting embers; the giant's body is still milky rather than a thin outline and its crown is cropped by the top edge",
          7: "partial: fiery orange horizon, neon cyan astral form, dark warrior; crimson silk only shows as a dark red in his costume and his skin is the Arjuna rig's, not charcoal-indigo (no matching rig). Posterize bands the sky into hard orange steps and rainbow-tints the ground"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(268)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.05, 0.03, 0.09), horizon=(1.0, 0.36, 0.08), ground=(0.08, 0.04, 0.03), strength=1.4,
                sun_dir=Vector((0, 1, 0.06)).normalized(), sun_color=(1.0, 0.45, 0.12), sun_glow=6.0, glow_size=0.12)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.5, 0.2), strength=3.0)
    g = k.ground(c1=(0.08, 0.05, 0.04), c2=(0.18, 0.11, 0.07), scale=1.0, rough=0.9, bump=0.3)
    stone = k.mat_noise("templestone", (0.12, 0.06, 0.05), (0.25, 0.13, 0.08), scale=2, rough=0.85)
    # distant shikharas left and right, plus low temple walls
    for sx in (-1, 1):
        k.tag(k.spire((sx * 17, 48, 0), h=26, r=4.5, m=stone, tiers=10, name=f"shikhara{sx}"), "temples")
        k.tag(k.spire((sx * 30, 62, 0), h=18, r=3.5, m=stone, tiers=8, name=f"shikhara_far{sx}"), "temples")
    k.tag(k.box("wall", (90, 2, 3), (0, 56, 1.5), stone), "temples")
    # the spectral ten-armed form
    sp = a4.spectral_mat("astral", (0.0, 0.85, 1.0), strength=4.5, base=0.0, blend=0.18)
    gold = k.emission("gold", (1.0, 0.7, 0.2), 6.0)
    C = Vector((0, 20, 0))
    A = [k.cyl("av_robe", 4.2, 9.5, tuple(C), sp, seg=24, r2=2.3),
         k.cyl("av_torso", 2.3, 5.0, tuple(C + Vector((0, 0, 9.5))), sp, seg=24, r2=3.1),
         k.sphere("av_shoulders", 1.0, tuple(C + Vector((0, 0, 14.4))), sp, seg=24, scale=(3.8, 1.6, 1.2)),
         k.sphere("av_head", 1.45, tuple(C + Vector((0, 0, 16.9))), sp, seg=24, scale=(0.95, 1.0, 1.15)),
         k.cyl("av_crown", 1.1, 2.8, tuple(C + Vector((0, 0, 18.2))), sp, seg=16, r2=0.25)]
    for sx in (-1, 1):
        sh = C + Vector((sx * 3.2, 0, 14.2))
        for i in range(5):
            a = math.radians(-40 + i * 27)
            el = sh + Vector((sx * math.cos(a) * 4.2, -0.4, math.sin(a) * 4.2))
            a2 = a + math.radians(30)
            wr = el + Vector((sx * math.cos(a2) * 3.6, -0.3, math.sin(a2) * 3.6))
            A.append(a4.tube(k, [sh, el, wr], 0.75, 0.4, sp, name=f"av_arm{sx}_{i}"))
            A.append(k.sphere(f"av_hand{sx}_{i}", 0.6, tuple(wr), sp, seg=12))
            if i in (1, 3):
                A.append(k.halo(tuple(wr + Vector((0, -0.5, 0))), 1.0, color=(1.0, 0.75, 0.3), strength=6, face_to=(0, 0, 1), rings=1,
                                name=f"av_disc{sx}_{i}"))
            elif i == 4:
                A.append(k.cyl(f"av_blade{sx}", 0.12, 3.2, tuple(wr), gold, seg=6, r2=0.01))
    A.append(k.sphere("av_eye", 0.18, tuple(C + Vector((0, -1.4, 17.4))), gold, seg=10, scale=(0.6, 0.6, 1.3)))
    A.append(k.halo(tuple(C + Vector((0, 1.5, 16.5))), 4.2, color=(0.0, 0.8, 1.0), strength=5, face_to=(0, 0, 1), rings=2,
                    name="av_halo"))
    for o in A:
        k.tag(o, "avatar")
    # Arjuna, full figure, trishul planted at his right hand, crimson silk sash
    hp = Vector((0, 6.5, 0))
    h = k.hero("arjuna", tuple(hp), face=0, pose_name="braced", tag_name="warrior")
    bpy.context.view_layer.update()
    t = a4.trishul(k, (hp.x - 0.55, hp.y - 0.15, 0), 2.6, gold)
    k.tag(t, "trishul")
    k.light("POINT", (hp.x - 0.6, hp.y - 0.6, 2.2), color=(1.0, 0.7, 0.3), energy=120, size=0.2)
    k.light("AREA", (1.0, -1.5, 2.5), color=(1.0, 0.45, 0.35), energy=1400, size=2, target=(0, 6.5, 1.2))
    k.light("AREA", (0, 14, 6), color=(0.0, 0.8, 1.0), energy=1500, size=6, target=(0, 7.5, 1))
    # drifting sunset embers and smoke
    k.tag(k.motes((0, 10, 4), (12, 6, 4), n=260, r=(0.02, 0.05), color=(1.0, 0.45, 0.1), strength=12, seed=2, name="embers"), "embers")
    k.camera((0.0, 0.0, 0.7), (0.0, 16, 6.2), lens=20)
    k.post(mist=(20, 70, (0.55, 0.22, 0.12), 0.4), posterize=10, ink=0.85, vignette=0.3, contrast=10, saturation=1.15)
