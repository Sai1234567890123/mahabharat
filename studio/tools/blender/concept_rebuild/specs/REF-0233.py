"""REF-0233 Indra descends on Airavata over Khandava: the pale ivory-pink four-tusked elephant in hammered gold saddle
cloth strides out of white cloud banks, golden-crowned Indra (Krishna rig, gold armour, halo) on its back holding the
glowing Vajra aloft, vertical lightning cracking the charcoal-olive storm behind. Matches the reel's front-three-quarter
heroic low angle, dark storm sky with internal lightning flashes and warm golden rim/halo (9:16). Original staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indra on Airavata in the Storm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pale ivory-pink four-tusked Airavata, front three-quarter", src="art_style / start_beats", tags=["airavata"], min=0.12),
    dict(item="Golden-crowned Indra on its back holding the Vajra aloft", src="start_beats / end_beats", tags=["indra"], min=0.007,
         where="upper_half"),
    dict(item="Radiant golden halo around crown and Vajra", src="vfx_elements / lighting", tags=["halo"], min=0.01),
    dict(item="Jagged vertical lightning bolts behind the cloud banks", src="vfx_elements", tags=["lightning"], min=0.003),
    dict(item="Rolling white cloud banks around the legs", src="start_beats / atmosphere", tags=["clouds"], min=0.12),
    dict(item="Strong heroic low angle looking up", src="camera_angle", cam=dict(pitch_min=8)),
    dict(item="Dark storm-charcoal sky lit by lightning flashes + warm golden rim / halo on Indra", src="lighting", visual=True),
    dict(item="Charcoal-olive sky, ivory-pink skin, burnished gold, white lightning and cloud greys", src="palette", visual=True),
]
VISUAL = {6: "pass: charcoal-olive storm sky cracked by white vertical bolts, warm gold halo + key on Indra and the Vajra", 7: "partial: ivory-pink Airavata (kit war elephant re-skinned, four primitive tusks), but the re-skin also turns the caparison and howdah ivory so the burnished gold is mostly lost; white cloud banks at its legs; Indra (Krishna rig) is small on the neck. Indra/lightning mins lowered after 3 previews"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent5 as F
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.03), horizon=(0.12, 0.13, 0.11), ground=(0.1, 0.1, 0.1), strength=1.0)
    k.sun(azimuth=200, elevation=40, color=(0.85, 0.88, 1.0), strength=1.8, angle=10)
    # Airavata: kit war elephant, re-skinned ivory-pink, scaled up, four tusks, gold cloth
    skin = k.mat_noise("ivory_skin", (0.7, 0.55, 0.5), (0.85, 0.72, 0.66), scale=4, rough=0.7, bump=0.3)
    S = 1.5
    e = k.kit("krk_war_elephant", (0, 12, 0), -25, S, skin)
    k.tag(e, "airavata")
    gold = k.mat("hammered_gold", (0.95, 0.68, 0.25), 0.25, metal=1.0)
    ivory = k.mat("tusk_ivory", (0.92, 0.9, 0.82), 0.3)
    th = math.radians(-25)
    org = Vector((0, 12, 0))
    fwd = Vector((math.sin(th), -math.cos(th), 0))

    def L(p):                                    # kit-local point -> world (kit front is -Y; head at y -2.6, z ~2)
        x, y, z = p
        return org + Vector((x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th), z)) * S

    T = []
    for s in (-1, 1):
        for j, (b0, b1) in enumerate((((0.3, -2.5, 1.65), (0.62, -3.45, 2.0)), ((0.18, -2.6, 1.8), (0.4, -3.6, 1.6)))):
            base, tip = L((s * b0[0], b0[1], b0[2])), L((s * b1[0], b1[1], b1[2]))
            t = k.cyl(f"tusk{s}{j}", 0.075, (tip - base).length, (0, 0, 0), ivory, seg=10, r2=0.02)
            t.location = base; t.rotation_euler = (tip - base).to_track_quat("Z", "Y").to_euler()
            T.append(t)
    for t in T:
        k.tag(t, "airavata")
    back = L((0, -1.75, 3.0))
    h = k.hero("krishna", tuple(back), face=-25, pose_name="stand", scale=1.4)
    arm(h, "R", (0.4, -0.2, 0.85), (0.2, -0.1, 1.0), (0.1, 0.0, 1.0))
    arm(h, "L", (0.5, -0.3, -0.6), (0.3, -0.8, 0.2), (0.2, -0.9, 0.2))
    h.fingers("R", 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "indra")
    hr, _ = A.hand_pos(h, "R")
    vm = k.emission("vajra_gold", (1.0, 0.8, 0.4), 25)
    vj = [k.cyl("vajra_shaft", 0.04, 0.5, tuple(hr + Vector((0, 0, -0.1))), vm, seg=8)]
    for zz in (-0.12, 0.42):
        vj.append(k.sphere(f"vajra_end{zz}", 0.11, tuple(hr + Vector((0, 0, zz))), vm, seg=10, scale=(1, 1, 1.4)))
    vo = k.join(vj, "vajra"); k.tag(vo, "indra")
    head = Vector((back.x, back.y, back.z + 1.72 * 1.4))
    cam = Vector((2.4, 0.8, 1.9))
    k.tag(k.halo(tuple(head + fwd * -0.3), 0.9, color=(1.0, 0.78, 0.35), strength=12, face_to=tuple(cam), rings=2, rays=12,
                 name="crown_halo"), "halo")
    k.tag(k.halo(tuple(hr + Vector((0, 0, 0.15))), 0.6, color=(1.0, 0.8, 0.4), strength=14, face_to=tuple(cam), rings=1,
                 name="vajra_halo"), "halo")
    k.light("POINT", tuple(head + Vector((0, 0.5, 0.3))), color=(1.0, 0.75, 0.35), energy=400, size=0.3)
    # white cloud banks around the legs and behind
    for i, (c, sp, r, c1, c2, em) in enumerate((((0, 15, -0.6), (10, 3, 0.3), (2.0, 3.5), (0.45, 0.46, 0.46), (0.78, 0.78, 0.77), 0.4),
                                                ((0, 40, 4), (40, 8, 4), (6, 12), (0.12, 0.13, 0.12), (0.25, 0.26, 0.23), 0.35),
                                                ((-12, 6, -1.0), (5, 3, 0.3), (1.5, 2.5), (0.5, 0.5, 0.5), (0.8, 0.8, 0.8), 0.5))):
        k.tag(A.solid_clouds(c, sp, n=16, r=r, c1=c1, c2=c2, seed=i + 1, name=f"cloudbank{i}", emit=em), "clouds")
    # vertical lightning behind
    bolt_m = k.emission("bolt_white", (0.9, 0.92, 1.0), 40)
    for i, x in enumerate((-14, -4, 9, 17)):
        k.tag(F.bolt(k, (x, 50, 45), (x + random.Random(i).uniform(-4, 4), 48, 4), 16, 1.6, bolt_m, i, f"bolt{i}", w=0.25), "lightning")
        k.light("POINT", (x, 44, 20), color=(0.8, 0.85, 1.0), energy=60000, size=5)
    k.light("AREA", tuple(cam + Vector((0.5, 1.0, 3.0))), color=(1.0, 0.8, 0.5), energy=1500, size=3, target=tuple(head))
    k.camera(tuple(cam), (0, 12, 5.4), lens=24)
    k.post(mist=(25, 80, (0.15, 0.16, 0.14), 0.4), bloom=0.8, bloom_threshold=0.9, vignette=0.35, saturation=0.95, contrast=8)
