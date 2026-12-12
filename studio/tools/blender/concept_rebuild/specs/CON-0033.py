"""CON-0033 Forearm Energy-Gauntlet Framing: locked 85 mm low close-up on Arjuna's lower face framed between his two
raised wrists, cyan Vajra sparks crackling round the bow-braces and lighting his jaw from below, night-blue battle sky
behind with a far orange fire burst; anime cel look (posterize + ink)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forearm Energy-Gauntlet Framing"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna's lower face in a tight close-up at frame centre", src="description", tags=["arjuna"], min=0.2, where="center"),
    dict(item="Raised wrists with glowing cyan bow-braces either side of the face", src="description / assets", tags=["braces"], min=0.008),
    dict(item="Jagged cyan wrist spark arcs", src="assets (wrist spark particles) / style vfx_elements", tags=["sparks"], min=0.003),
    dict(item="Warm orange fire burst in the night battle sky behind", src="style lighting / palette", tags=["burst"], min=0.01),
    dict(item="Locked 85 mm low-angle hero close-up", src="camera_plan / style camera_angle", cam=dict(lens_min=80, pitch_min=0)),
    dict(item="Cyan emissive wrist glow lighting the jawline over a night-blue ambient", src="lighting_plan / style lighting", visual=True),
    dict(item="Navy-black, electric cyan, white-hot cores, orange-gold accents; crisp cel-shaded anime look", src="palette / art_style", visual=True),
]
VISUAL = {5: "pass: navy-black night with the cyan wrist glows and sparks lighting his jaw and cheeks cyan-white from below, a warm orange burst behind one shoulder", 6: "partial: navy-black, electric cyan, white-hot spark cores and orange-gold burst match and posterize + ink give a cel look, but the spark bolts are oversized and cluttered across the lower frame, the fists sit half out of frame at the edges and the face reads mouth-to-brow rather than strictly lower face"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.008, 0.03), horizon=(0.02, 0.04, 0.1), ground=(0.01, 0.01, 0.02), strength=1.0, stars=0.4)
    k.ground(c1=(0.03, 0.03, 0.05), c2=(0.06, 0.05, 0.07), scale=0.5)

    # pose: both forearms raised either side of the face, fists clenched (bow-brace charge before the draw)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="stand")
    from moves import arm
    h.reset()
    for s in "LR":
        arm(h, s, (0.25, -0.95, -0.12), (-0.25, -0.12, 0.96), (-0.15, -0.1, 1.0))
        h.fingers(s, 85)
    h.turn("head", "X", -8)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()

    head = A.bone_pt(h, ["head"])                 # neck/jaw base
    crown = A.bone_pt(h, ["head"], "tail")
    chin = head.lerp(crown, 0.22) + Vector((0, -0.09, 0))
    wr = {s: A.bone_pt(h, [f"hand_fk.{s}"]) for s in "LR"}
    el = {s: A.bone_pt(h, [f"forearm_fk.{s}"]) for s in "LR"}
    print("CON-0033 chin", tuple(round(c, 2) for c in chin), "wrists", {s: tuple(round(c, 2) for c in v) for s, v in wr.items()})

    cyan = k.emission("brace_cyan", (0.25, 0.9, 1.0), 6.0)
    core = k.emission("spark_core", (0.85, 1.0, 1.0), 9.0)
    braces, sparks = [], []
    for i, s in enumerate("LR"):
        d = (wr[s] - el[s]).normalized()
        c = wr[s] - d * 0.06
        for j, off in enumerate((0.0, 0.07)):
            t = k.torus(f"brace{s}{j}", 0.075, 0.018, (0, 0, 0), cyan, seg=32, minor=6)
            t.location = c - d * off
            t.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            braces.append(t)
        g = k.sphere(f"brace_glow{s}", 0.14, tuple(c), k.glow_falloff(f"brace_glow_m{s}", (0.3, 0.85, 1.0), 1.4, 2.0), seg=20)
        g.visible_shadow = False
        braces.append(g)   # the cyan wrist glow counts as part of the energy brace
        k.light("POINT", tuple(c + Vector((0, -0.12, -0.05))), color=(0.35, 0.9, 1.0), energy=25, size=0.05)
        for j in range(4):
            q = c + Vector(((-1 if s == "L" else 1) * 0.0, -0.02, 0))
            tip = q + Vector((0.18 * (1 if j % 2 else -1), -0.05 * j, 0.1 + 0.07 * j - 0.15 * (j == 3)))
            sparks.append(A.bolt(k, q, tip, core if j == 0 else cyan, width=0.012, jag=0.18, segs=7, seed=10 * i + j,
                                 branches=1, name=f"spark{s}{j}", up=(0, 1, 0)))
    # an arc jumping wrist to wrist under the chin
    sparks.append(A.bolt(k, wr["L"] + Vector((0, -0.04, 0)), wr["R"] + Vector((0, -0.04, 0)), core, width=0.01, jag=0.1,
                         segs=12, seed=7, branches=2, name="spark_arc", up=(0, 1, 0)))
    for o in braces:
        k.tag(o, "braces")
    for o in sparks:
        k.tag(o, "sparks")
    k.light("POINT", tuple(chin + Vector((0, -0.25, -0.18))), color=(0.3, 0.85, 1.0), energy=18, size=0.1)   # jaw underlight
    k.light("SPOT", (1.5, 3.0, 3.0), color=(0.25, 0.35, 0.8), energy=300, size=0.3, target=tuple(chin), spot=30)  # navy rim

    # night battle sky: far orange fireball burst + cyan lightning
    B = [k.sphere("burst", 2.2, (2.2, 22, 3.4), k.glow_falloff("burst_m", (1.0, 0.45, 0.1), 1.6, 1.6), seg=32),
         k.sphere("burst_core", 0.9, (2.2, 22.5, 3.4), k.emission("burst_core_m", (1.0, 0.8, 0.4), 4.0), seg=24)]
    for o in B:
        o.visible_shadow = False
        k.tag(o, "burst")
    k.tag(A.bolt(k, (-3.5, 24, 6), (-1.5, 24, 1.0), k.emission("sky_bolt_m", (0.4, 0.9, 1.0), 5.0), width=0.15, jag=0.12,
                 seed=3, branches=3, name="sky_bolt", up=(0, 1, 0)), "sky_bolt")

    cam = chin + Vector((0.0, -1.05, -0.16))
    k.camera(tuple(cam), tuple(chin + Vector((0, 0, -0.04))), lens=85, dof_target=tuple(chin), fstop=4.0)
    k.post(bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.9, vignette=0.35, saturation=1.15, contrast=10)
