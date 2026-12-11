"""CON-0319 Karna seated in the royal chamber, leaning forward with a fierce upward glance; perforated sandstone jali
screen and crimson bolster frame the medium close-up (bright warm studio-style interior)."""
import math
TITLE = "Karna leaning forward before a sandstone jali, crimson bolster"
CHECKLIST = [
    dict(item="Karna in medium close-up, hunched forward", src="description / camera", tags=["karna"], min=0.12, where="center"),
    dict(item="Perforated sandstone jali screen behind him", src="lighting / story", tags=["jali"], min=0.15),
    dict(item="Royal crimson bolster cushion framing the seat", src="palette / story", tags=["cushion"], min=0.02),
    dict(item="Slight high-angle three-quarter camera looking down", src="camera", cam=dict(pitch_max=-3, pitch_min=-30)),
    dict(item="Bright warm studio interior light, crisp highlights on hair, bangles and jali", src="lighting", visual=True),
    dict(item="Palette: crimson bolster, warm sandstone yellow, silver trim, charcoal hair", src="palette", visual=True),
    dict(item="Coiled intensity: fierce upward glance", src="story", visual=True),
]
TARGET_CELL = (4, 2)
VISUAL = {4: "pass: bright warm studio light, crisp highlights on the gold helmet, armlets and the sandstone jali lattice backlit by a glowing courtyard",
          5: "partial: crimson bolsters, sandstone yellow and charcoal hair are there, but trim reads gold not silver (hero costume); target cell is 60% white letterbox so vs_target_cell is low by construction",
          6: "partial: Karna leans in and lifts his chin, but the glance reads sideways rather than a fierce upward stare"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    from moves import arm

    def lean(h):
        arm(h, "L", (0.35, -0.55, -0.75), (0.1, -0.95, -0.25), (0.05, -0.95, -0.2))
        arm(h, "R", (-0.35, -0.55, -0.75), (-0.1, -0.95, -0.25), (-0.05, -0.95, -0.2))
        h.fingers("L", 60); h.fingers("R", 60)
        h.turn("chest", "X", 22)
        h.turn("neck", "X", -8)
        h.turn("head", "X", -14)
    k.POSES["lean"] = lean

    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.5, 0.38, 0.22), horizon=(0.6, 0.45, 0.25), ground=(0.2, 0.12, 0.06), strength=0.6)
    sand = k.mat_noise("sandstone", (0.62, 0.42, 0.18), (0.78, 0.56, 0.26), scale=6, rough=0.75, bump=0.25)
    # chamber floor + back wall glow behind the jali (sunlit courtyard beyond)
    k.box("floor", (12, 12, 0.2), (0, 1, -0.1), k.mat("floor", (0.45, 0.3, 0.14), 0.4))
    k.plane("courtyard_glow", 14, 8, (0, 2.4, 2.5), A.gradient_emit("court", (1.0, 0.72, 0.35), (1.0, 0.88, 0.6), 2.2, axis="Y", lo=-4, hi=4), rot=(90, 0, 0))
    # jali: sandstone frame + a lattice of diagonal bars with small rosettes (perforated screen)
    parts = [k.box("jali_top", (7, 0.25, 0.4), (0, 1.75, 3.4), sand), k.box("jali_bot", (7, 0.25, 0.6), (0, 1.75, 0.3), sand),
             k.box("jali_l", (0.5, 0.3, 3.4), (-3.3, 1.75, 1.8), sand), k.box("jali_r", (0.5, 0.3, 3.4), (3.3, 1.75, 1.8), sand)]
    sp = 0.22
    for i in range(-22, 23):
        x = i * sp
        for s in (1, -1):
            parts.append(k.box(f"bar{i}_{s}", (0.05, 0.06, 4.6), (x, 1.75, 1.85), sand, rot=(0, 45 * s, 0)))
    jali = k.join(parts, "jali")
    # trim the lattice to the frame with a boolean-free trick: lattice bars are hidden outside by side walls
    for x in (-5.5, 5.5):
        parts2 = k.box(f"wall{x}", (4.5, 0.4, 5), (x, 1.75, 2.3), sand); k.tag(parts2, "jali")
    k.box("lintel", (16, 0.4, 2.0), (0, 1.75, 4.6), sand)
    k.tag(jali, "jali")
    # low seat (gadi) with crimson bolsters
    crimson = k.mat("crimson", (0.55, 0.02, 0.03), 0.45, spec=0.6)
    gold = k.mat("gold_trim", (0.9, 0.62, 0.2), 0.3, metal=1.0)
    k.box("gadi", (3.0, 1.6, 0.45), (0, 0.4, 0.22), crimson)
    b1 = k.cyl("bolster_L", 0.25, 1.0, (-0.75, 0.6, 0.62), crimson, seg=24, rot=(90, 0, 0))
    b2 = k.cyl("bolster_back", 0.24, 1.2, (-1.0, 1.3, 0.62), crimson, seg=24, rot=(0, 90, 0))
    for b in (b1, b2):
        k.tag(b, "cushion")
    # Karna seated on the gadi (hips at seat height), leaning forward
    h = k.hero("karna", (0.0, 0.4, -0.45), face=-25, pose_name="lean", scale=1.0)
    k.tag(h.rig, "karna")
    head = A.bone_world(h, "head")
    # bright warm studio key (front-left high), warm fill, golden rim from the jali side
    k.light("AREA", tuple(head + Vector((-1.6, -2.2, 1.4))), (1.0, 0.86, 0.68), 350, 1.6, target=tuple(head))
    k.light("AREA", tuple(head + Vector((1.8, -1.6, 0.2))), (1.0, 0.75, 0.55), 90, 2.0, target=tuple(head))
    k.light("AREA", tuple(head + Vector((0.6, 1.3, 0.8))), (1.0, 0.8, 0.5), 220, 0.8, target=tuple(head))
    cam = head + Vector((0.45, -1.6, 0.3))
    k.camera(tuple(cam), tuple(head + Vector((-0.1, 0, -0.02))), lens=50, dof_target=tuple(head), fstop=4.0)
    k.post(bloom=0.3, bloom_threshold=1.2, vignette=0.2, contrast=8, saturation=1.1)
