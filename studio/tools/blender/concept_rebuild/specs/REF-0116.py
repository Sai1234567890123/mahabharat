"""REF-0116 Vanavas night-forest duel (9:16), beat 078-087: dynamic low-angle upward close-up as Bhima's bandaged
kick smashes across an ember-lit palm trunk, bark splinters scattering, a crisp motion smear on the leg; warm orange
campfire uplight and drifting embers against deep night-jungle black with a cobalt cel-shadow fill. Bhima is played by
the Arjuna rig (no Bhima rig)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vanavas Night Duel: Kick Against the Palm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fighter's kicking leg striking the trunk (close)", src="end_beats / shot_scale", tags=["fighter"], min=0.06),
    dict(item="Dark burnt-umber palm trunk, ember-lit", src="end_beats / palette", tags=["trunk"], min=0.08),
    dict(item="Flying bark splinters", src="vfx_elements / blender_tasks", tags=["splinters"], min=0.004),
    dict(item="Glowing orange campfire embers drifting", src="vfx_elements / lighting", tags=["embers"], min=0.003),
    dict(item="Crisp motion smear on the kicking leg", src="vfx_elements", tags=["smear"], min=0.006),
    dict(item="Night jungle backdrop (palms, ferns)", src="atmosphere / art_style", tags=["jungle"], min=0.1),
    dict(item="Dynamic low angle looking up", src="camera_angle", cam=dict(z_max=0.8, pitch_min=10)),
    dict(item="Night black + burnt umber + glowing orange uplight; cobalt cel shadow with warm rim", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: night-black jungle with an ember-lit burnt-umber palm, orange uplight, drifting embers and splinters off a high kick, smear arc trailing the leg; the fighter is dim and reads mostly as a dark silhouette, the cobalt fill barely shows and the jungle palms are faint lines"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(16)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.004, 0.012), horizon=(0.01, 0.012, 0.025), ground=(0.005, 0.004, 0.004), strength=1.0, stars=0.3)
    k.ground(size=80, c1=(0.03, 0.02, 0.012), c2=(0.07, 0.04, 0.02), scale=0.8, bump=0.6)
    # the palm trunk: ringed, slightly leaning
    bark = k.mat_noise("bark_m", (0.08, 0.04, 0.02), (0.22, 0.11, 0.05), scale=8, bump=0.8)
    T = [k.cyl("trunk_core", 0.22, 9.0, (0.75, 0.3, 0), bark, seg=20, r2=0.17)]
    for i in range(30):
        T.append(k.torus(f"ring{i}", 0.215 - i * 0.0016, 0.025, (0.75, 0.3, 0.15 + i * 0.3), bark, seg=24, minor=6))
    tr = k.join(T, "trunk"); tr.rotation_euler = (0, math.radians(-4), 0)
    k.tag(tr, "trunk")
    # fighter (Arjuna rig standing in for Bhima): high roundhouse kick into the trunk
    def kick(h):
        import moves
        h.move("foot_ik.R", (0.0, -0.8, 1.0))
        h.turn("chest", "Y", -12, keep=True)
        h.move("torso", (0.12, 0, -0.08))
        moves.arm(h, "L", (0.6, 0.3, -0.2), (0.6, -0.2, 0.3), (0.4, -0.5, 0.5))
        moves.arm(h, "R", (-0.5, 0.3, -0.5), (-0.4, -0.3, 0.2), (-0.2, -0.6, 0.4))
        h.fingers("L", 90); h.fingers("R", 90)
    k.POSES["high_kick"] = kick
    h = k.hero("arjuna", (-0.35, 0.3, 0), face=90, pose_name="high_kick", tag_name="fighter")
    import bpy
    bpy.context.view_layer.update()
    foot = h.rig.matrix_world @ h.pb["foot_ik.R"].head
    hit = Vector((0.55, 0.3, max(1.0, foot.z)))
    # smear arc trailing the kick
    k.tag(k.smear(tuple(Vector((-0.3, 0.45, 1.0))), 0.85, -125, -5, width=0.1, color=(1.0, 0.7, 0.35), strength=2, plane_rot=(90, 0, 0)), "smear")
    # bark splinters bursting from the impact
    sm = k.mat("splinter_m", (0.35, 0.2, 0.1), rough=0.7)
    S = []
    for i in range(36):
        d = Vector((rnd.uniform(-0.2, 1.0), rnd.uniform(-1.0, 0.2), rnd.uniform(-0.6, 0.9))).normalized()
        p = hit + d * rnd.uniform(0.15, 1.1)
        S.append(k.box(f"spl{i}", (0.02, 0.02, rnd.uniform(0.06, 0.2)), tuple(p), sm,
                       rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180))))
    k.tag(k.join(S, "splinters"), "splinters")
    k.tag(k.sphere("impact_flash", 0.12, tuple(hit + Vector((0, -0.25, 0))), k.glow_falloff("impact_m", (1.0, 0.75, 0.4), 4, 1.5), seg=16), "splinters")
    # campfire just off-frame low right: orange uplight + embers
    k.light("POINT", (0.9, -1.6, 0.3), color=(1.0, 0.45, 0.12), energy=180, size=0.3)
    k.light("SPOT", (0.0, -1.2, 0.2), color=(1.0, 0.5, 0.15), energy=250, size=0.2, target=(0.1, 0.3, 1.0), spot=50)
    k.light("POINT", (-1.2, -0.6, 0.1), color=(1.0, 0.4, 0.1), energy=120, size=0.3)
    k.light("AREA", (-2.5, 2.5, 3.0), color=(0.25, 0.4, 1.0), energy=220, size=2, target=(0, 0.3, 1.2))
    k.light("AREA", (2.5, 1.5, 2.0), color=(1.0, 0.85, 0.35), energy=200, size=1, target=(-0.3, 0.3, 1.2))
    k.tag(A.embers((0.2, -0.2, 1.6), (1.6, 0.8, 1.6), n=260, color=(1.0, 0.5, 0.12), strength=30, seed=6, streak=0.09, dirn=(0.2, 0, 1)), "embers")
    # night jungle: palms and ferns in near-black silhouette
    sil = k.silhouette_mat("jungle_sil", (0.01, 0.014, 0.012))
    J = []
    for i in range(16):
        x, y = rnd.uniform(-6, 6), rnd.uniform(2.5, 12)
        J.append(k.cyl(f"palm{i}", 0.18, rnd.uniform(7, 12), (x, y, 0), sil, seg=10, r2=0.12, rot=(rnd.uniform(-6, 6), rnd.uniform(-6, 6), 0)))
    for i in range(8):
        J.append(k.fern_card((rnd.uniform(-4, 4), rnd.uniform(2.5, 6), 0), size=rnd.uniform(1.8, 3.2), m=sil, seed=i))
    for i in range(12):
        a = rnd.uniform(0, 2 * math.pi)
        c = Vector((rnd.uniform(-6, 6), rnd.uniform(6, 14), rnd.uniform(6, 11)))
        J.append(k.ribbon(f"frond{i}", A.bezier(c, c + Vector((math.cos(a) * 1.6, 0, 0.6)), c + Vector((math.cos(a) * 3.2, 0, -0.8)), n=10),
                          [0.05] + [0.5] * 9 + [0.02], sil, up=(0, 1, 0)))
    k.plane("jungle_back", 60, 30, (0, 16, 12), k.emission("jungle_back_m", (0.03, 0.045, 0.085), 1.0), rot=(90, 0, 0))
    for o in J:
        k.tag(o, "jungle")
    k.camera((-0.5, -2.3, 0.35), (0.2, 0.3, 1.35), lens=22)
    k.post(bloom=0.6, posterize=9, ink=0.85, saturation=1.15, contrast=12, vignette=0.4)
