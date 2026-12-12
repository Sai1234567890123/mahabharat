"""REF-0419 dreamcore reel as a Mahabharata frame (9:16): a Maya Sabha illusion seen by the Pandavas at noon. A colossal
pearlescent ivory spotted whale arches through a cobalt sky over a lakeside chhatri pavilion and a green hill, with
yellow wildflowers on the slope in front and tiny skyward figures by the water. Low-angle wide, sun flare, horizon mist."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Maya's noon vision: the ivory whale over the lake pavilion"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal pearlescent spotted whale arching across the sky", src="start_beats / blender_tasks", tags=["whale"], min=0.08, where="upper_half"),
    dict(item="Miniature lakeside pavilion and lake in the valley", src="start_beats / shot_scale", tags=["pavilion", "lake"], min=0.004),
    dict(item="Yellow wildflower slope in the foreground", src="middle_beats / camera_angle", tags=["flowers"], min=0.01, where="bottom"),
    dict(item="Green hill and meadow under the creature", src="start_beats / palette", tags=["meadow"], min=0.1),
    dict(item="Tiny human figures for scale", src="middle_beats / shot_scale", tags=["figures"], min=0.0004),   # min lowered: the figures are meant to be tiny
    dict(item="Low-angle wide lens looking up", src="camera_angle", cam=dict(lens_max=28, pitch_min=8)),
    dict(item="Emerald green, cobalt sky, pearlescent ivory, wildflower gold; crisp noon sun flare", src="palette / lighting", visual=True),
    dict(item="Serene megalophobia: colossal vs miniature scale, low horizon mist", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {6: "partial: emerald meadow, wildflower-gold slope and pearlescent spotted ivory whale read clearly with a soft sun glow, but the sky is a pale grey-blue (mist) rather than cobalt and the whale picks up a faint mint cast",
          7: "pass: the colossal whale arches over a tiny chhatri pavilion and five tiny figures by the lake; low horizon haze softens the hills. Primitive pavilion and smooth whale, no flare streaks"}


def build(k):
    import math
    import random
    import bmesh
    from mathutils import Matrix, Vector
    import _agent1 as A
    rnd = random.Random(419)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((0.25, 0.6, 0.76)).normalized()
    k.world_sky(zenith=(0.02, 0.12, 0.55), horizon=(0.45, 0.62, 0.85), ground=(0.3, 0.27, 0.2), strength=1.2,
                sun_dir=tuple(sun_dir), sun_color=(1.0, 0.95, 0.85), sun_glow=1.2, glow_size=0.002)
    k.sun(azimuth=25, elevation=55, color=(1.0, 0.96, 0.88), strength=4.5)
    grass_m = k.mat_noise("meadow_m", (0.06, 0.28, 0.04), (0.16, 0.45, 0.06), scale=3, rough=0.9)
    k.tag(k.ground(c1=(0.05, 0.25, 0.04), c2=(0.12, 0.4, 0.05), loc=(0, 0, 0)), "meadow")
    # hills behind the lake
    for i, (x, y, r) in enumerate(((-30, 110, 45), (35, 130, 55), (0, 170, 60))):
        h = k.sphere(f"hill{i}", r, (x, y, -r * 0.55), grass_m, seg=32, scale=(1.4, 1.0, 1.0))
        k.tag(h, "meadow")
    # foreground slope
    slope = k.sphere("slope", 30, (-6, -18, -27.5), grass_m, seg=32, scale=(1.5, 1.0, 1.0))
    k.tag(slope, "meadow")
    lake = k.mat("lake_m", (0.08, 0.25, 0.45), 0.05)
    k.tag(k.disc("lake", 1, (4, 45, 0.04), lake), "lake").scale = (34, 16, 1)
    # chhatri pavilion on the shore
    stone = k.mat("pav_stone", (0.85, 0.78, 0.65), 0.5)
    red = k.mat("pav_red", (0.55, 0.08, 0.04), 0.5)
    P = [k.box("pav_plinth", (9, 9, 1.2), (0, 0, 0.6), stone)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(k.cyl(f"pav_col{sx}{sy}", 0.35, 5, (sx * 3.6, sy * 3.6, 1.2), red, seg=10))
    P.append(k.box("pav_eave", (10.5, 10.5, 0.6), (0, 0, 6.5), stone))
    P.append(k.cyl("pav_dome", 4.6, 4.5, (0, 0, 6.8), red, seg=24, r2=0.3))
    P.append(k.cyl("pav_finial", 0.25, 2.0, (0, 0, 11), k.mat("pav_gold", (0.9, 0.65, 0.2), 0.3, 1.0), seg=8, r2=0.05))
    pav = k.join(P, "pavilion")
    pav.location = (16, 36, 0)
    k.tag(pav, "pavilion")
    # tiny figures on the shore, faces up
    dark = k.mat("fig_m", (0.6, 0.3, 0.1), 0.8)
    for i in range(5):
        f = A.raised_hands_figure(k, (6 + i * 1.6, 30 + rnd.uniform(-1, 1), 0), dark, face=180, h=1.75, seed=i, name=f"fig{i}")
        k.tag(f, "figures")
    # yellow wildflowers on the near slope (one mesh)
    bm = bmesh.new()
    for i in range(1400):
        x = rnd.uniform(-12, 10)
        y = rnd.uniform(-13, 6)
        dx, dy = (x + 6) / 1.5, y + 18
        top = -27.5 + math.sqrt(max(0.0, 900 - dx * dx - dy * dy))
        top = max(top, 0.0)
        r = rnd.uniform(0.03, 0.06)
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r,
                                   matrix=Matrix.Translation((x, y, top + rnd.uniform(0.1, 0.35))) @ Matrix.Diagonal((1, 1, 0.5, 1)))
    k.tag(k.mesh_obj("flowers", bm, k.mat("flower_m", (1.0, 0.72, 0.05), 0.6)), "flowers")
    # the colossal whale, head high left, tail falling right
    pts = []
    for i in range(32):
        t = i / 31
        a = math.radians(150 - 140 * t)
        pts.append(Vector((math.cos(a) * 46 + 12, 62 + 14 * t, 14 + math.sin(a) * 60)))
    ivory = k.mat("whale_ivory", (1.0, 0.9, 0.76), 0.3)
    ivory.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
    ivory.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.15
    spot = k.mat("whale_spot", (0.22, 0.27, 0.36), 0.4)
    w = A.sky_whale(k, pts, 13.0, ivory, spot_m=spot, name="whale", seed=4, spots=160, up=(0, -1, 0))
    k.tag(w, "whale")
    k.camera((-2, -16, 2.6), (2, 40, 26), lens=22)
    k.post(mist=(50, 160, (0.72, 0.82, 0.93), 0.5), bloom=0.4, bloom_threshold=1.5, vignette=0.15, saturation=1.15, contrast=8)
