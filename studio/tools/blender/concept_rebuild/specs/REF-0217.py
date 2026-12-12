"""REF-0217 Varunastra against the earth colossus: low heroic 9:16 angle from behind Arjuna on the sand. On the warm
left a colossal weathered sandstone guardian (Bhaumastra's earth colossus, primitives) rises half-buried from desert
ruins and drives a giant fist; on the cool right Arjuna's Varunastra opens a massive whirlpool portal over an abyssal
navy sea, helical water ribbons spiralling out of it. Fist and water collide high in the frame in a white-gold
whiteout flare; a golden mandala shield of light hangs in front of the small hero. Split warm-sun / cool-storm light."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Varunastra Meets the Earth Colossus"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal weathered sandstone guardian with a giant fist", src="start_beats / end_beats / blender_tasks",
         tags=["colossus"], min=0.11),
    dict(item="Massive water whirlpool portal with helical water ribbons", src="vfx_elements / end_beats", tags=["vortex"],
         min=0.08),
    dict(item="Small hero for scale on the sand", src="blender_tasks / mahabharata_application", tags=["arjuna"], min=0.02),
    dict(item="Golden circular rune / mandala shield", src="vfx_elements / end_beats", tags=["mandala"], min=0.006),
    dict(item="Whiteout clash flare where fist meets water", src="vfx_elements / middle_beats", tags=["flare"], min=0.01),
    dict(item="Desert sand and ruins against an abyssal sea", src="atmosphere / art_style", tags=["sand", "sea"], min=0.04),
    dict(item="Low heroic angle under the colossal hand", src="camera_angle", cam=dict(pitch_min=8)),
    dict(item="Split warm gold desert sun on the left vs cool cyan storm light on the right; ochre/gold/navy/cyan palette",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: warm sunlit sandstone colossus and ruins on the left against a cyan whirlpool, navy storm sky and abyssal sea on the right, gold mandala and white-gold flare between; the sand washes out pale cream instead of ochre and the colossus is smooth primitives rather than finely weathered",
}
# colossus min 0.11: the clash flare and mandala sit in front of its fist and arm by design
# colossus = displaced primitive masses (no colossus asset); no whale beat in this frame


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(217)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.14, 0.2), horizon=(0.7, 0.55, 0.38), ground=(0.2, 0.15, 0.1), strength=0.8)
    cam = Vector((0.6, -9.6, 1.1))
    # sand (left) and sea (right)
    sand = k.mat_noise("sand", (0.3, 0.17, 0.06), (0.48, 0.3, 0.12), scale=0.6, rough=0.95, bump=0.4)
    sd = k.plane("sand", 200, 300, (-98.3, 100, 0.0), sand)
    dunes = [A4.rock_mass(k, f"dune{i}", (x, y, -3), (sx, sx * 0.6, 4.5), sand, disp=0.4, size=6, seed=i)
             for i, (x, y, sx) in enumerate(((-7, 8, 7), (-22, 40, 16), (-4, -1, 3.5)))]
    sea = k.mat("sea", (0.01, 0.06, 0.1), 0.15)
    se = k.plane("sea", 200, 300, (101.6, 100, -0.4), sea)
    shore = k.plane("shore_foam", 1.5, 300, (1.7, 100, -0.35), k.emission("foam", (0.7, 0.9, 0.95), 1.2))
    k.tag([sd] + dunes, "sand")
    k.tag([se, shore], "sea")
    # desert ruins: broken sandstone pillars and blocks on the left
    ruin = k.mat_noise("ruin", (0.5, 0.33, 0.16), (0.7, 0.5, 0.28), scale=1.2, rough=0.9, bump=0.5)
    R = []
    for i, (x, y, hh) in enumerate(((-4.5, 2, 4), (-6, 8, 6.5), (-3.5, 14, 3), (-9, 18, 8), (-2.2, -3, 2.2))):
        R.append(k.cyl(f"ruin_col{i}", 0.6, hh, (x, y, 0), ruin, seg=12))
        R.append(k.box(f"ruin_cap{i}", (1.6, 1.6, 0.5), (x + 0.2, y, hh + 0.2), ruin, rot=(0, rnd.uniform(-8, 8), 10)))
    for i in range(10):
        s = rnd.uniform(0.5, 1.4)
        R.append(k.box(f"ruin_blk{i}", (s * 1.5, s, s * 0.8), (rnd.uniform(-9, -1), rnd.uniform(-6, 16), s * 0.3), ruin,
                       rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 90))))
    k.tag(R, "sand")
    # colossus: half-buried weathered sandstone torso, crowned head, arm and fist reaching to the clash
    stone = k.mat_noise("colossus", (0.45, 0.3, 0.13), (0.78, 0.58, 0.3), scale=0.5, rough=0.85, bump=0.7)
    G = Vector((-10.0, 21.0, 0.0))
    P = [A4.rock_mass(k, "col_torso", tuple(G + Vector((0, 0, 4))), (12.5, 8.0, 14.5), stone, disp=0.9, size=2.5, seed=1),
         A4.rock_mass(k, "col_head", tuple(G + Vector((1.5, -1.0, 18.5))), (4.2, 4.0, 5.0), stone, disp=0.5, size=1.5, seed=2),
         k.cyl("col_crown", 3.4, 5.0, tuple(G + Vector((1.5, -1.0, 22.0))), stone, seg=12, r2=1.0),
         A4.rock_mass(k, "col_shoulder", tuple(G + Vector((6.5, -1.5, 13.0))), (3.8, 3.6, 3.6), stone, disp=0.3, size=1.5,
                      seed=3)]
    sh = G + Vector((7.0, -2.0, 12.5))
    el = Vector((-3.5, 15.5, 8.5))
    fist = Vector((1.0, 15.0, 13.0))
    P.append(A4.tube(k, [sh, el], 2.4, 2.0, stone, name="col_uarm", seg=16))
    P.append(A4.tube(k, [el, fist], 2.0, 1.8, stone, name="col_farm", seg=16))
    P.append(A4.rock_mass(k, "col_fist", tuple(fist), (2.8, 2.6, 2.6), stone, disp=0.25, size=1.0, seed=4))
    eye = k.emission("col_eye", (1.0, 0.75, 0.3), 6.0)
    for s in (-1, 1):
        P.append(k.sphere(f"col_eye{s}", 0.45, tuple(G + Vector((1.5 + s * 1.5, -5.0, 19.2))), eye, seg=10, scale=(1.2, 0.5, 0.6)))
    k.tag(P, "colossus")
    # Varunastra whirlpool portal on the right + helical water ribbons toward the clash
    PC = Vector((9.0, 22.0, 12.0))
    water = k.mat("water", (0.05, 0.45, 0.6), 0.1, emit=(0.1, 0.6, 0.8), emit_strength=0.8)
    deep = k.mat("deep", (0.01, 0.05, 0.1), 0.1, emit=(0.02, 0.12, 0.2), emit_strength=0.5)
    face = (cam - PC).normalized()
    V = []
    for j in range(7):
        pts, ws = [], []
        for i in range(40):
            t = i / 39
            a = j * 2 * math.pi / 7 + t * 4.5
            r = 1.0 + 7.5 * t
            pts.append((math.cos(a) * r, -t * 2.5, math.sin(a) * r))
            ws.append(0.4 + 1.6 * t)
        rb = k.ribbon(f"vortex{j}", pts, ws, water if j % 2 else deep, up=(0, 1, 0))
        V.append(rb)
    vtx = k.join(V, "vortex")
    vtx.location = PC
    vtx.rotation_euler = face.to_track_quat("-Y", "Z").to_euler()
    rim = k.torus("portal_rim", 8.5, 0.5, (0, 0, 0), k.emission("rim", (0.3, 0.9, 1.0), 3.0), rot=(90, 0, 0), seg=96, minor=8)
    rim.location = PC
    rim.rotation_euler = vtx.rotation_euler
    core = k.sphere("portal_core", 1.6, tuple(PC), k.emission("pcore", (0.5, 0.95, 1.0), 4.0), seg=16)
    H = []
    for j in range(3):
        pts = []
        for i in range(30):
            t = i / 29
            base = PC.lerp(fist + Vector((2.0, 0, 0)), t)
            a = j * 2.1 + t * 9
            pts.append(base + Vector((0, math.cos(a) * 1.4 * (1 - 0.5 * t), math.sin(a) * 1.4 * (1 - 0.5 * t))))
        H.append(A3.streak(k, f"helix{j}", pts, [0.5 - 0.3 * i / 29 for i in range(30)], water, tuple(cam)))
    k.tag([vtx, rim, core] + H, "vortex")
    # whiteout clash flare
    fc = fist + Vector((2.2, -0.5, 0.3))
    k.tag([k.sphere("flare_core", 1.8, tuple(fc), k.emission("flare", (1.0, 0.95, 0.85), 8.0), seg=16),
           A3.starburst(k, tuple(fc + Vector((0, -1.5, 0))), 20, r=(3, 8), w=0.6, m=k.emission("fspike", (1.0, 0.9, 0.65), 5.0),
                        cam=tuple(cam), seed=2)], "flare")
    k.tag(k.sphere("flare_glow", 4.5, tuple(fc), k.glow_falloff("fglow", (1.0, 0.85, 0.55), 1.5, 1.8), seg=20), "flare_glow")
    # Arjuna small on the sand, arms raised, golden mandala shield in front of him
    hp = Vector((-0.2, -5.0, 0.0))
    h = k.hero("arjuna", tuple(hp), face=180, pose_name="arms_raised", tag_name="arjuna")
    A3.no_hero_subsurf()
    gold = k.emission("mandala", (1.0, 0.78, 0.3), 3.0)
    k.tag(A3.sigil(k, tuple(hp + Vector((0, 2.5, 2.6))), 1.1, gold, face_to=tuple(cam), spokes=12, poly=8), "mandala")
    # storm clouds over the sea (right), dust over the desert (left)
    k.tag(A2.solid_clouds((22, 50, 26), (14, 6, 5), n=12, r=(5, 9), c1=(0.03, 0.08, 0.14), c2=(0.08, 0.16, 0.24), seed=3,
                          name="storm", emit=0.6), "clouds")
    k.tag(A2.solid_clouds((-26, 60, 22), (12, 6, 4), n=8, r=(4, 8), c1=(0.6, 0.4, 0.2), c2=(0.85, 0.65, 0.4), seed=4,
                          name="dust", emit=0.4), "clouds")
    # light: warm sun from the left, cool cyan from the portal, flare
    k.sun(azimuth=262, elevation=22, color=(1.0, 0.7, 0.38), strength=2.2)
    k.light("POINT", tuple(PC + Vector((0, -5, 0))), color=(0.2, 0.85, 1.0), energy=35000, size=3.0)
    k.light("POINT", tuple(fc + Vector((0, -3, 0))), color=(1.0, 0.9, 0.7), energy=12000, size=2.0)
    k.light("POINT", (6, -8, 4), color=(0.3, 0.8, 1.0), energy=3000, size=2.0)
    k.camera(tuple(cam), (0.8, 20.0, 11.5), lens=20)
    k.post(bloom=0.6, bloom_threshold=1.0, saturation=1.1, contrast=8, vignette=0.25)
