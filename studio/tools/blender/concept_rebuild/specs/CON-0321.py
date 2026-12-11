"""CON-0321 Hastinapura palace courtyard establishing shot: elevated three-quarter look diagonally down a sunlit sandstone
colonnade, crimson/ivory banners, gilded lion statues, patrolling guards and a foreground armored warrior anchor."""
import math
TITLE = "Hastinapura courtyard colonnade: banners, gilded lions, patrolling guards"
CHECKLIST = [
    dict(item="Grand sandstone colonnade with arches receding diagonally", src="camera / assets", tags=["colonnade"], min=0.2),
    dict(item="Crimson and ivory banners hanging along the colonnade", src="palette / vfx", tags=["banners"], min=0.03),
    dict(item="Gilded lion statues in the courtyard", src="description / assets", tags=["lions"], min=0.008),
    dict(item="Armored guards patrolling the walkway", src="description", tags=["guards"], min=0.005),
    dict(item="Foreground armored warrior anchoring the frame", src="style / description", tags=["warrior"], min=0.04, where="left"),
    dict(item="Elevated three-quarter angle looking down the colonnade", src="camera", cam=dict(pitch_max=-8, z_min=4)),
    dict(item="Warm afternoon sun, crisp colonnade shadows, sunlit dust motes", src="lighting / vfx", tags=["dust"], min=0.0005),
    dict(item="Palette: sandstone ochre, crimson/ivory, bronze-gold, cool slate shadow", src="palette", visual=True),
]
TARGET_CELL = (4, 2)
VISUAL = {}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(321)
    k.render_setup(samples=20, style="3d", exposure=-0.6)
    k.world_sky(zenith=(0.35, 0.5, 0.75), horizon=(0.95, 0.82, 0.6), ground=(0.4, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=235, elevation=32, color=(1.0, 0.82, 0.58), strength=4.0, angle=1.0)
    sand = k.mat_noise("sandstone", (0.55, 0.36, 0.17), (0.72, 0.52, 0.28), scale=3, rough=0.8, bump=0.3)
    pave = k.mat_noise("paving", (0.5, 0.36, 0.22), (0.66, 0.5, 0.32), scale=0.8, rough=0.85, bump=0.2)
    k.plane("courtyard", 160, 160, (0, 20, 0), pave)
    # colonnade running along +Y on the right side of the courtyard (one side of a hall, back wall behind)
    cols = k.hall(length=60, width=10, h=7, spacing=5, m=sand, wall_m=sand, arches=True, back_wall=False, roof=True, name="col")
    for o in cols:
        o.location.x += 9
        k.tag(o, "colonnade")
    k.tag(k.box("col_backwall", (0.8, 64, 13), (17, 28, 6.5), sand), "colonnade")
    k.tag(k.box("plinth", (14, 64, 0.8), (9, 28, 0.4), sand), "colonnade")
    # far palace front across the courtyard
    k.tag(k.box("palace", (40, 6, 18), (-14, 70, 9), sand), "colonnade")
    for i, x in enumerate((-28, -20, -8, 0)):
        k.tag(k.spire((x, 70, 18), h=12, r=3, m=sand, tiers=7, name=f"spire{i}"), "colonnade")
    # banners: tall crimson/ivory striped cloth hanging between pillars (ribbons with a soft sway)
    crimson = k.mat("crimson", (0.6, 0.03, 0.05), 0.7)
    ivory = k.mat("ivory", (0.85, 0.8, 0.7), 0.7)
    for i in range(1, 12):
        y = i * 5 - 2.5
        for j, mm in enumerate((crimson, ivory, crimson)):
            x0 = 3.6 + j * 0.45
            pts = [Vector((x0 + 0.15 * math.sin(t * 0.6 + i), y, 7.8 - t * 0.9)) for t in range(7)]
            b = k.ribbon(f"banner{i}_{j}", pts, [0.45] * 7, mm, up=(1, 0, 0))
            k.tag(b, "banners")
    # gilded lion statues on plinths along the courtyard edge
    gold = k.mat("gilt", (0.95, 0.66, 0.22), 0.28, metal=1.0)
    for i, y in enumerate((6, 16, 26, 36)):
        x = 1.0
        parts = [k.box(f"lp{i}", (1.6, 2.4, 1.2), (x, y, 0.6), sand),
                 k.sphere(f"lb{i}", 0.7, (x, y + 0.2, 1.75), gold, scale=(0.8, 1.4, 0.8)),
                 k.sphere(f"lm{i}", 0.6, (x, y - 0.6, 2.5), gold, scale=(1.1, 0.9, 1.1)),
                 k.sphere(f"lh{i}", 0.38, (x, y - 0.95, 2.6), gold),
                 k.cyl(f"ll{i}", 0.17, 0.9, (x - 0.3, y - 0.5, 1.6), gold, seg=8),
                 k.cyl(f"lr{i}", 0.17, 0.9, (x + 0.3, y - 0.5, 1.6), gold, seg=8)]
        k.tag(k.join(parts, f"lion{i}"), "lions")
    # patrolling guards along the walkway
    g = k.soldier_line(5.5, 5.5, 4, 1, kind="krk_kaurava_soldier", tag_name="guards")
    src = g[0]
    for i in range(1, 10):
        k.tag(k.instance(src, (5.0 + rnd.uniform(-0.6, 0.6), 4 + i * 4.5, 0.8), rnd.choice((0, 180)), 1.0), "guards")
    for i in range(6):
        k.tag(k.instance(src, (-6 + i * 1.6, 30 + rnd.uniform(-1, 1), 0), 180, 1.0), "guards")
    src.location.z = 0.8
    # foreground armored warrior (back three-quarter to camera) facing the courtyard
    h = k.hero("karna", (-2.6, -1.5, 0.0), face=160, pose_name="stand", scale=1.0)
    k.tag(h.rig, "warrior")
    # dust: real thin volume for shafts through the arches + sunlit motes
    k.volume_box((30, 70, 14), (4, 28, 7), density=0.006, color=(1.0, 0.85, 0.6), anisotropy=0.6)
    k.tag(k.motes((2, 14, 4), (10, 18, 4), n=350, r=(0.01, 0.025), color=(1.0, 0.8, 0.45), strength=6, seed=3), "dust")
    k.camera((-7.5, -10.0, 5.0), (1.5, 14.0, 1.2), lens=28)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.25, contrast=8, saturation=1.15)
