"""REF-0077 Astra explainer, fire chamber: a black warrior silhouette stands centred in a crimson fire chamber, arms
flung wide with a glowing cyan energy line between his hands; flame arcs lick the upper corners (start beats 021-033).
The reel is a landscape 2D explainer letterboxed in 9:16 (black above and below a central red band);
we stage the same band as a dark chamber: black ceiling and floor framing a crimson backdrop glow.
TARGET_CELL (2, 7) is the red chamber with the blue energy line."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Agneyastra Explainer: Silhouette Holds the Energy Line in the Fire Chamber"
TARGET_CELL = (2, 7)
CHECKLIST = [
    dict(item="Pitch-black warrior silhouette in a martial pose, full figure", src="art_style / shot_scale", tags=["arjuna"], min=0.01),
    dict(item="Saturated radial crimson backdrop glow", src="lighting", tags=["backdrop"], min=0.15),
    dict(item="Glowing cyan energy line between the hands", src="vfx_elements", tags=["energy_line"], min=0.003),
    dict(item="Flame arcs in the upper corners", src="vfx_elements / start_beats", tags=["flames"], min=0.01),
    dict(item="Jagged dark rock floor line", src="middle_beats", tags=["rocks"], min=0.01),
    dict(item="Floating embers", src="atmosphere", tags=["embers"], min=0.0005),
    dict(item="Flat straight-on theatre staging", src="camera_angle", cam=dict(pitch_min=-5, pitch_max=5)),
    dict(item="Black silhouette vs crimson glow, orange fire, electric cyan line; 2D cel look", src="palette / art_style", visual=True),
]
VISUAL = {7: "partial: crimson radial chamber, cyan line between hands, orange flame arcs, black letterbox like the reel; bloom tints the silhouette dark red instead of pure black, flames read as wing-like arcs"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = Vector((0, -12.5, 1.85))
    k.world_sky(zenith=(0, 0, 0), horizon=(0.0, 0.0, 0.0), strength=0.0)
    wall = k.mat("crimson_wall", (0.55, 0.03, 0.02), 1.0)
    blk = k.silhouette_mat("black", (0.008, 0.004, 0.004))
    k.tag(k.box("backdrop", (14, 0.2, 3.9), (0, 0.6, 1.95), wall), "backdrop")
    k.box("ceiling", (16, 8, 0.4), (0, -2, 4.1), blk)
    k.box("floor", (16, 14, 0.3), (0, -5, -0.15), blk)
    rnd = random.Random(3)
    R = []
    for i in range(16):
        x = -4.5 + i * 0.6 + rnd.uniform(-0.2, 0.2)
        R.append(k.cyl(f"rock{i}", rnd.uniform(0.15, 0.45), rnd.uniform(0.15, 0.55), (x, 0.2, 0), blk, seg=4, r2=0.0, smooth=False,
                       rot=(0, rnd.uniform(-15, 15), 0)))
    _s5.tag_all(k, R, "rocks")
    sil = k.silhouette_mat("sil", (0.006, 0.004, 0.004))
    h = k.hero("arjuna", (0, -0.3, 0), face=0, pose_name="stand", scale=1.12, silhouette=sil)
    _s5.repose(h, lambda hh, mv: _s5.arms_wide(hh, mv, lift=0.05))
    k.tag(h.rig, "arjuna")
    cy = k.emission("cyan_line", (0.3, 0.75, 1.0), 25)
    E = [k.cyl("energy_line", 0.025, 7.5, (-3.75, -0.35, 1.58), cy, seg=8, rot=(0, 90, 0)),
         k.sphere("energy_core", 0.05, (0, -0.4, 1.58), cy, seg=12)]
    for o in E:
        o.visible_shadow = False
    _s5.tag_all(k, E, "energy_line")
    fire = k.emission("fire", (1.0, 0.45, 0.05), 12)
    hot = k.emission("fire_hot", (1.0, 0.85, 0.3), 18)
    F = []
    for side in (-1, 1):
        for j in range(7):
            pts, ws = [], []
            x0 = side * rnd.uniform(3.0, 3.9)
            dx, dz = rnd.uniform(0.8, 1.8), rnd.uniform(0.5, 1.2)
            for t in range(9):
                u = t / 8
                pts.append((x0 - side * u * dx, 0.3, 3.75 - u * dz + 0.35 * dz * (u ** 2)))
                ws.append(0.22 * (1 - u) + 0.02)
            F.append(k.ribbon(f"flame{side}_{j}", pts, ws, hot if j % 3 == 0 else fire, up=(0, 1, 0)))
    for o in F:
        o.visible_shadow = False
    _s5.tag_all(k, F, "flames")
    k.tag(k.motes((0, 0.0, 2.6), (3.5, 0.3, 1.1), n=90, r=(0.015, 0.035), color=(1.0, 0.55, 0.1), strength=20, seed=4,
                  name="embers"), "embers")
    k.light("POINT", (0, 0.2, 1.6), color=(1.0, 0.12, 0.05), energy=500, size=0.3)
    k.light("AREA", (0, -0.1, 3.7), color=(1.0, 0.2, 0.08), energy=150, size=4, target=(0, 0.6, 1.5))
    k.camera(tuple(cam), (0, 0, 1.85), lens=38)
    k.post(bloom=0.7, bloom_threshold=0.9, posterize=9, ink=0.8, vignette=0.25, saturation=1.2, contrast=10)
