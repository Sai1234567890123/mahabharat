"""CON-0319 Dwaraka royal chamber set-detail cue: Karna in medium close-up leaning forward, hunched, fierce upward
glance; perforated sandstone jali screen behind, crimson bolster cushions; bright warm interior light. Cel anime."""
import math
TITLE = "Karna leaning forward before a sandstone jali, crimson bolsters"
CHECKLIST = [
    dict(item="Karna medium close-up, leaning forward, centre frame", src="description", tags=["karna"], min=0.12, where="center"),
    dict(item="Perforated sandstone jali screen behind", src="lighting / story", tags=["jali"], min=0.15),
    dict(item="Royal crimson bolster cushions framing him", src="palette / story", tags=["cushion"], min=0.04),
    dict(item="Slight high-angle three-quarter camera looking down", src="camera", cam=dict(pitch_max=-3, lens_min=40)),
    dict(item="Bright warm interior light, crisp highlights on hair/bangles, sunlit jali glow", src="lighting", visual=True),
    dict(item="Palette crimson, sandstone yellow, silver trim, charcoal hair; cel anime look", src="palette / style", visual=True),
]
TARGET_CELL = (4, 2)
VISUAL = {4: "partial: warm bright interior with glowing sandstone jali and crisp highlights on crown/armour; lean-forward hunch is subtle and the glance reads level rather than fiercely upward", 5: "pass: royal crimson bolsters, sandstone-yellow jali, gold trim and dark hair in a posterized cel look; target cell is mostly white letterbox so vs_target_cell is low by construction"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=-0.4)
    k.world_sky(zenith=(0.9, 0.75, 0.45), horizon=(1.0, 0.85, 0.55), strength=1.0)

    def lean(h):
        from moves import arm
        arm(h, "L", (0.3, -0.6, -0.75), (0.2, -0.95, 0.1), (0.1, -0.9, 0.2))
        arm(h, "R", (-0.1, -0.6, -0.8), (-0.3, -0.9, 0.1), (-0.2, -0.9, 0.2))
        h.fingers("L", 70); h.fingers("R", 70)
        h.turn("torso", "X", 10)
        h.turn("chest", "X", 14)
        h.turn("head", "X", -22)
    k.POSES["lean_glare"] = lean
    h = k.hero("karna", (0, 0, 0), face=-18, pose_name="lean_glare")
    A.slim(h, 1)
    k.tag(h.rig, "karna")
    hd = A.bone_world(h, "head")

    # jali: sandstone frame + two sets of diagonal bars (diamond lattice), lit bright from behind
    sand = k.mat("sandstone", (0.75, 0.52, 0.22), 0.7)
    yb = 1.6
    bars = []
    for s in (-1, 1):
        for i in range(-14, 15):
            b = k.box(f"jali{s}_{i}", (0.035, 0.05, 6.0), (i * 0.24, yb, hd.z), sand, rot=(0, s * 45, 0))
            bars.append(b)
    jali = k.join(bars, "jali")
    k.tag(jali, "jali")
    fr = k.box("jali_frame_top", (5, 0.15, 0.4), (0, yb, hd.z + 1.25), sand)
    k.tag(fr, "jali")
    # bright warm sunlit wall beyond the lattice
    glow = k.emission("beyond", (1.0, 0.75, 0.3), 1.6)
    k.plane("beyond", 12, 8, (0, yb + 1.0, hd.z), glow, rot=(90, 0, 0))

    # crimson bolsters: one big at left, one at right behind shoulder
    crim = k.mat("crimson", (0.4, 0.0, 0.01), 0.5)
    gold = k.mat("gold_trim", (0.9, 0.65, 0.2), 0.3, metal=1.0)
    for nm, loc, r, ln in (("bolster_l", (-0.72, 0.55, hd.z - 0.5), 0.22, 1.4),
                           ("bolster_r", (0.8, 0.75, hd.z - 0.6), 0.2, 1.2)):
        c = k.cyl(nm, r, ln, (loc[0], loc[1] - ln / 2, loc[2]), crim, rot=(-90, 0, 0))
        k.tag(c, "cushion")
        for e in (0, ln):
            t = k.torus(nm + f"_band{e}", r, 0.02, (loc[0], loc[1] - ln / 2 + e, loc[2]), gold, rot=(90, 0, 0))
            k.tag(t, "cushion")
    k.tag(k.box("seat_cushion", (2.4, 1.6, 0.3), (0, 0.3, hd.z - 0.95), crim), "cushion")

    # bright warm key from upper left front, warm fill, rim from the jali side
    k.light("AREA", (-1.5, -2.0, hd.z + 1.6), (1.0, 0.88, 0.7), 300, 1.5, target=tuple(hd))
    k.light("AREA", (1.6, -1.8, hd.z + 0.2), (1.0, 0.8, 0.6), 90, 2.0, target=tuple(hd))
    k.light("AREA", (0.6, 1.2, hd.z + 0.8), (1.0, 0.7, 0.35), 200, 1.0, target=tuple(hd))
    cam = (0.45, -1.9, hd.z + 0.45)
    k.camera(cam, (0.05, 0, hd.z - 0.15), lens=50)
    k.post(posterize=10, ink=0.9, contrast=8, saturation=1.3, bloom=0.2, vignette=0.1)
