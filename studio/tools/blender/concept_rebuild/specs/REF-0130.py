"""REF-0130 (reel rebuild, 9:16) Ghatotkacha's night-illusion war: a titan-scale rakshasa silhouette strides across a
blood-red sunset field, horned crown against a pale slate-teal sky, a winged rakshasa swarm wheeling overhead, smoky
peaks and a dark host of spiked warriors in the foreground. Crimson, charcoal, slate teal; anime cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Titan Rakshasa over the Blood-Red Field"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Titan-scale silhouette on the sunset field", src="end_beats 081-085 / mahabharata_application", tags=["titan"], min=0.06),
    dict(item="Winged swarm silhouettes in the sky", src="vfx_elements / middle_beats", tags=["swarm"], min=0.01, where="upper_half"),
    dict(item="Dark spiked battle host in the foreground", src="middle_beats 062-066", tags=["host"], min=0.04, where="bottom"),
    dict(item="Smoky peaks and drifting battle smoke", src="atmosphere / vfx_elements", tags=["peaks", "smoke"], min=0.01),
    dict(item="Low-angle wide battlefield framing", src="camera_angle / shot_scale", cam=dict(z_max=3.0, pitch_min=0)),
    dict(item="Blood-red sunset sky with crimson rim light over pale slate-teal zenith; charcoal shadows", src="lighting / palette", visual=True),
    dict(item="Grim dark-fantasy menace, cel-shaded painted look", src="atmosphere / art_style", visual=True),
]
VISUAL = {5: "pass: blood-red and orange sunset bands under a muted mauve-teal zenith, crimson-lit ground with long shadows, charcoal silhouettes of titan, host and swarm",
          6: "partial: grim menace reads (horned titan looming over a spear host, wheeling winged swarm) with a posterized cel look; the swarm renders grey-brown not black, the titan is a scaled hero rig (no rakshasa anatomy), and the zenith is mauve rather than pale slate teal"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(130)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.42, 0.44), horizon=(0.85, 0.12, 0.06), ground=(0.12, 0.03, 0.02), strength=1.2,
                sun_dir=(0.1, 1.0, 0.03), sun_color=(1.0, 0.3, 0.1), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=175, elevation=3, color=(1.0, 0.25, 0.1), strength=4.0)
    k.ground(size=900, c1=(0.3, 0.07, 0.04), c2=(0.45, 0.12, 0.06), scale=0.2, bump=0.4)
    cam = Vector((0, -12, 1.6))
    black = k.emission("black_m", (0.01, 0.006, 0.006), 1.0)
    # titan: rigged hero as a black silhouette, 14x scale, with horns
    h = k.hero("karna", (3, 58, 0), face=-15, pose_name="braced", scale=25.0, silhouette=black, tag_name="titan")
    bpy.context.view_layer.update()
    hp = h.rig.matrix_world @ h.pb["head"].matrix
    hd = hp.translation + Vector((0, 0, 5.5))
    for sx in (-1, 1):
        horn = k.cyl(f"horn{sx}", 1.4, 8.5, (0, 0, 0), black, seg=8, r2=0.0)
        p0, p1 = hd + Vector((sx * 1.9, 0, 0)), hd + Vector((sx * 7.0, 0, 6.5))
        horn.location = p0
        horn.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        k.tag(horn, "titan")
    # smoky peaks and drifting smoke
    pk = k.mat("peak_m", (0.08, 0.05, 0.06), 1.0)
    k.tag(k.mountains((0, 320), 700, 80, depth=40, m=pk, seed=4, name="peaks"), "peaks")
    sm = k.glow_falloff("smoke_m", (0.35, 0.12, 0.1), 1.0, 1.3)
    S = [k.sphere(f"smoke{i}", rnd.uniform(10, 22), (rnd.uniform(-90, 90), rnd.uniform(110, 200), rnd.uniform(5, 30)), sm, seg=16,
                  scale=(2.2, 1, 0.6)) for i in range(12)]
    so = k.join(S, "smoke"); so.visible_shadow = False
    k.tag(so, "smoke")
    # winged rakshasa swarm wheeling above
    k.tag(A.wing_swarm((0, 90, 60), (40, 25, 22), n=55, span=(1.5, 4.0), m=black, seed=3, face_to=tuple(cam)), "swarm")
    # dark spiked host in the foreground (kit soldiers as charcoal silhouettes, spears up)
    host = k.silhouette_mat("host_sil", (0.03, 0.01, 0.01))
    for j, (y, n) in enumerate(((1.0, 6), (4.0, 9), (8, 12))):
        k.soldier_line(-6 - j * 3, 6 + j * 3, y, n, kind="krk_kaurava_soldier_b", m=host, seed=j, face=180, jitter=0.6, tag_name="host")
    for i in range(30):
        x, y = rnd.uniform(-8, 8), rnd.uniform(1, 12)
        k.tag(k.cyl(f"spear{i}", 0.03, rnd.uniform(3.0, 4.2), (x, y, 0), host, seg=5, r2=0.0, rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0)), "host")
    # crimson rim light behind the host, pale teal fill from above
    k.light("AREA", (0, 25, 4), color=(1.0, 0.15, 0.06), energy=4000, size=12, target=(0, 4, 1.5))
    k.light("AREA", (0, -6, 12), color=(0.9, 0.25, 0.12), energy=1500, size=15, target=(0, 6, 0))
    k.camera(tuple(cam), (0, 40, 14), lens=24)
    k.post(mist=(30, 250, (0.7, 0.12, 0.07), 0.45), bloom=0.2, posterize=9, ink=0.8, vignette=0.35, saturation=1.15, contrast=10)
