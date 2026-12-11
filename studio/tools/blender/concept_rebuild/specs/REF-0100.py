"""REF-0100 Rangabhoomi: Karna at full draw in the sandstone tournament arena at golden hour, Kavach blazing with Surya
light on his chest, the emerald-trailed arrow already streaking toward a tiny flaring target across the sand, crowded
stands rising behind. Low heroic vertical framing that matches the reel's arena beat (EP01), original staging."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna at Full Draw in the Rangabhoomi, Kavach Ablaze"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna at full draw with his bow", src="start/middle beats", tags=["karna", "bow"], min=0.004),
    dict(item="Kavach chest-armour blazing with Surya light", src="end beats / vfx_elements", tags=["kavach"], min=0.002),
    dict(item="Emerald-green arrow trajectory streak to the target", src="middle beats / vfx_elements", tags=["trail"], min=0.004),
    dict(item="Golden solar flare on the distant target", src="vfx_elements", tags=["target"], min=0.002),
    dict(item="Grand sandstone arena: tiers, pillars, banners", src="art_style / start beats", tags=["arena"], min=0.2),
    dict(item="Crowd packing the stands", src="start/end beats", tags=["crowd"], min=0.005),
    dict(item="Low heroic arena angle", src="camera_angle", cam=dict(z_max=1.3, pitch_min=0)),
    dict(item="Golden-hour sun flooding sandstone, crisp rim on bronze skin, emissive gold bloom", src="lighting / palette", visual=True),
    dict(item="Royal defiance / public triumph", src="atmosphere", visual=True),
]
VISUAL = {7: "partial: warmer low sun now rakes the sandstone and rims his bronze skin, kavach halo and the gold target flare bloom; the sky is still a pale grey-lilac rather than golden", 8: "partial: reads as a public feat with crowd figures on the tiers, but the stands sit low in frame (arena 12.7 % < 20 %) and the emerald trail is a thin line (gate fail)"}


def build(k):
    import bpy
    import random
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.32, 0.38, 0.62), horizon=(1.0, 0.62, 0.3), ground=(0.6, 0.45, 0.3), strength=1.4,
                sun_dir=(0.5, 1.0, 0.25), sun_color=(1.0, 0.75, 0.4), sun_glow=4.0, glow_size=0.12)
    k.sun(azimuth=125, elevation=14, color=(1.0, 0.68, 0.36), strength=7.5, angle=1.0)
    k.ground(size=400, c1=(0.72, 0.55, 0.34), c2=(0.82, 0.66, 0.44), scale=0.3, bump=0.15)
    sand = k.mat_noise("sandstone", (0.78, 0.55, 0.32), (0.62, 0.42, 0.24), scale=0.5, rough=0.8, bump=0.3)
    # square colosseum: stepped tiers on three sides, pillared gallery on top
    P = []
    for side, (cx, cy, rot) in enumerate(((0, 48, 0), (-40, 20, 90), (40, 20, 90))):
        for t in range(6):
            w = 90 if rot == 0 else 70
            sz = (w, 3, 2) if rot == 0 else (3, w, 2)
            off = Vector((0, t * 3, 0)) if rot == 0 else Vector((-(t * 3) if cx < 0 else t * 3, 0, 0))
            P.append(k.box(f"tier{side}_{t}", sz, (cx + off.x, cy + off.y, 1 + t * 2), sand))
        for i in range(14):
            if rot == 0:
                loc = (-42 + i * 6.5, cy + 19, 12 + 5)
            else:
                loc = (cx + (-19 if cx < 0 else 19), -14 + i * 5.5, 12 + 5)
            P.append(k.cyl(f"pil{side}_{i}", 0.8, 10, loc, sand, seg=12))
        P.append(k.box(f"roof{side}", (95, 4, 1.2) if rot == 0 else (4, 80, 1.2),
                       (cx, cy + 19, 22.6) if rot == 0 else (cx + (-19 if cx < 0 else 19), 20, 22.6), sand))
    arena = k.join(P, "arena"); k.tag(arena, "arena")
    # crowd silhouettes on the tiers (cheap instanced soldiers)
    crowd_m = k.mat("crowd_m", (0.25, 0.12, 0.08), rough=0.8)
    rnd = random.Random(3)
    for t in range(1, 6, 2):
        for r in k.soldier_line(-36, 36, 48 + t * 3, 18, kind="krk_pandava_archer" if t % 2 else "krk_kaurava_soldier", m=crowd_m, seed=t,
                                face=0, jitter=1.0, scale=1.6, tag_name="crowd"):
            r.location.z = 2 + t * 2
        for row in k.soldier_line(-14, 40, 0, 10, kind="krk_kaurava_soldier", m=crowd_m, seed=10 + t, jitter=1.0, scale=1.6, tag_name="crowd"):
            row.location = (-40 - t * 3, row.location.x - 14 + 20, 2 + t * 2)
            row.rotation_euler.z = math.radians(90)
    # banners
    sf = k.mat("saffron", (0.95, 0.45, 0.05), rough=0.7); bl = k.mat("royal_blue", (0.05, 0.12, 0.5), rough=0.7)
    for i in range(7):
        k.tag(k.plane(f"banner{i}", 1.4, 4.5, (-36 + i * 12, 66.5, 19), sf if i % 2 else bl, rot=(90, 0, 0)), "arena")
    # target: tiny post across the sand with a golden solar flare
    tgt = Vector((-14.4, 28.8, 1.8))
    k.tag(k.cyl("target_post", 0.15, 1.8, (tgt.x, tgt.y, 0.9), sand, seg=8), "target")
    k.tag(k.halo(tuple(tgt), 1.6, color=(1.0, 0.8, 0.3), strength=14, face_to=(2.3, -1.9, 0.5), rays=12, name="target_flare"), "target")
    # Karna at full draw, aiming across the sand
    f = bpy.context.scene.frame_current
    h = k.hero("karna", (0, 0, 0), face=117, pose_name="bow_full_draw")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    bpy.context.view_layer.update()
    grip, _ = A.hand_pos(h, "L")
    sp = moves.bow_string_point(h)
    # emerald arrow trail from the bow to the target (the shot just loosed, bullet-time)
    em = k.glow_falloff("trail_m", (0.15, 1.0, 0.45), 8, 1.2)
    path = A.bezier(grip, (grip + tgt) / 2 + Vector((0, 0, 0.6)), tgt, n=20)
    tr = k.ribbon("trail", path, [0.015 + 0.15 * math.sin(math.pi * i / 20) for i in range(21)], em, up=(0, 0, 1))
    tr2 = k.ribbon("trail_v", path, [0.015 + 0.15 * math.sin(math.pi * i / 20) for i in range(21)], em, up=(1, 0, 0))
    for o in (tr, tr2):
        o.visible_shadow = False; k.tag(o, "trail")
    k.tag(k.arrow(tuple(path[14]), tuple(path[15]), r=0.015, m=k.mat("arrow_m", (0.1, 0.6, 0.25), rough=0.3)), "trail")
    # Kavach ignition: Surya disc + halo on the chest, kundal sparks at the ears
    chest = h.rig.matrix_world @ h.pb["DEF-spine.003"].head if "DEF-spine.003" in h.pb else Vector((0, 0, 1.35))
    head = h.rig.matrix_world @ h.pb["head"].head if "head" in h.pb else chest + Vector((0, 0, 0.35))
    print("CHEST", chest, "HEAD", head)
    cam = Vector((2.3, -1.9, 0.5))
    k.tag(k.halo(tuple(chest + (cam - chest).normalized() * 0.15), 0.12, color=(1.0, 0.78, 0.3), strength=10, face_to=tuple(cam),
                 rays=8, name="kavach"), "kavach")
    for s in (-1, 1):
        ear = Vector((math.cos(math.radians(117)), math.sin(math.radians(117)), 0))
        k.tag(k.sphere(f"kundal{s}", 0.016, tuple(head + ear * 0.085 * s + Vector((0, 0, 0.06))), k.emission("kundal_m", (1.0, 0.25, 0.1), 30),
                       seg=8), "kavach")
    k.light("AREA", tuple(chest + Vector((0, -0.6, 0.0))), color=(1.0, 0.75, 0.35), energy=30, size=0.3)
    k.light("AREA", (-3, -4, 2), color=(1.0, 0.8, 0.6), energy=250, size=3, target=(0, 0, 1.3))
    k.tag(k.motes((0, 0.5, 0.6), (3, 2, 0.6), n=60, r=(0.005, 0.015), color=(1.0, 0.8, 0.45), strength=4, seed=4, name="dust_motes"),
          "dust")
    k.camera(tuple(cam), (0.1, 0.7, 1.15), lens=28)
    k.post(bloom=0.7, bloom_threshold=1.0, contrast=8, saturation=1.15, vignette=0.25, mist=(20, 120, (1.0, 0.8, 0.55), 0.35))
