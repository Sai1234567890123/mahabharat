"""REF-0429 start beat as a Mahabharata frame (9:16): Bhima on the Gandhamadana heights. Low over-the-shoulder view
from behind him on a warm ochre sandstone ledge as he points out over jagged dark basalt spires of the Sahyadri,
valley cloud banks far below, layered flat-topped mesas fading into haze, a dark eagle (Garuda's kin) circling in the
glare of a blazing white sun in a deep cobalt sky. Live-action photoreal look. (The Arjuna rig stands in for Bhima.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Bhima points out over the Gandhamadana spires"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Figure on the cliff ledge pointing out over the drop", src="start_beats", tags=["hero"], min=0.03),
    dict(item="Warm ochre sandstone ledge in the foreground", src="end_beats / palette", tags=["ledge"], min=0.08, where="bottom"),
    dict(item="Jagged dark basalt mountain spires and ridges", src="start_beats / blender_tasks", tags=["spires"], min=0.05),
    dict(item="Layered hazy flat-topped mesas on the horizon", src="end_beats / blender_tasks", tags=["mesas"], min=0.01),
    dict(item="Drifting pale valley cloud banks", src="start_beats / vfx_elements", tags=["clouds"], min=0.02),
    dict(item="Dark eagle circling in the sky", src="middle_beats", tags=["eagle"], min=0.0005),
    dict(item="Low over-shoulder camera on the cliff edge, wide lens", src="camera_angle / shot_scale", cam=dict(z_max=2.2, lens_max=30)),
    dict(item="Deep cobalt sky, blazing white sun glare and strong atmospheric valley haze", src="lighting / palette / vfx_elements", visual=True),
]
VISUAL = {
    7: "partial: deep cobalt zenith fading to pale hazy horizon and a white sun disc with the eagle in its glow; the sun reads soft (more moon than glare, no flare) and the far mesas are flat boxes with a visible haze-card edge",
}


def build(k):
    import random
    import bpy
    import _agent1 as a1
    import _agent2 as a2
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.1, 0.45), horizon=(0.6, 0.72, 0.85), ground=(0.3, 0.33, 0.35), strength=1.0,
                sun_dir=(0.3, 1, 0.75), sun_color=(1.0, 0.98, 0.92), sun_glow=0.8, glow_size=0.002)
    k.sun(azimuth=165, elevation=37, color=(1.0, 0.97, 0.9), strength=4.0)
    k.light("AREA", (-2.0, -5.0, 3.0), (0.8, 0.85, 1.0), 250, 4, target=(0.3, 0.5, 1.0))
    # valley floor far below
    a2.patch_fields(center=(0, 300), extent=(500, 400), cell=(40, 70), seed=2, name="fields", z=-180)
    # foreground sandstone ledge
    sand = k.mat_noise("sandstone", (0.42, 0.26, 0.12), (0.6, 0.4, 0.2), scale=3, rough=0.9, bump=0.6)
    lg = a2.cliff_wall((0, -2.0, -12.0), size=(8, 8, 24), m=sand, seed=3, strength=0.35, noise=1.2)
    k.tag(lg, "ledge")
    # jagged basalt spires
    basalt = k.mat_noise("basalt", (0.02, 0.03, 0.02), (0.07, 0.09, 0.05), scale=4, rough=0.9, bump=0.8)
    rnd = random.Random(5)
    sp = []
    for i in range(14):
        x = rnd.uniform(-90, 110)
        y = rnd.uniform(70, 260)
        hgt = rnd.uniform(150, 230)
        r = rnd.uniform(9, 18)
        o = k.sphere(f"spire{i}", 1.0, (x, y, -180), basalt, seg=32, scale=(r, r * 0.8, hgt))
        sp.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in sp:
        o.select_set(True)
    bpy.context.view_layer.objects.active = sp[0]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    so = k.join(sp, "spires")
    k.displace(so, strength=7.0, size=4.0, seed=4)
    k.tag(so, "spires")
    # layered flat-topped mesas with haze between
    far = k.mat("mesa", (0.42, 0.5, 0.62), rough=1.0)
    ms = []
    for i in range(7):
        ms.append(k.box(f"mesa{i}", (rnd.uniform(120, 260), 60, 170 + rnd.uniform(-15, 15)),
                        (-300 + i * 110, 650 + (i % 3) * 120, -170 + 85), far))
    mo = k.join(ms, "mesas")
    k.tag(mo, "mesas")
    for i, y in enumerate((300, 480, 620)):
        a2.haze_card(f"haze{i}", (0, y, -130), (1400, 200), color=(0.75, 0.82, 0.9), alpha=0.28, rot=(90, 0, 0))
    cm = k.mat("cloud_m", (0.95, 0.96, 0.98), rough=1.0)
    cb = a2.cloud_bank((0, 200, -62), (150, 50, 6), n=22, r=(14, 30), m=cm, seed=6, name="clouds", squash=0.35, disp=4)
    k.tag(cb, "clouds")
    # eagle in the glare
    em = k.mat("eagle_m", (0.03, 0.025, 0.02), rough=0.8)
    eg = a1.bird(k, (9, 45, 23), 7.0, em, face=-60, flap=0.15, pitch=5, bank=-20, name="eagle", feathers=4)
    k.tag(eg, "eagle")
    # Bhima pointing out over the drop
    h = k.hero("arjuna", (0.4, 1.2, 0.0), face=150, pose_name="palm_thrust", tag_name="hero")
    bpy.context.view_layer.update()
    k.camera((-0.4, -2.4, 1.5), (1.5, 40.0, 6.0), lens=24)
    k.post(bloom=0.5, vignette=0.15, saturation=1.1, contrast=8)
