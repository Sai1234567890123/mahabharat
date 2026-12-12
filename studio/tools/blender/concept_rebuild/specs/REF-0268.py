"""REF-0268 Archery look-dev beauty frame: Arjuna (rig) in a mid-air leaping full-draw pose, body tilted on the
diagonal, rendered in Cycles on pure black with a warm bronze-amber key and hard rim light; the bow and bowstring
glow molten gold and star-flare sparkles run along the arrow shaft. Low hero angle (turntable beauty)."""
TITLE = "Mid-air full draw on black: molten gold bow, bronze chiaroscuro"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Full-body mid-air leaping archery pose", src="middle_beats", tags=["archer"], min=0.08, where="center"),
    dict(item="Emissive golden bow and bowstring", src="end_beats / vfx_elements", tags=["gold_bow"], min=0.008),
    dict(item="Star-flare sparkles along the arrow", src="end_beats / vfx_elements", tags=["sparks"], min=0.002),
    dict(item="Pure obsidian black background", src="lighting / palette", tags=["void"], min=0.5),
    dict(item="Low-hero angle", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Sculptural warm bronze-amber key/rim chiaroscuro on black", src="lighting", visual=True),
    dict(item="Bronze skin, saffron-terracotta dhoti, molten gold bow/sparks, pure black", src="palette", visual=True),
]
VISUAL = {5: "pending", 6: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector, Euler
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    k.tag(k.plane("void", 60, 60, (0, 15, 0), k.mat("black", (0.0, 0.0, 0.0), rough=1.0, spec=0.0), rot=(90, 0, 0)), "void")
    h = k.hero("arjuna", (0, 0, 1.2), -70, "bow_full_draw")
    k.tag(h.rig, "archer")
    # leap: tilt the whole body back on the diagonal, aiming up-left
    h.rig.rotation_euler = Euler((math.radians(0), math.radians(-28), math.radians(-70)))
    import bpy
    bpy.context.view_layer.update()
    lh, rh = S.hand_pos(h, "L"), S.hand_pos(h, "R")
    gold = k.emission("molten_gold", (1.0, 0.72, 0.25), 12)
    d = (lh - rh).normalized()
    bw = k.bow((0, 0, 0), h=1.8, m=gold, string_m=gold, draw=(lh - rh).length * 0.8)
    bw.location = lh
    bw.rotation_euler = (-d).to_track_quat("X", "Z").to_euler()
    k.tag(bw, "gold_bow")
    ar = k.arrow(tuple(rh), tuple(lh + d * 0.7), r=0.012, m=k.mat("shaft", (0.5, 0.3, 0.1), rough=0.4),
                 head_m=gold)
    k.tag(ar, "gold_bow")
    # star-flare sparkles along the arrow + a few around the bow
    rnd = random.Random(3)
    sm = k.emission("spark", (1.0, 0.85, 0.5), 40)
    P = []
    for i in range(14):
        t = rnd.uniform(0, 1.3)
        c = rh + (lh + d * 0.7 - rh) * t + Vector([rnd.uniform(-0.08, 0.08) for _ in range(3)])
        s = rnd.uniform(0.04, 0.12)
        for ax in ((1, 0, 0), (0, 0, 1)):
            a = Vector(ax) * s
            P.append(k.ribbon(f"fl{i}{ax[0]}", [c - a, c, c + a], [0.0, s * 0.18, 0.0], sm, up=(0, 1, 0)))
    P.append(S.embers(k, tuple(lh), (0.5, 0.2, 0.7), n=40, color=(1.0, 0.75, 0.35), strength=25, seed=2, name="bowdust"))
    S.tag_all(k, P, "sparks")
    tgt = h.rig.location + Vector((0, 0, 1.0))
    k.light("AREA", (3.5, -3.0, 3.0), color=(1.0, 0.62, 0.3), energy=700, size=1.5, target=tuple(tgt))
    k.light("AREA", (-2.5, 3.0, 3.5), color=(1.0, 0.7, 0.35), energy=1200, size=0.8, target=tuple(tgt))
    k.light("AREA", (2.5, 3.5, 0.5), color=(1.0, 0.5, 0.2), energy=500, size=0.8, target=tuple(tgt))
    k.light("POINT", tuple(lh + Vector((0, -0.3, 0))), color=(1.0, 0.7, 0.3), energy=40, size=0.3)
    k.camera((0.3, -5.2, 0.8), (0, 0, 2.0), lens=40)
    k.post(bloom=0.9, bloom_threshold=0.9, contrast=12, saturation=1.05, vignette=0.3)
