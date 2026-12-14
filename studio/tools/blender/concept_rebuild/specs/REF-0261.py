"""REF-0261 Arjuna's golden astra volley over a misty river valley: low 9:16 hero angle from behind/below a mossy crag.
Arjuna (white-robed tint) at full draw on the crag top, the Gandiva glowing gold, fires a fan of golden arrow streaks
across a jade-teal river gorge; on the far bank the volley lands as a radiant golden starburst dome with white-water
spray and tumbling boulders, a line of Kaurava foot soldiers scattering on the shore. Cool overcast mist everywhere,
the only warm light is the gold VFX. Stylized 3D (Nezha-like PBR), no ink."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arjuna's Golden Volley over the River Gorge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing a glowing golden bow on the crag", src="start_beats / camera_angle", tags=["arjuna"], min=0.02),
    dict(item="Misty rock crag he stands on", src="start_beats", tags=["crag"], min=0.08),
    dict(item="River with white-water spray in the valley", src="middle_beats / palette", tags=["river"], min=0.03),
    dict(item="Glowing golden arrow streaks across the river", src="vfx_elements", tags=["arrows"], min=0.004),
    dict(item="Radiant golden starburst explosion on the far bank", src="end_beats / vfx_elements", tags=["burst"], min=0.01),
    dict(item="Wide valley establishing angle past the archer", src="camera_angle / shot_scale", cam=dict(lens_max=28)),
    dict(item="Cool overcast mountain mist punctured by blinding golden VFX light", src="lighting", visual=True),
    dict(item="Jade-teal mist, slate rock greys, white foam, radiant gold-amber", src="palette", visual=True),
]
VISUAL = {
    6: "pass: flat cool overcast mist over the whole gorge; the only warm light is the gold bow glow, the arrow streaks and the far-bank burst",
    7: "partial: jade-teal mist and water, slate-green rock, white foam patches and gold-amber burst match; the crags read soft green-grey rather than hard slate and the arrow streaks are thin",
}
# arjuna min lowered to 0.02: this is the wide valley establishing shot, the archer stands at the frame edge over the gorge
# Arjuna = arjuna rig with a light white tint (white-robed archer); foes = kit Kaurava soldiers on the far bank


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(261)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.45, 0.46), horizon=(0.66, 0.76, 0.74), ground=(0.2, 0.26, 0.25), strength=1.0)
    k.sun(azimuth=150, elevation=35, color=(0.8, 0.9, 0.92), strength=1.2)
    cam = Vector((-1.8, -4.4, 5.3))
    top = Vector((0.0, 0.0, 3.0))
    # crag: displaced slate mass, flat-ish top at z ~3, moss tint
    slate = k.mat_noise("slate", (0.13, 0.15, 0.15), (0.3, 0.33, 0.32), scale=1.2, rough=0.9, bump=0.6)
    moss = k.mat_noise("moss", (0.1, 0.2, 0.14), (0.2, 0.32, 0.22), scale=2.0, rough=0.95, bump=0.5)
    c = A4.rock_mass(k, "crag", (0.4, 1.0, -3.0), (3.4, 3.0, 6.0), slate, disp=0.7, size=1.6, seed=3, flat_top=0.96)
    c2 = A4.rock_mass(k, "crag_moss", (-2.6, 2.5, -4.0), (2.2, 2.4, 5.5), moss, disp=0.6, size=1.4, seed=5)
    c3 = A4.rock_mass(k, "crag_low", (3.0, -1.0, -6.0), (2.5, 2.0, 5.0), slate, disp=0.6, size=1.4, seed=8)
    k.tag([c, c2, c3], "crag")
    # Arjuna at full draw, robe tinted white, firing right-and-away across the gorge
    h = k.hero("arjuna", tuple(top), face=55, pose_name="bow_full_draw", tag_name="arjuna")
    A2.tint_hero(h, (0.92, 0.94, 0.95), fac=0.35, blend="COLOR")
    A3.no_hero_subsurf()
    grip, spt = A1.drawn_bow(k, h, tag_name="arjuna")
    gold = k.emission("bow_gold", (1.0, 0.7, 0.2), 5.0)
    for o in bpy.data.objects:
        if o.name.lower().startswith(("gandiva", "bow")) and o.type == "MESH":
            k.set_mat(o, gold)
    aura = k.glow_falloff("bow_aura", (1.0, 0.7, 0.2), 1.3, 1.6)
    k.tag(k.sphere("bow_aura", 0.7, tuple(grip), aura, seg=16, scale=(0.4, 0.4, 1.2)), "bow_glow")
    # far-bank impact point and the volley of golden streaks
    imp = Vector((16.0, 52.0, -7.0))
    am = k.emission("arrow_gold", (1.0, 0.78, 0.3), 4.0)
    S = []
    d0 = (imp - grip)
    for i in range(9):
        end = imp + Vector((rnd.uniform(-5, 5), rnd.uniform(-4, 4), rnd.uniform(-1, 3)))
        start = grip + d0.normalized() * rnd.uniform(1.0, 6.0)
        mid = start.lerp(end, 0.5) + Vector((0, 0, rnd.uniform(1.5, 4.0)))
        pts = A2.bezier(start, mid, end, n=16)
        S.append(A3.streak(k, f"volley{i}", pts, [0.06 + 0.3 * j / 16 for j in range(17)], am, tuple(cam)))
    k.tag(S, "arrows")
    # river gorge: teal water with white foam, valley walls, far mountains
    water = k.mat_noise("river", (0.08, 0.3, 0.3), (0.75, 0.85, 0.82), scale=0.25, rough=0.25, bump=0.3)
    rv = k.plane("river", 30, 260, (6, 130, -9.0), water)
    foam = k.emission("foam", (0.9, 0.95, 0.95), 1.2)
    F = []
    for i in range(26):
        y = rnd.uniform(18, 120)
        x = 6 + rnd.uniform(-10, 10)
        F.append(k.sphere(f"foam{i}", 1.0, (x, y, -9.0), foam, seg=10, scale=(rnd.uniform(1.5, 4), rnd.uniform(0.4, 1), 0.25)))
    # spray column at the impact
    for i in range(18):
        p = imp + Vector((rnd.uniform(-5, 5), rnd.uniform(-3, 3), rnd.uniform(-2, 6)))
        F.append(k.sphere(f"spray{i}", rnd.uniform(0.8, 2.0), tuple(p), foam, seg=10))
    k.tag([rv] + F, "river")
    wall = k.mat_noise("valley", (0.16, 0.22, 0.21), (0.3, 0.36, 0.34), scale=0.4, rough=0.95, bump=0.5)
    W = []
    for i, (x, y, sx, sz) in enumerate(((-18, 40, 12, 26), (-22, 90, 16, 40), (34, 70, 14, 34), (30, 130, 18, 50),
                                         (-10, 170, 30, 60), (6, 200, 40, 75))):
        W.append(A4.rock_mass(k, f"wall{i}", (x, y, -12), (sx, sx * 0.8, sz), wall, disp=2.0, size=6.0, seed=10 + i))
    trees = k.mat("pines", (0.06, 0.16, 0.12), 0.9)
    for i in range(40):
        x = rnd.choice((-1, 1)) * rnd.uniform(12, 22) + 6
        y = rnd.uniform(25, 110)
        W.append(k.cyl(f"pine{i}", rnd.uniform(0.8, 1.4), rnd.uniform(4, 7), (x, y, -9.5), trees, seg=7, r2=0.05))
    k.tag(W, "valley")
    # starburst dome + gold spark spikes + boulders + scattering foes on the far bank
    k.tag(k.sphere("burst_dome", 6.0, tuple(imp + Vector((0, 0, 2))), k.glow_falloff("dome", (1.0, 0.72, 0.25), 1.5, 1.8),
                   seg=24), "burst_glow")
    k.tag(A3.starburst(k, tuple(imp + Vector((0, -2, 3))), 22, r=(6, 15), w=1.0, m=k.emission("spike", (1.0, 0.62, 0.12), 3.0),
                       cam=tuple(cam), seed=4), "burst")
    k.tag(k.sphere("burst_core", 2.2, tuple(imp + Vector((0, -2, 2.5))), k.emission("core", (1.0, 0.75, 0.3), 4.0), seg=16),
          "burst")
    boulder = k.mat("boulder", (0.25, 0.27, 0.27), 0.9)
    B = [k.sphere(f"boulder{i}", rnd.uniform(0.6, 1.5), tuple(imp + Vector((rnd.uniform(-9, 9), rnd.uniform(-5, 5),
                                                                              rnd.uniform(1, 9)))), boulder, seg=8)
         for i in range(10)]
    k.tag(B, "debris")
    foes = k.soldier_line(imp.x - 12, imp.x - 4, imp.y - 6, 8, kind="krk_kaurava_soldier", seed=2, face=200,
                          tag_name="foes")
    for o in (foes if isinstance(foes, list) else [foes]):
        try:
            o.location.z = -8.6
        except AttributeError:
            pass
    k.ground(size=600, c1=(0.12, 0.17, 0.16), c2=(0.2, 0.25, 0.23), scale=0.2, loc=(0, 0, -9.3))
    # mist sheets in the gorge (see-through)
    mm = A5.mist_card_mat("mist", color=(0.75, 0.86, 0.85), alpha=0.22, strength=0.9)
    M = []
    for i, (y, z, w) in enumerate(((20, -4, 40), (40, -2, 60), (70, 2, 90), (110, 6, 140), (30, 4, 50))):
        M.append(k.plane(f"mist{i}", w, w * 0.25, (6, y, z), mm, rot=(80, 0, 0)))
    k.tag(M, "mist")
    # warm gold light from the bow and the impact, cool fill
    k.light("POINT", tuple(grip + Vector((0.3, -0.3, 0.2))), color=(1.0, 0.72, 0.3), energy=150, size=0.4)
    k.light("POINT", tuple(imp + Vector((0, -4, 4))), color=(1.0, 0.7, 0.3), energy=60000, size=3.0)
    k.light("AREA", (-6, -8, 8), color=(0.7, 0.85, 0.88), energy=900, size=6, target=tuple(top + Vector((0, 0, 1))))
    k.camera(tuple(cam), (1.5, 30.0, -2.5), lens=24)
    k.post(mist=(45, 160, (0.62, 0.74, 0.72), 0.3), bloom=0.5, bloom_threshold=1.0, saturation=1.05, contrast=6, vignette=0.2)
