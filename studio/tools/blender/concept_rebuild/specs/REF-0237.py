"""REF-0237 Indrakila awakening: at night in the Indrakila forest, Arjuna stands high on the mossy stone stairs of an
overgrown shrine and lifts the crescent Gandiva aloft as a blue sky-bolt strikes the shikhara above him, throwing out a
golden energy dome and a horizontal shockwave ring across the shrine. Amber lanterns line the stairs; low-to-high wide
framing bordered by dark mossy branches. Matches the reel's end beat: emerald / midnight-blue night, amber lanterns,
solar-gold blast (9:16). Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indrakila: Gandiva Raised Under the Sky-Bolt"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Figure on the temple stairs holding a crescent weapon aloft (Arjuna, Gandiva)", src="middle_beats / application",
         tags=["arjuna"], min=0.02),
    dict(item="Dark mossy stepped stone temple with shrine summit", src="start_beats / blender_tasks", tags=["temple"], min=0.15),
    dict(item="Warm amber lanterns along the stairs", src="start_beats / lighting", tags=["lanterns"], min=0.002),
    dict(item="Blue lightning striking the temple summit", src="end_beats / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Golden energy dome and horizontal shockwave ring", src="end_beats / vfx_elements", tags=["shockwave"], min=0.04),
    dict(item="Frame bordered by mossy tree branches", src="camera_angle", tags=["branches"], min=0.04),
    dict(item="Low-to-high wide framing", src="shot_scale / camera_angle", cam=dict(z_max=2.0, pitch_min=8)),
    dict(item="Cool emerald-teal / midnight-blue night broken by amber lanterns and a blinding solar-gold blast",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: midnight-blue sky, emerald-teal mossy stairs, amber lanterns and a blinding solar-gold dome and shockwave ring under the blue sky-bolt all read, with dark mossy branches bordering the top; but the near stairs sink to near-black in the lower third, the shikhara is mostly swallowed by the dome glow and Gandiva is edge-on so the crescent does not read"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent5 as F
    from moves import arm
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.03, 0.08), horizon=(0.04, 0.12, 0.14), ground=(0.02, 0.04, 0.03), strength=1.0)
    k.sun(azimuth=200, elevation=40, color=(0.35, 0.7, 0.8), strength=1.6)
    k.ground(c1=(0.03, 0.07, 0.04), c2=(0.06, 0.12, 0.06), scale=0.5, bump=0.4)
    moss = k.mat_noise("mossy_stone", (0.06, 0.1, 0.07), (0.2, 0.26, 0.17), scale=1.5, rough=0.9, bump=0.6)
    # stepped stairs climbing +Y to a platform and shikhara
    T = []
    n, rise, run = 14, 0.32, 0.6
    for i in range(n):
        T.append(k.box(f"step{i}", (5.0, run, rise), (0, 4 + i * run + run / 2, rise * (i + 0.5)), moss))
    top_y, top_z = 4 + n * run, n * rise
    T.append(k.box("platform", (9, 6, top_z), (0, top_y + 3, top_z / 2), moss))
    for s in (-1, 1):
        T.append(k.box(f"balustrade{s}", (0.5, n * run, 1.0), (s * 2.75, 4 + n * run / 2, top_z / 2 + 0.3), moss))
    sp = k.spire((0, top_y + 3.5, top_z), h=11, r=2.2, m=moss, tiers=7, name="shikhara")
    T += sp if isinstance(sp, (list, tuple)) else [sp]
    for o in T:
        k.tag(o, "temple")
    # lanterns on both sides of the stairs
    amber = k.emission("lantern_m", (1.0, 0.6, 0.2), 12)
    for i in range(0, n, 3):
        for s in (-1, 1):
            p = (s * 2.75, 4 + i * run + 0.3, rise * (i + 1) + 0.9)
            k.tag(k.box(f"lantern{i}{s}", (0.18, 0.18, 0.28), p, amber), "lanterns")
            k.light("POINT", p, color=(1.0, 0.6, 0.2), energy=25, size=0.1)
    # Arjuna near the top of the stairs, Gandiva raised in both hands
    st = 6
    hz = rise * (st + 1)
    h = k.hero("arjuna", (0, 4 + st * run + run / 2, hz), face=0, pose_name="arms_raised")
    k.tag(h.rig, "arjuna")
    bpy.context.view_layer.update()
    W = h.rig.matrix_world
    hl, hr = W @ h.pb["hand_fk.L"].tail, W @ h.pb["hand_fk.R"].tail
    mid = (hl + hr) / 2 + Vector((0, 0, 0.15))
    gold = k.mat("gandiva_gold", (0.8, 0.55, 0.15), 0.3, metal=1.0, emit=(1.0, 0.7, 0.25), emit_strength=2)
    bw = k.bow((mid.x, mid.y, mid.z + 0.34), h=1.9, m=gold, rot=(0, 90, 0), name="gandiva")
    k.tag(bw, "arjuna")
    # sky bolt onto the shikhara summit
    summit = Vector((0, top_y + 3.5, top_z + 11))
    core = k.emission("bolt_blue", (0.6, 0.8, 1.0), 30)
    halo = k.glow_falloff("bolt_blue_glow", (0.3, 0.55, 1.0), 3, 1.4)
    L = [F.bolt(k, (-3, top_y + 10, 45), tuple(summit), 20, 1.2, core, 3, "skybolt", w=0.3),
         F.bolt(k, (-3, top_y + 10, 45), tuple(summit), 20, 1.2, halo, 3, "skybolt_glow", w=0.8)]
    rnd = random.Random(5)
    for i in range(5):
        a = Vector((-3, top_y + 10, 45)).lerp(summit, rnd.uniform(0.2, 0.8))
        L.append(F.bolt(k, tuple(a), tuple(a + Vector((rnd.uniform(-6, 6), 0, rnd.uniform(-4, 2)))), 8, 0.6, core, 10 + i,
                        f"branch{i}", w=0.07))
    L.append(F.bolt(k, tuple(summit), tuple(mid), 10, 0.5, core, 20, "bolt_to_bow", w=0.1))
    for o in L:
        k.tag(o, "lightning")
    # golden dome + horizontal shockwave ring from the summit
    dome = k.sphere("energy_dome", 4.5, (0, top_y + 3.5, top_z + 3), k.glow_falloff("dome_m", (1.0, 0.75, 0.3), 1.0, 1.8),
                    seg=32, scale=(1, 1, 0.8))
    dome.visible_shadow = False
    S = [dome] + k.shock_rings((0, top_y + 3.5, top_z + 1.0), (4.5, 7.0), color=(1.0, 0.8, 0.35), strength=14, thick=0.1,
                               squash=1.0, name="shock")
    for o in S:
        k.tag(o, "shockwave")
    k.light("POINT", tuple(summit), color=(1.0, 0.8, 0.4), energy=8000, size=2.0)
    k.light("POINT", tuple(mid), color=(1.0, 0.8, 0.4), energy=300, size=0.3)
    k.light("SPOT", (0.5, 0.5, 2.5), color=(0.3, 0.75, 0.6), energy=900, size=1.0, target=(0, 7, 1.5), spot=60)
    # forest: dark trees behind, mossy branches framing the near top corners
    bark = k.mat("bark", (0.04, 0.05, 0.03), 0.9)
    leaf = k.mat_noise("moss_leaf", (0.02, 0.08, 0.04), (0.05, 0.16, 0.08), scale=2, rough=0.9)
    for i, (x, y) in enumerate(((-16, 22), (15, 26), (-12, 34), (11, 38))):
        tr = k.tree((x, y, 0), h=16, trunk_r=0.9, canopy_r=7, bark=bark, leaf=leaf, seed=i, name=f"bg_tree{i}")
        k.tag(tr[0] if isinstance(tr, tuple) else tr, "temple")
    cam = Vector((0.5, 2.0, 1.0))
    B = []
    for s, seed in ((-1, 1), (1, 2)):
        pts = [(s * 2.4, 5.3, 5.0), (s * 1.6, 5.0, 5.6), (s * 0.9, 4.9, 6.0), (s * 0.15, 4.8, 6.2)]
        B.append(k.ribbon(f"branch_{s}", pts, [0.45, 0.32, 0.2, 0.04], bark, up=(0, 1, 0)))
        for j in range(5):
            c = Vector(pts[rnd.randrange(0, 3)]) + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.5, 0.2)))
            B.append(k.sphere(f"moss_clump{s}{j}", rnd.uniform(0.35, 0.6), tuple(c), leaf, seg=10, scale=(1.4, 0.8, 0.7)))
    for o in B:
        k.tag(o, "branches")
    k.camera(tuple(cam), (0.0, 12.0, 7.4), lens=28)
    k.post(mist=(15, 70, (0.05, 0.12, 0.14), 0.4), bloom=0.6, bloom_threshold=1.2, posterize=12, ink=0.7, vignette=0.35,
           saturation=1.15, contrast=10)
