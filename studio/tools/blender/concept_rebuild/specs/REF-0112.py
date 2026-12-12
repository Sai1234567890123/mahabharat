"""REF-0112 Hybrid blocking clash (9:16): Karna vs Arjuna as 3D blocking mannequins on a dark charcoal studio floor
(glossy copper rig = Karna, metallic blue primitive mannequin = Arjuna), the copper fighter's punch meeting the blue
fighter's forearm block in a tight side-profile clash, overlaid with 2D-style FX: undulating crimson aura, radial
white/cobalt clash starburst, jagged cyan and gold lightning and billowing floor dust. Beat 067-077 of the reel."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Mannequin Clash: Copper vs Blue Impact Frame"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Glossy copper blocking mannequin (Karna) throwing the punch", src="art_style / start_beats", tags=["copper"], min=0.04),
    dict(item="Metallic blue blocking mannequin (Arjuna) blocking it", src="art_style / end_beats", tags=["blue"], min=0.04),
    dict(item="Radial clash starburst at the fists", src="vfx_elements / end_beats", tags=["starburst"], min=0.02),
    dict(item="Jagged cyan / gold lightning bolts", src="vfx_elements", tags=["lightning"], min=0.006),
    dict(item="Undulating crimson aura round the copper fighter", src="start_beats / vfx_elements", tags=["aura"], min=0.02),
    dict(item="Minimal dark studio floor with billowing dust", src="art_style / vfx_elements", tags=["dust"], min=0.01),
    dict(item="Tight side-profile clash framing near eye level", src="shot_scale / camera_angle", cam=dict(pitch_max=10, pitch_min=-10, lens_min=28)),
    dict(item="Charcoal grey, glossy copper-peach vs metallic blue, crimson aura, cyan/gold lightning, cobalt/white flash", src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: copper Karna punch into a blue primitive mannequin block with white/cobalt starburst, cyan and gold bolts and crimson aura on charcoal; the copper reads pale peach, the blue mannequin is crude and half hidden by FX, and bloom washes the lower floor pink-violet"}


def build(k):
    import random
    from mathutils import Vector
    import moves
    import _agent2 as A
    rnd = random.Random(12)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.025), horizon=(0.05, 0.05, 0.055), ground=(0.03, 0.03, 0.03), strength=1.0)
    k.plane("floor", 40, 40, (0, 0, 0), k.mat("floor_m", (0.06, 0.06, 0.065), rough=0.7))
    k.plane("cyc", 40, 20, (0, 8, 10), k.emission("cyc_m", (0.035, 0.035, 0.04), 1.0), rot=(90, 0, 0))
    # copper mannequin: Karna rig, glossy copper override, straight right punch toward +X
    copper = k.mat("copper_m", (0.95, 0.55, 0.38), rough=0.18, metal=1.0)

    def punch(h):
        moves.arm(h, "R", (0.15, -1, -0.05), (0.0, -1, 0.05), (0, -1, 0))
        moves.arm(h, "L", (0.3, 0.2, -0.6), (0.2, -0.7, 0.6), (0.1, -0.6, 0.7))
        h.move("torso", (0, -0.1, -0.12))
        h.move("foot_ik.L", (0.12, -0.35, 0)); h.move("foot_ik.R", (-0.1, 0.35, 0))
        h.fingers("R", 90); h.fingers("L", 90)
    k.POSES["mq_punch"] = punch
    h = k.hero("karna", (-0.95, 0, 0), face=90, pose_name="mq_punch", tag_name="copper", silhouette=copper)
    fist, _ = A.hand_pos(h, "R")
    # blue mannequin from primitives, facing -X, left forearm raised across to block
    blue = k.mat("blue_m", (0.25, 0.45, 0.85), rough=0.15, metal=1.0)
    bx = fist.x + 0.75
    B = [k.sphere("b_head", 0.12, (bx + 0.05, 0, 1.68), blue, seg=20, scale=(1, 0.9, 1.15)),
         k.cyl("b_neck", 0.05, 0.12, (bx + 0.05, 0, 1.48), blue, seg=12),
         k.sphere("b_chest", 0.2, (bx + 0.05, 0, 1.3), blue, seg=20, scale=(0.75, 1.1, 1.2)),
         k.sphere("b_pelvis", 0.16, (bx + 0.08, 0, 0.95), blue, seg=20, scale=(0.8, 1.1, 0.8))]
    for s, (dx, lean) in ((-1, (0.25, 12)), (1, (-0.2, -10))):
        B.append(k.cyl(f"b_thigh{s}", 0.07, 0.45, (bx + 0.08 + dx * 0.45, s * 0.1, 0.48), blue, seg=12, rot=(0, lean, 0)))
        B.append(k.cyl(f"b_shin{s}", 0.055, 0.46, (bx + 0.08 + dx * 0.9, s * 0.1, 0.02), blue, seg=12, rot=(0, lean * 0.6, 0)))
    # blocking forearm: upper arm out, forearm vertical across the incoming fist
    def limb(name, p0, p1, r):
        p0, p1 = Vector(p0), Vector(p1)
        c = k.cyl(name, r, (p1 - p0).length, (0, 0, 0), blue, seg=12)
        c.location = p0
        c.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        return c
    sh = Vector((bx + 0.05, -0.18, 1.42))
    el = Vector((fist.x + 0.25, -0.25, 1.15))
    hd = Vector((fist.x + 0.1, -0.22, fist.z + 0.3))
    B += [limb("b_upper", sh, el, 0.05), limb("b_fore", el, hd, 0.045), k.sphere("b_fist", 0.06, tuple(hd), blue, seg=12)]
    sh2 = Vector((bx + 0.05, 0.18, 1.42))
    B += [limb("b_upper2", sh2, sh2 + Vector((-0.1, 0.05, -0.3)), 0.05), limb("b_fore2", sh2 + Vector((-0.1, 0.05, -0.3)), sh2 + Vector((-0.35, 0.0, -0.15)), 0.045)]
    k.tag(k.join(B, "blue_mannequin"), "blue")
    cam = Vector((fist.x - 0.1, -3.7, 1.2))
    clash = fist + Vector((0.08, -0.05, 0.05))
    # radial starburst at the clash (white core spikes + cobalt outer spikes)
    S = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.08, 0.08)
        L = rnd.uniform(0.25, 0.75) * (1.4 if i % 3 == 0 else 1.0)
        d = Vector((math.cos(a), 0, math.sin(a)))
        S.append(k.ribbon(f"burst{i}", [clash, clash + d * L], [0.05, 0.0], k.emission("burst_w", (1, 1, 1), 8), up=(0, 1, 0)))
        S.append(k.ribbon(f"burstc{i}", [clash + d * 0.2, clash + d * L * 1.3], [0.035, 0.0], k.emission("burst_c", (0.2, 0.4, 1.0), 8), up=(0, 1, 0)))
    S.append(k.sphere("burst_core", 0.08, tuple(clash), k.emission("burst_core_m", (1, 1, 1), 25), seg=16))
    so = k.join(S, "starburst"); so.visible_shadow = False
    so.location.y -= 0.25
    k.tag(so, "starburst")
    k.light("POINT", tuple(clash + Vector((0, -0.4, 0))), color=(0.6, 0.8, 1.0), energy=120, size=0.1)
    # lightning: cyan forks crackling off the clash, gold spear bolt above
    for i in range(4):
        a = math.radians(30 + 85 * i + rnd.uniform(-15, 15))
        end = clash + Vector((math.cos(a), -0.3, math.sin(a))) * rnd.uniform(1.0, 1.6)
        k.tag(A.bolt(tuple(clash), tuple(end), n=10, amp=0.12, width=0.04, color=(0.4, 0.95, 1.0), strength=25, seed=i, name=f"cyan{i}", branches=2), "lightning")
    k.tag(A.bolt((clash.x - 0.6, -0.3, 3.4), (clash.x + 0.2, -0.3, 2.0), n=12, amp=0.15, width=0.06, color=(1.0, 0.8, 0.2), strength=25, seed=9, name="gold"), "lightning")
    # crimson aura licking up round the copper fighter
    hx = h.rig.location.x
    for i in range(7):
        x0 = hx - 0.5 + i * 0.16
        pts = [Vector((x0 + 0.06 * math.sin(t * 1.3 + i), 0.3, 0.1 + t * 0.26 * (0.8 + 0.4 * ((i * 5) % 3) / 2))) for t in range(8)]
        for o in A.flame_ribbon(pts, 0.22, layers=((1.0, 0.5, 0.4, 5, 0.3), (0.9, 0.05, 0.05, 3, 0.75), (0.5, 0.0, 0.02, 1.5, 1.0)),
                                name=f"aura{i}", up=(0, 1, 0)):
            k.tag(o, "aura")
    k.light("AREA", (hx, -1.2, 1.2), color=(1.0, 0.1, 0.05), energy=150, size=1.5, target=(hx, 0, 1.0))
    # studio 3-point speculars
    k.light("AREA", (-3, -3, 4), color=(1, 0.95, 0.9), energy=500, size=2, target=(0, 0, 1.2))
    k.light("AREA", (3, 2, 3), color=(0.6, 0.75, 1.0), energy=400, size=2, target=(0, 0, 1.2))
    # floor dust
    for i in range(10):
        p = (clash.x + rnd.uniform(-1.6, 1.6), rnd.uniform(-0.3, 0.8), 0.1)
        d = k.sphere(f"dust{i}", rnd.uniform(0.25, 0.5), p, k.glow_falloff(f"dust_m{i}", (0.6, 0.55, 0.5), 0.6, 1.8), seg=16, scale=(1.6, 1, 0.6))
        d.visible_shadow = False
        k.tag(d, "dust")
    k.camera(tuple(cam), (clash.x - 0.1, 0, 1.3), lens=30)
    k.post(bloom=0.6, posterize=10, ink=0.8, saturation=1.15, contrast=10, vignette=0.3)
