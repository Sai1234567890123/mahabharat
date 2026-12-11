"""REF-0236 Agneyastra aftermath: in a pitch-black void over a wet obsidian floor, a lone swordsman (Ashwatthama, played
by the Karna rig) stands in heroic low-angle silhouette inside a coiling ring of fire-blade slash, the ground cracked
into a glowing radial fire mandala at his feet, a wall of flame behind and a black ink-smoke serpent-dragon dissolving
over him. Matches the reel's end-beat reveal: self-lit fire only, hot orange rim, bright wet-floor reflections,
obsidian / tangerine / white-hot palette (9:16). Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra: Lone Swordsman in the Fire Mandala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone swordsman in heroic low-angle silhouette (Ashwatthama, Karna rig)", src="end_beats / camera_angle",
         tags=["swordsman"], min=0.04),
    dict(item="Ribbon fire-blade trails / circular fire-ring slash", src="start_beats / vfx_elements", tags=["fire_arc"], min=0.02),
    dict(item="Radial cracked-earth fire mandala on the ground", src="end_beats / vfx_elements", tags=["mandala"], min=0.02,
         where="bottom"),
    dict(item="Black ink-smoke dragon dissolving behind him", src="end_beats / vfx_elements", tags=["smoke"], min=0.04),
    dict(item="Flame wall in the dark", src="start_beats", tags=["flame_wall"], min=0.03),
    dict(item="Wet reflective obsidian floor", src="art_style / blender_tasks", tags=["ground"], min=0.15),
    dict(item="Low ground-hugging heroic angle", src="camera_angle", cam=dict(z_max=1.0, pitch_min=2)),
    dict(item="Pitch-black void lit only by self-illuminating fire, hot orange rim, bright wet-floor reflections; obsidian / "
              "tangerine-crimson / white-hot palette", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: pitch-black void lit only by fire, black silhouette swordsman with hot orange rim, bright wet-floor reflections of the crack mandala, tangerine/crimson/white-hot palette all read; but the black ink-smoke dragon is lost against the black sky (only a faint shape), the flame wall reads as flat orange spikes rather than fire, and the swordsman is a flat silhouette (Karna rig standing in for Ashwatthama)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.09, 0.02, 0.006), ground=(0.0, 0.0, 0.0), strength=0.2)
    k.ground(c1=(0.006, 0.006, 0.008), c2=(0.02, 0.018, 0.02), scale=0.6, rough=0.08, bump=0.15)
    # swordsman, low-angle, blade raised
    h = k.hero("karna", (0, 0, 0), face=-10, pose_name="sword_draw", silhouette=k.silhouette_mat())
    k.tag(h.rig, "swordsman")
    hot = k.emission("blade_fire", (1.0, 0.55, 0.15), 18)
    sw, grip, tip = A.hold_sword(h, "R", length=1.1, m=hot, name="fire_blade")
    k.tag(sw, "swordsman")
    cam = (0.3, -3.0, 0.3)
    # fire-ring slash coiling round him (white-hot core + tangerine/crimson sheath)
    core = k.emission("fire_core", (1.0, 0.9, 0.6), 22)
    tang = k.glow_falloff("fire_tang", (1.0, 0.35, 0.05), 6, 1.3)
    crim = k.glow_falloff("fire_crim", (0.9, 0.08, 0.02), 4, 1.5)
    F = []
    for j, (r, z, a0, a1, w, m) in enumerate(((1.4, 0.9, -40, 300, 0.16, tang), (1.4, 0.9, -40, 300, 0.04, core),
                                              (1.7, 1.6, 120, 420, 0.2, crim), (1.2, 2.3, 200, 470, 0.1, tang))):
        pts = A.arc_points((0, 0.3, z), r, a0, a1, n=40, plane="XY", wobble=0.06, seed=j, spiral=0.1)
        pts = [p + Vector((0, 0, 0.35 * math.sin(i * 0.25))) for i, p in enumerate(pts)]
        ws = [w * math.sin(math.pi * i / 40) ** 0.6 + 0.005 for i in range(41)]
        o = k.ribbon(f"fire_ring{j}", pts, ws, m, up=(0, 0, 1))
        o.visible_shadow = False
        F.append(o)
    # horizontal flame-blade streak sweeping past at hip height
    st = A.arc_points((0.5, 2.0, 1.1), 5.5, 200, 250, n=20, plane="XY")
    F.append(k.ribbon("blade_streak", st, [0.02 + 0.22 * math.sin(math.pi * i / 20) for i in range(21)], tang, up=(0, 0, 1)))
    for o in F:
        k.tag(o, "fire_arc")
    # radial cracked fire mandala at his feet
    lava = k.emission("crack_lava", (1.0, 0.4, 0.06), 10)
    rnd = random.Random(7)
    M = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.08, 0.08)
        pts, r = [], 0.4
        while r < 6.5:
            pts.append((math.cos(a) * r, 0.3 + math.sin(a) * r, 0.012))
            r += rnd.uniform(0.5, 0.9)
            a += rnd.uniform(-0.12, 0.12)
        M.append(k.ribbon(f"crack{i}", pts, [0.08 * (1 - j / len(pts)) + 0.015 for j in range(len(pts))], lava, up=(0, 0, 1)))
    for R in (1.2, 2.6, 4.2):
        M.append(k.torus(f"mandala_ring{R}", R, 0.035, (0, 0.3, 0.01), lava, seg=96, minor=6, scale=(1, 1, 0.3)))
    for o in M:
        o.visible_shadow = False
        k.tag(o, "mandala")
    # flame wall far behind (tall soft tongues)
    fw = k.glow_falloff("flame_wall_m", (1.0, 0.22, 0.02), 1.0, 1.4)
    W = []
    for i in range(34):
        x = -14 + i * 0.85 + rnd.uniform(-0.3, 0.3)
        hh = rnd.uniform(4.0, 11.0)
        W.append(k.ribbon(f"flame{i}", [(x, 14, 0), (x + rnd.uniform(-0.4, 0.4), 14, hh * 0.5), (x + rnd.uniform(-0.8, 0.8), 14, hh)],
                          [0.9, 0.6, 0.02], fw, up=(0, 1, 0)))
    wall = k.join(W, "flame_wall")
    wall.visible_shadow = False
    k.tag(wall, "flame_wall")
    # black ink-smoke dragon coiling above and behind him, dissolving into wisps
    ink = k.mat("ink_smoke", (0.02, 0.016, 0.015), 1.0)
    S = []
    body = [(4.5, 10, 2.5), (2.0, 8, 4.5), (-1.5, 7, 5.5), (-3.5, 8, 7.5), (-1.0, 9, 9.5), (2.5, 8, 10.5), (4.0, 7, 12.5)]
    S.append(k.ribbon("dragon_body", body, [0.2, 0.9, 1.3, 1.4, 1.2, 1.0, 0.7], ink, up=(0, 1, 0)))
    S.append(k.sphere("dragon_head", 1.0, (4.6, 6.6, 13.2), ink, seg=14, scale=(1.4, 1.0, 0.8)))
    S.append(k.cyl("dragon_jaw", 0.5, 1.8, (5.6, 6.5, 12.7), ink, seg=8, r2=0.1, rot=(0, 80, 0)))
    for i in range(14):
        p = Vector(body[rnd.randrange(1, 6)])
        e = p + Vector((rnd.uniform(-3, 3), rnd.uniform(-1, 1), rnd.uniform(-2, 2.5)))
        S.append(k.ribbon(f"wisp{i}", [p, p.lerp(e, 0.5) + Vector((0, 0, 0.5)), e], [0.5, 0.25, 0.01], ink, up=(0, 1, 0)))
    for o in S:
        k.tag(o, "smoke")
    k.tag(A.embers((0, 3, 3), (6, 5, 4), n=260, color=(1.0, 0.55, 0.15), strength=20, seed=3, name="sparks", streak=0.25,
                   dirn=(0.2, 0, 1)), "fire_arc")
    # fire light: hot orange rim from behind, ring glow from below
    k.light("POINT", (0.0, 2.2, 1.0), color=(1.0, 0.45, 0.1), energy=1500, size=0.5)
    k.light("SPOT", (0, 12, 4), color=(1.0, 0.4, 0.08), energy=8000, size=1.0, target=(0, 0, 1.4), spot=30)
    k.camera(cam, (0.0, 3.0, 2.6), lens=22)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.45, saturation=1.15, contrast=14)
