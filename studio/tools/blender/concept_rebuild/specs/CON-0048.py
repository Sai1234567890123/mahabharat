"""CON-0048 2-Frame Graphic Outline Impact Cut (Kurukshetra, Karna vs Arjuna). The F2 impact frame of the smash cut:
the golden-hour rooftop is gone, Karna at the peak of his roar/strike is a pitch-black silhouette on a black void,
traced by vibrating jagged vermilion and white contours, a few neon RGB glitch lines and frozen crimson leaves."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "2-Frame Graphic Outline Impact Cut"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero silhouette at the peak of his roar / strike, centred", src="description", tags=["karna"], min=0.03, where="center"),
    dict(item="Glowing vermilion jagged contour tracing the silhouette", src="description / lighting_plan", tags=["outline_red"], min=0.01),
    dict(item="White jagged contour vibrating around it", src="description / animation", tags=["outline_white"], min=0.006),
    dict(item="Neon RGB 2D glitch lines", src="style vfx_elements", tags=["glitch"], min=0.002),
    dict(item="Autumn crimson leaves frozen mid-drift (carried over from F1)", src="style palette / vfx", tags=["leaves"], min=0.001),
    dict(item="Snap smash cut framing: eye-level medium-wide on the hero", src="camera_plan / shot_scale", cam=dict(z_max=2.0, lens_min=28)),
    dict(item="Pitch-black void with zero midtones; only the emissive edge pass glows", src="lighting_plan / palette", visual=True),
    dict(item="Graphic 2D anime punch: harsh, flat, high-contrast outline art", src="art_style / atmosphere", visual=True),
]
# outline mins are low on purpose: they are thin line art around a ~2.3 m figure
VISUAL = {6: "pass: near-black void with no midtones; only the jagged vermilion/white contours and neon glitch lines glow",
          7: "pass: harsh flat high-contrast outline art, Karna a black silhouette mid-strike traced by vibrating jagged lines; crimson leaves barely read"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent2 as B
    from moves import arm
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.004, 0.0, 0.0), ground=(0.0, 0.0, 0.0), strength=0.2)
    # deep crimson radial falloff behind the figure so the void is not dead black
    bk = k.disc("backdrop", 5.5, (0, 3.0, 1.2), k.glow_falloff("backdrop_m", (0.35, 0.03, 0.01), 0.6, 1.2), rot=(90, 0, 0), seg=64)
    bk.visible_shadow = False
    k.tag(bk, "backdrop")

    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", tag_name="karna")
    arm(h, "R", (0.25, -0.15, 1.0), (0.1, -0.2, 1.0), (0.05, -0.1, 1.0))
    arm(h, "L", (1.0, -0.4, 0.15), (1.0, -0.6, 0.3), (1.0, -0.5, 0.3))
    h.turn("head", "X", -16)
    h.fingers("R", 85); h.fingers("L", 20)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    B.reskin_hero(h, A.rim_outline_mat("karna_edge", rim=(1.0, 0.18, 0.03), edge=(1.0, 0.95, 0.88), strength=5.0,
                                       lo=0.5, mid=0.66, hi=0.8))

    # contour loop around the silhouette from bone points (camera looks along +Y: screen x = world x)
    names = [("foot_ik.R", "head"), ("thigh_fk.R", "tail"), ("thigh_fk.R", "head"), ("upper_arm_fk.R", "head"),
             ("upper_arm_fk.R", "tail"), ("hand_fk.R", "tail"), ("head", "tail"), ("upper_arm_fk.L", "head"),
             ("upper_arm_fk.L", "tail"), ("hand_fk.L", "tail"), ("thigh_fk.L", "head"), ("thigh_fk.L", "tail"),
             ("foot_ik.L", "head")]
    pts = []
    for n, e in names:
        p = A.bone_pt(h, [n], e)
        if p is not None:
            pts.append(Vector(p))
    cx = sum(p.x for p in pts) / len(pts)
    cz = sum(p.z for p in pts) / len(pts)

    def loop(off, y):
        out = []
        for i in range(len(pts) - 1):
            for t in (0.0, 0.33, 0.66):
                p = pts[i].lerp(pts[i + 1], t)
                d = Vector((p.x - cx, 0, (p.z - cz) * 0.6))
                d = d.normalized() if d.length > 1e-3 else Vector((0, 0, 1))
                out.append(Vector((p.x, y, p.z)) + d * off)
        out.append(Vector((pts[-1].x, y, pts[-1].z)))
        return out

    red = k.emission("jag_red", (1.0, 0.2, 0.03), 5.0)
    white = k.emission("jag_white", (1.0, 0.96, 0.9), 4.0)
    for j, (off, w, amp) in enumerate(((0.16, 0.06, 0.07), (0.34, 0.045, 0.12))):
        k.tag(A.jag_stroke(k, loop(off, -0.5 - j * 0.05), w, red, amp=amp, seed=3 + j, name=f"jag_red{j}"), "outline_red")
    for j, (off, w, amp) in enumerate(((0.24, 0.035, 0.09), (0.5, 0.03, 0.16))):
        k.tag(A.jag_stroke(k, loop(off, -0.55 - j * 0.05), w, white, amp=amp, seed=11 + j, name=f"jag_white{j}"), "outline_white")

    # neon RGB glitch lines: short horizontal offset bars across the frame
    import random
    rnd = random.Random(7)
    cols = [(0.1, 1.0, 0.9), (1.0, 0.1, 0.7), (0.3, 0.5, 1.0)]
    for i in range(14):
        z = rnd.uniform(0.0, 2.6)
        x0 = rnd.uniform(-2.6, 1.5)
        L = rnd.uniform(0.4, 1.4)
        g = k.ribbon(f"glitch{i}", [(x0, -0.9, z), (x0 + L, -0.9, z)], [0.025, 0.025],
                     k.emission(f"glitch_m{i}", cols[i % 3], 3.0), up=(0, -1, 0))
        k.tag(g, "glitch")
    lv = A.leaves(k, (0, -1.2, 1.3), (2.4, 0.4, 1.3), n=26, size=0.09, seed=4)
    k.tag(lv, "leaves")
    k.light("POINT", (1.5, -2.5, 2.5), color=(1.0, 0.4, 0.2), energy=60, size=0.5)   # just enough to read the leaves

    k.camera((0, -6.2, 1.15), (0, 0, 1.2), lens=35, roll=-4)
    k.post(bloom=0.35, bloom_threshold=1.2, posterize=8, vignette=0.35, saturation=1.1, contrast=14)
