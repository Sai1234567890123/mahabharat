"""CON-0091 Bare-Foot Scorched Gravel Ember Step (Kurukshetra). REF-0031 inferno look: a ground-skimming 50 mm close-up
of Bhima-scale bare feet (Arjuna rig) stepping deliberately onto dark ash and scorched stones, molten cracks glowing
under them, orange embers drifting past the lens as soft bokeh, the burning field a red-orange blur behind."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bare-Foot Scorched Gravel Ember Step"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bare feet mid-step onto the ash (close, ground level)", src="description / assets", tags=["arjuna"], min=0.08),
    dict(item="Dark ash ground strewn with scorched stones", src="description", tags=["stones"], min=0.08),
    dict(item="Glowing molten cracks / hot ash under the step", src="lighting (warm floor ember bounce)", tags=["cracks"], min=0.005),
    dict(item="Orange ember sparks drifting past the lens", src="description / assets (ember cards)", tags=["embers"], min=0.003),
    dict(item="Burning battlefield glow behind", src="atmosphere", tags=["fire"], min=0.03),
    dict(item="Low ground-skimming 50 mm with shallow focus", src="camera", cam=dict(lens_min=45, lens_max=60, z_max=0.4, dof=True)),
    dict(item="Crimson / burnt orange / pitch-black contrast with warm floor bounce", src="lighting / palette", visual=True),
    dict(item="Tactile heat dread: deliberate step into an inferno", src="vfx / story", visual=True),
]
VISUAL = {
    6: "partial: crimson/orange flames against pitch black give the contrast, but the warm floor bounce is only a few thin red streaks",
    7: "fail: the foot and step barely read (dark blob in the centre), flames are soft out-of-focus blobs and a face-like decal in the left flame distracts",
}


def _p_step(h):
    from moves import arm, DOWN
    h.move("torso", (0, -0.08, -0.05))
    h.move("foot_ik.L", (0.02, -0.32, 0.0))
    h.move("foot_ik.R", (-0.02, 0.3, 0.07))
    h.turn("foot_ik.R", "X", -28)
    arm(h, "L", *DOWN); arm(h, "R", *DOWN)


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.POSES["ember_step"] = _p_step
    k.render_setup(samples=20, style="anime", exposure=-0.6)
    k.world_sky(zenith=(0.02, 0.004, 0.002), horizon=(0.12, 0.025, 0.008), ground=(0.02, 0.01, 0.005), strength=1.0)
    ash = k.mat_noise("ash", (0.035, 0.03, 0.028), (0.08, 0.07, 0.065), scale=6, rough=0.95, bump=0.6)
    k.ground(size=200, c1=(0.035, 0.03, 0.028), c2=(0.07, 0.06, 0.055), scale=2.0, bump=0.6)
    import bpy
    h = k.hero("arjuna", (0, 0, 0), face=-60, pose_name="ember_step", scale=1.0)   # bare feet mid-stride
    bpy.context.view_layer.update()
    fl = h.rig.matrix_world @ h.pb["foot_ik.L"].head
    fr = h.rig.matrix_world @ h.pb["foot_ik.R"].head
    print("FEET", fl, fr)
    rnd = random.Random(4)
    stone = k.mat_noise("scorched", (0.03, 0.025, 0.022), (0.12, 0.09, 0.07), scale=8, rough=0.85, bump=0.8)
    S = []
    for i in range(260):
        x, y = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.4, 4.0)
        if (Vector((x, y, 0)) - Vector((fl.x, fl.y, 0))).length < 0.17 or (Vector((x, y, 0)) - Vector((fr.x, fr.y, 0))).length < 0.15:
            continue
        r = rnd.uniform(0.012, 0.05) * (1 + max(0, y) * 0.3)
        S.append(k.sphere(f"st{i}", r, (x, y, r * 0.35), stone if i % 4 else ash, seg=6,
                          scale=(1, rnd.uniform(0.6, 1.2), rnd.uniform(0.4, 0.8))))
    so = k.join(S, "stones"); k.displace(so, 0.01, 0.03, 2)
    k.tag(so, "stones")
    # molten cracks glowing in the ash round the planted foot
    hot = k.glow_falloff("crack_hot", (1.0, 0.35, 0.05), 6, 1.0)
    C = []
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.2, 0.2)
        c0 = Vector((fl.x, fl.y, 0.004))
        pts = [c0 + Vector((math.cos(a + rnd.uniform(-0.25, 0.25)) * r, math.sin(a + rnd.uniform(-0.25, 0.25)) * r, 0))
               for r in (0.12, 0.25, 0.4, rnd.uniform(0.5, 0.9))]
        C.append(k.ribbon(f"crack{i}", pts, [0.012, 0.009, 0.006, 0.0], hot))
    co = k.join(C, "cracks"); co.visible_shadow = False
    k.tag(co, "cracks")
    # burning field behind: flame sheets and glowing smoke, far and soft
    F = []
    for i in range(16):
        x = rnd.uniform(-14, 14); y = rnd.uniform(9, 22); hh = rnd.uniform(1.5, 5)
        pts = [Vector((x + 0.3 * math.sin(t + i), y, hh * t / 5)) for t in range(6)]
        F += A.flame_ribbon(pts, rnd.uniform(0.6, 1.6), name=f"fire{i}", up=(0, 1, 0),
                            layers=((1.0, 0.85, 0.5, 5, 0.35), (1.0, 0.42, 0.05, 2.5, 0.7), (0.8, 0.12, 0.02, 1.2, 1.0)))
    for o in F:
        k.tag(o, "fire")
    k.tag(A.solid_clouds((0, 30, 8), (25, 4, 3), n=10, r=(4, 8), c1=(0.12, 0.03, 0.01), c2=(0.25, 0.07, 0.02), seed=2, emit=0.4,
                         name="smoke_glow"), "fire")
    # embers: some in front of the lens (big bokeh), most drifting round the feet
    k.tag(A.embers((0.0, -0.2, 0.35), (1.0, 0.8, 0.35), n=70, color=(1.0, 0.4, 0.06), strength=14, seed=6, streak=0.02,
                   dirn=(0.6, 0, 0.5), name="embers"), "embers")
    k.tag(k.motes((0.0, -1.3, 0.15), (0.35, 0.15, 0.12), n=8, r=(0.003, 0.007), color=(1.0, 0.5, 0.1), strength=12, seed=8,
                  name="embers_near"), "embers")
    # warm floor ember bounce + crimson back light
    k.light("AREA", (fl.x, fl.y, 0.05), color=(1.0, 0.35, 0.08), energy=12, size=1.2, target=(fl.x, fl.y, 0.6))
    k.light("AREA", (0.5, 4.0, 1.2), color=(1.0, 0.2, 0.05), energy=60, size=4.0, target=(0, 0, 0.2))
    k.light("POINT", (-0.6, -1.0, 0.25), color=(1.0, 0.6, 0.25), energy=2, size=0.1)
    mid = (fl + fr) / 2
    k.camera((mid.x - 0.35, mid.y - 1.6, 0.13), (mid.x, mid.y, 0.17), lens=50, dof_target=(fl.x, fl.y, 0.08), fstop=1.8)
    k.post(bloom=0.4, bloom_threshold=1.5, posterize=12, ink=0.5, contrast=12, saturation=1.25, vignette=0.4)
