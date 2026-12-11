"""REF-0121 Hastinapura sunset colonnade (the reel's closing beat, our staging): a long warm sandstone arcade of pointed
arches, low gold sun raking through the arches into striped light pools on the floor, a lone figure silhouetted at the
far end against a peach-violet sky, white doves sweeping through. Painterly 3D with soft bloom."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapura Colonnade at Golden Hour"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warm arched colonnade receding in depth", src="end beats (087-100) / mahabharata_application", tags=["colonnade"], min=0.25),
    dict(item="Lone silhouetted figure in the colonnade", src="end beats (087-100)", tags=["krishna"], min=0.0008),  # lowered from 0.003: the reel beat is a tiny lone silhouette deep in the arcade
    dict(item="Golden sunlight pools striping the floor", src="lighting", tags=["floor"], min=0.08),
    dict(item="Peach-violet sunset sky with cloud ribbons", src="lighting / vfx_elements", tags=["sky_clouds"], min=0.01),
    dict(item="White dove flock sweeping through", src="start beats (023-035) / blender_tasks", tags=["doves"], min=0.001),
    dict(item="Eye-level wide architectural angle", src="camera_angle", cam=dict(z_max=1.8, pitch_min=-5)),
    dict(item="Painterly gouache look: sunset peach, dusty rose, amber-gold, indigo shadow, soft bloom", src="art_style / palette", visual=True),
]
VISUAL = {6: "partial: warm sandstone arcade with low gold sun striping the floor, a lone dark figure at the far end and doves in the vault read as the colonnade beat; the look is clean 3D rather than gouache brushwork (kuwahara too soft at preview), the indigo shadow side is weak and the sky clouds only show through the far opening"}


def build(k):
    import math
    import bpy
    import _agent2 as A
    rnd = random.Random(21)
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.22, 0.2, 0.42), horizon=(1.0, 0.62, 0.48), ground=(0.3, 0.2, 0.2), strength=1.3,
                sun_dir=(-0.6, 1.0, 0.08), sun_color=(1.0, 0.7, 0.4), sun_glow=3.0, glow_size=0.2)
    k.sun(azimuth=215, elevation=12, color=(1.0, 0.7, 0.38), strength=6.0, angle=1.0)
    stone = k.mat_noise("sandstone_m", (0.75, 0.5, 0.34), (0.88, 0.66, 0.46), scale=1.0, rough=0.85, bump=0.3)
    roof = k.mat_noise("roof_m", (0.55, 0.32, 0.22), (0.7, 0.45, 0.3), scale=1.0, rough=0.9, bump=0.2)
    objs = k.hall(length=60, width=8, h=6, spacing=4, m=stone, wall_m=roof, arches=True, back_wall=False, roof=True, name="arcade")
    k.tag(k.join(objs, "colonnade"), "colonnade")
    floor = k.mat_noise("floor_m", (0.7, 0.48, 0.36), (0.8, 0.58, 0.44), scale=0.4, rough=0.6, bump=0.1)
    k.tag(k.plane("floor", 12, 70, (0, 28, 0.02), floor), "floor")
    k.ground(size=400, c1=(0.45, 0.3, 0.25), c2=(0.6, 0.42, 0.32), scale=0.3, bump=0.2)
    # lone figure far down the arcade, silhouetted (black emission so the painterly post keeps it dark)
    blk = k.emission("sil_m", (0.02, 0.015, 0.03), 1.0)
    k.hero("krishna", (0.6, 17, 0), face=20, pose_name="stand", silhouette=blk)
    # cloud ribbons in the open sky beyond the arcade end and beside it
    cm = k.emission("cloud_m", (0.95, 0.55, 0.55), 1.1)
    for i in range(6):
        y = 100 + i * 12
        x0 = rnd.uniform(-45, -30)
        pts = [(x0 + j * 10, y, 5 + i * 2.5 + 2 * math.sin(j * 0.9 + i)) for j in range(9)]
        k.tag(k.ribbon(f"cloud{i}", pts, [0.5, 3, 6, 8, 8, 6, 4, 2, 0.5], cm, up=(0, 1, 0)), "sky_clouds")
    # doves: little white V cards sweeping across the arcade
    dove = k.emission("dove_m", (1.0, 0.97, 0.92), 1.5)
    D = []
    for i in range(22):
        t = i / 21
        c = (-3 + 8 * t + rnd.uniform(-0.6, 0.6), 7 + 10 * t + rnd.uniform(-1, 1), 2.8 + 2.5 * math.sin(t * 3) + rnd.uniform(-0.4, 0.4))
        s = rnd.uniform(0.18, 0.3)
        D.append(k.ribbon(f"dove{i}", [(c[0] - s, c[1], c[2] + s * 0.4), (c[0], c[1], c[2]), (c[0] + s, c[1], c[2] + s * 0.5)],
                          [0.03, s * 0.5, 0.03], dove, up=(0, 1, 0)))
    k.tag(k.join(D, "doves"), "doves")
    k.tag(k.motes((0, 10, 1.5), (3, 8, 1.2), n=120, r=(0.01, 0.025), color=(1.0, 0.85, 0.5), strength=5, seed=2), "motes")
    k.light("AREA", (0, -3, 3), color=(0.55, 0.5, 0.85), energy=150, size=6, target=(0, 10, 1.5))
    k.camera((1.2, -3.0, 1.55), (-0.3, 30, 2.4), lens=22)
    k.post(mist=(30, 150, (1.0, 0.65, 0.55), 0.15), bloom=0.7, kuwahara=5, contrast=8, saturation=1.15, vignette=0.25,
           tint=(1.0, 0.85, 0.8, 0.08))
