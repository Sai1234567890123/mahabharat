"""CON-0035 Symmetrical Multi-Arm Vishwaroopa Unfold: Krishna as a black silhouette, dead centre, six luminous arms
unfolding from his shoulders in mirrored pairs, against stark vertical bars of white light in a dark fogged temple
hall; an emerald floor portal glows under his feet and a thin white lightning arc cracks behind his torso.
No multi-arm rig exists: the six arms are emissive primitives on the rigged hero's silhouette."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Symmetrical Multi-Arm Vishwaroopa Unfold"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Single dark silhouette dead centre", src="description", tags=["krishna"], min=0.03, where="center"),
    dict(item="Six luminous arms unfolding in mirrored pairs", src="description / assets (multi-arm deity rig)", tags=["arms"], min=0.012),
    dict(item="Stark vertical pillars of light behind", src="description / assets (vertical light bars)", tags=["bars"], min=0.04),
    dict(item="Glowing emerald floor portal underfoot", src="style lighting / vfx_elements", tags=["portal"], min=0.008),
    dict(item="Brief white lightning arc behind the torso", src="style vfx_elements", tags=["lightning"], min=0.002),
    dict(item="Locked symmetrical frontal medium-wide", src="camera_plan / style camera_angle", cam=dict(pitch_min=-6, pitch_max=6, lens_min=28, lens_max=50)),
    dict(item="Crisp monochrome backlight with subtle fog", src="lighting_plan", visual=True),
    dict(item="Pure black, gunmetal grey, white light and saturated emerald; hypnotic austere stillness", src="palette / vfx", visual=True),
]
VISUAL = {6: "pass: stark white light bars backlight the pure-black silhouette, a hard top spot and light grey fog; the emerald portal adds the only colour", 7: "partial: black, gunmetal, white and emerald match, but the six luminous arms are mint-glow primitive tubes with ball hands that read more like bones than divine arms (no multi-arm rig); the lightning arc is a thin white scribble"}


def build(k):
    import bpy
    import math
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.002, 0.003), horizon=(0.01, 0.012, 0.014), strength=1.0)
    floor = k.mat("gunmetal_floor", (0.03, 0.033, 0.036), 0.18, metal=0.6)
    k.tag(k.plane("floor", 60, 60, (0, 10, 0), floor), "floor")
    k.tag(k.box("back_wall", (40, 0.5, 20), (0, 14, 10), k.mat("back_wall_m", (0.01, 0.01, 0.012), 0.7)), "wall")

    bar_m = k.emission("light_bar", (0.92, 0.97, 1.0), 6.0)
    for i, x in enumerate((-5.6, -3.4, -1.3, 1.3, 3.4, 5.6)):
        b = k.box(f"bar{i}", (0.35 if abs(x) > 2 else 0.28, 0.2, 14), (x, 13.5, 7), bar_m)
        b.visible_shadow = False
        k.tag(b, "bars")
        k.light("POINT", (x, 12.6, 3.5), color=(0.9, 0.95, 1.0), energy=250, size=0.5)
    k.light("SPOT", (0, 8.5, 9), color=(0.9, 0.95, 1.0), energy=1200, size=0.4, target=(0, 6, 1.5), spot=25)   # hard top rim

    hc = Vector((0, 6, 0))
    blk = k.emission("silhouette_black", (0, 0, 0), 0.0)
    h = k.hero("krishna", tuple(hc), face=0, pose_name="mudra", silhouette=blk)
    bpy.context.view_layer.update()
    sh = {s: A.bone_pt(h, [f"upper_arm_fk.{s}"]) for s in "LR"}
    print("CON-0035 shoulders", {s: tuple(round(c, 2) for c in v) for s, v in sh.items()})

    arm_m = k.emission("arm_glow", (0.75, 1.0, 0.9), 3.5)
    halo_m = k.glow_falloff("arm_halo", (0.3, 1.0, 0.65), 1.2, 2.0)
    arms = []
    # (upper dir, forearm dir) for his left side; mirrored for the right
    pairs = (((0.75, -0.1, 0.65), (0.35, -0.05, 0.95)),     # raised high in a V
             ((1.0, -0.15, 0.05), (0.85, -0.25, 0.45)),     # level, forearms lifting
             ((0.8, -0.2, -0.55), (0.7, -0.45, -0.1)))      # low, reaching forward (the punch reach)
    for j, (u, f) in enumerate(pairs):
        for s in "LR":
            sx = 1 if s == "L" else -1
            p0 = sh[s] + Vector((sx * 0.05, -0.12 - 0.03 * j, -0.05 * j))
            p1 = p0 + Vector((sx * u[0], u[1], u[2])).normalized() * 0.42
            p2 = p1 + Vector((sx * f[0], f[1], f[2])).normalized() * 0.38
            a = A.limb(k, p0, p1, p2, arm_m, r=0.06, name=f"arm{j}{s}")
            a.visible_shadow = False
            arms.append(a)
            g = k.ribbon(f"arm_halo{j}{s}", [p0, p1, p2], [0.16, 0.14, 0.1], halo_m, up=(0, 1, 0))
            g.visible_shadow = False
            k.tag(g, "arm_halo")
    for a in arms:
        k.tag(a, "arms")

    P = [k.torus("portal_ring", 1.3, 0.05, (hc.x, hc.y, 0.03), k.emission("portal_em", (0.1, 1.0, 0.45), 6.0), seg=96, minor=8,
                 scale=(1, 1, 0.3)),
         k.torus("portal_ring2", 0.95, 0.025, (hc.x, hc.y, 0.03), k.emission("portal_em2", (0.4, 1.0, 0.7), 5.0), seg=96, minor=6,
                 scale=(1, 1, 0.3))]
    for o in P:
        o.visible_shadow = False
        k.tag(o, "portal")
    pg = k.sphere("portal_glow", 1.5, (hc.x, hc.y, 0.0), k.glow_falloff("portal_glow_m", (0.1, 1.0, 0.45), 1.4, 2.0), seg=32,
                  scale=(1, 1, 0.18))
    pg.visible_shadow = False
    k.tag(pg, "portal_glow")
    k.light("POINT", (0, hc.y - 0.6, 0.2), color=(0.1, 1.0, 0.45), energy=120, size=0.4)

    bolt = A.bolt(k, (-0.9, hc.y + 0.9, 2.3), (0.8, hc.y + 0.9, 1.1), k.emission("bolt_m", (0.95, 0.97, 1.0), 8.0), width=0.08,
                  jag=0.14, segs=12, seed=4, branches=3, name="lightning", up=(0, 1, 0))
    k.tag(bolt, "lightning")

    k.camera((0, 1.4, 1.25), (0, hc.y, 1.3), lens=35)
    k.post(mist=(5, 18, (0.12, 0.14, 0.15), 0.35), bloom=0.6, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=12)
