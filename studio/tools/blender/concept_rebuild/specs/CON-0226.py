"""CON-0226 Extreme wide aerial sanctuary: colossal moss-covered Hanuman monument on a jungle plateau beside a hilltop
shikhara temple, a two-tier waterfall dropping into a deep gorge, misty Himalayan valleys and storm light."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Colossal Mossy Hanuman Monument & Mountain Temple"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal moss-covered Hanuman stone monument overlooking gorge", src="description", tags=["monument"], min=0.04, where="left"),
    dict(item="Hilltop shikhara temple complex perched beside the monument", src="description", tags=["temple"], min=0.025, where="right"),
    dict(item="Cascading multi-tier waterfalls plunging down mountain gorge", src="description / style", tags=["waterfalls"], min=0.01),
    dict(item="Lush moss-emerald jungle cliffs and misty Himalayan valleys", src="lighting_plan", tags=["gorges"], min=0.35),
    dict(item="Sweeping elevated aerial establishing framing", src="camera_plan", cam=dict(lens_max=32, z_min=8.0)),
    dict(item="Diffused silver-gold god-rays piercing storm clouds across wet stone", src="lighting_plan", visual=True),
    dict(item="Sacred overgrown Gandhamadana grandeur (Hanuman built from a stone-skinned hero rig plus primitive tail, muzzle, crown and gada)",
         src="style / palette", visual=True),
]
VISUAL = {
    5: "partial: soft diffused overcast with misty layered ridges and a warm side key on the stone, but the god-ray shafts and storm-cloud deck are lost in the haze and the stone shows no wet sheen",
    6: "partial: a ~29 m moss-capped stone Hanuman with tail and gada on a jungle terrace, a shikhara temple on the next hill and a two-tier fall into a gorge read clearly; the crowned head reads bulbous, the canopy is faceted low-poly and the falls are flat sheets",
}

MON = (-24.0, 26.0, 18.0)      # monument terrace
TEM = (27.0, 44.0)             # temple hilltop


def _gorge_x(y):
    return 2.0 * math.sin(y * 0.05)


def _gorge_floor(y):
    s1 = 1 / (1 + math.exp(-(y - 70) * 1.5))     # headwall at y=70 (top tier)
    s2 = 1 / (1 + math.exp(-(y - 50) * 1.5))     # second step at y=50
    return -24 + 22 * s2 + 20 * s1


def height(x, y):
    z = 18 + 3 * math.sin(x * 0.07 + 1) * math.cos(y * 0.05) + 1.5 * math.sin(x * 0.19) * math.sin(y * 0.13)
    z += 0.5 * max(0.0, y - 120) + 0.003 * max(0.0, y - 120) ** 2
    z += 14 * math.exp(-((x - TEM[0]) ** 2 + (y - TEM[1]) ** 2) / 18 ** 2)
    # flat terraces for the monument and the temple
    d = math.hypot(x - MON[0], y - MON[1])
    w = 1 / (1 + math.exp((d - 11) * 0.8))
    z = z * (1 - w) + MON[2] * w
    d = math.hypot(x - TEM[0], y - TEM[1])
    w = 1 / (1 + math.exp((d - 8) * 0.8))
    z = z * (1 - w) + 31.5 * w
    # steep flat-bottomed gorge
    gf = _gorge_floor(y)
    if gf < z:
        g = math.exp(-((x - _gorge_x(y)) / 11.0) ** 4) / (1 + math.exp((y - 78) * 0.6))
        z = z - (z - gf) * g
    return z


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import _agent1
    import _agent2
    import _agent3
    import _agent5
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    # slate storm sky with a warm ivory break low behind the peaks
    k.world_sky(zenith=(0.12, 0.15, 0.19), horizon=(0.62, 0.6, 0.52), ground=(0.05, 0.07, 0.05), strength=1.6,
                sun_dir=(-0.5, 0.85, 0.25), sun_color=(1.0, 0.88, 0.62), sun_glow=0.6, glow_size=0.012)

    land_m = _agent2.slope_mat("jungle_cliff", top=(0.03, 0.1, 0.025), top2=(0.08, 0.18, 0.05), side=(0.16, 0.15, 0.13),
                               side2=(0.3, 0.27, 0.21), cut=0.62, soft=0.12, scale=0.08, bump=0.6, wet=0.45)
    land = _agent5.terrain(k, "land", (320, 320), (0, 40, 0), None, res=220,
                           floor=lambda x, y, z: height(x, y + 40))
    land.data.materials.append(land_m)
    k.tag(land, "gorges")
    canopy_m = k.mat_noise("canopy", (0.015, 0.06, 0.015), (0.09, 0.2, 0.05), scale=1.6, rough=0.8, bump=0.8)
    can = _agent2.scatter_on(k, height, (0, 40), (120, 100), 3200, r=(1.4, 3.4), m=canopy_m, seed=5, max_slope=1.2,
                             avoid=((MON[0], MON[1], 12), (TEM[0], TEM[1], 10)))
    k.tag(can, "gorges")
    rock_m = k.mat_noise("far_rock", (0.2, 0.21, 0.22), (0.34, 0.34, 0.34), scale=0.05, rough=0.9, bump=0.5)
    for i, (x, y, sx, sz) in enumerate(((-120, 250, 70, 95), (-20, 290, 90, 120), (90, 260, 70, 90), (170, 230, 60, 70))):
        k.tag(_agent3.crag(k, (x, y, 30), (sx, 45, sz), rock_m, seed=i, strength=0.12, size=0.25, name=f"peak{i}"), "gorges")

    # colossal Hanuman: a stone-skinned rig at 16x (~29 m) with primitive tail, muzzle, crown and gada
    stone_m = _agent2.slope_mat("moss_stone", top=(0.05, 0.15, 0.04), top2=(0.12, 0.24, 0.07), side=(0.3, 0.27, 0.21),
                                side2=(0.45, 0.4, 0.31), cut=0.35, soft=0.15, scale=1.5, bump=0.4, wet=0.3)
    S = 16.0
    face = 22.0
    h = k.hero("arjuna", MON, face=face, pose_name="stand", scale=S, silhouette=stone_m, tag_name="monument")
    bpy.context.view_layer.update()
    R = Matrix.Rotation(math.radians(face), 4, "Z")
    base = Vector(MON)
    hd = _agent2.head_pos(h)
    fwd = R @ Vector((0, -1, 0))
    parts = [k.sphere("muzzle", 0.075 * S, tuple(hd + fwd * 0.09 * S + Vector((0, 0, -0.04 * S))), stone_m, seg=16,
                      scale=(1.0, 0.8, 0.75)),
             k.cyl("crown", 0.06 * S, 0.16 * S, tuple(hd + Vector((0, 0, 0.09 * S))), stone_m, seg=12, r2=0.015 * S)]
    tail = [base + R @ (Vector(p) * S) for p in ((0, 0.12, 0.95), (0.2, 0.45, 0.7), (0.5, 0.7, 1.1), (0.6, 0.65, 1.8),
                                                 (0.45, 0.45, 2.2), (0.3, 0.35, 2.15))]
    parts.append(_agent1._tube(k, tail, [0.06 * S, 0.07 * S, 0.065 * S, 0.055 * S, 0.045 * S, 0.03 * S], stone_m,
                               Vector((1, 0, 0)), "tail", seg=16))
    hp, _ = _agent2.hand_pos(h, "R")
    parts.append(_agent1.gada(k, tuple(hp), 1.25 * S, stone_m, dir=tuple(R @ Vector((0.25, 0.1, 1.0))), name="mon_gada"))
    parts.append(k.box("plinth", (1.3 * S, 1.1 * S, 3.0), (MON[0], MON[1], MON[2] - 0.5), stone_m))
    for o in parts:
        k.tag(o, "monument")

    # hilltop temple complex: walled terrace, main shikhara, two sub-shrines, a mandapa
    t_m = _agent2.slope_mat("temple_stone", top=(0.08, 0.16, 0.05), top2=(0.14, 0.22, 0.08), side=(0.36, 0.3, 0.2),
                            side2=(0.5, 0.42, 0.28), cut=0.6, scale=2.0, bump=0.4, wet=0.25)
    tz = 31.5
    tx, ty = TEM
    tparts = [k.box("t_terrace", (17, 15, 3.0), (tx, ty, tz), t_m),
              k.spire((tx, ty + 2, tz + 1.5), h=24.0, r=4.6, m=t_m, tiers=10, name="t_main"),
              k.box("t_garbha", (8.5, 8.5, 4.5), (tx, ty + 2, tz + 3.0), t_m),
              k.box("t_mandapa", (7, 6, 3.6), (tx - 0.5, ty - 5.5, tz + 2.8), t_m),
              k.spire((tx - 0.5, ty - 5.5, tz + 4.6), h=6.0, r=3.2, m=t_m, tiers=5, name="t_mroof"),
              k.spire((tx - 6.5, ty + 5, tz + 1.5), h=11.0, r=2.2, m=t_m, tiers=6, name="t_sub1"),
              k.spire((tx + 6.5, ty + 5, tz + 1.5), h=11.0, r=2.2, m=t_m, tiers=6, name="t_sub2")]
    for o in tparts:
        k.tag(o, "temple")

    # two-tier waterfall: headwall at y=70 then a second drop at y=50, foaming into the gorge
    water_m = k.mat("falls_foam", (0.85, 0.9, 0.9), rough=0.3, emit=(0.8, 0.86, 0.86), emit_strength=0.25)
    for (y, z0, z1, w, n) in ((69.0, 18.0, -2.0, 8.0, 16), (49.0, -2.0, -24.0, 10.0, 18)):
        f = _agent3.waterfall(k, (_gorge_x(y), y, z0), z1, w, water_m, n=n, seed=int(y), name=f"falls{int(y)}")
        k.tag(f, "waterfalls")
        sp = k.motes((_gorge_x(y), y - 2.5, z1 + 2.0), (w * 0.8, 3.0, 2.5), n=160, r=(0.15, 0.4), color=(0.88, 0.92, 0.92),
                     strength=0.8, seed=int(y), name=f"spray{int(y)}")
        k.tag(sp, "waterfalls")
    river_m = k.mat("river", (0.18, 0.26, 0.24), rough=0.08)
    k.tag(k.plane("pool_hi", 22, 20, (_gorge_x(60), 60, -1.4), river_m), "waterfalls")
    k.tag(k.plane("river", 24, 170, (0, -35, -23.4), river_m), "waterfalls")
    # gorge mist band
    for i, y in enumerate((20, 0, -20)):
        _agent2.haze_card(f"gorge_mist{i}", (_gorge_x(y), y, -12), (40, 14), color=(0.75, 0.8, 0.8), alpha=0.1, rot=(80, 0, 0),
                          strength=0.8)

    # storm cloud deck behind the peaks and a few silver-gold shafts through the break onto the monument
    cloud_m = k.mat("storm_cloud", (0.36, 0.38, 0.42), rough=1.0)
    _agent2.cloud_bank((-20, 330, 150), (220, 25, 25), n=16, r=(28, 55), m=cloud_m, seed=3, squash=0.45, disp=6)
    for r in _agent1.open_rays(k, (-70, 260, 140), (-22, 28, 20), n=6, length=230, spread=6, width=(2, 6),
                               color=(1.0, 0.9, 0.7), strength=0.15, seed=4, name="godray"):
        r.visible_shadow = False
    k.sun(azimuth=-55, elevation=30, color=(1.0, 0.88, 0.66), strength=3.0, angle=3.0)

    k.camera((12.0, -72.0, 50.0), (-1.0, 40.0, 33.0), lens=28)
    k.post(mist=(80, 260, (0.66, 0.69, 0.68), 0.55), bloom=0.3, bloom_threshold=0.9, contrast=8, vignette=0.25, saturation=1.05)
