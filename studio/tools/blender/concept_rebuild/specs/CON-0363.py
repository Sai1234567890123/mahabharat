"""CON-0363 Mythological royal dice-hall drama (Shakuni, Gandhari & Krishna TV drama reference): ornate gold,
vermilion, and teal-blue royal court with crowned hero and courtier over a golden-lit ivory dice board, framed by
stark white vertical letterbox bars and a golden emblem below."""
import math

TITLE = "Royal dice-hall court: gold, vermilion & teal drapes in white vertical letterbox"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned royal hero in ornate gold and vermilion court regalia", src="description / palette", tags=["royal_hero"], min=0.05),
    dict(item="Counselor courtier silhouette beside the dice table", src="description", tags=["courtier"], min=0.025),
    dict(item="Ivory dice board bathed in radial golden aura", src="vfx / description", tags=["dice_aura"], min=0.015),
    dict(item="Ornate gold-and-vermilion royal court hall background", src="lighting / palette", tags=["court"], min=0.20),
    dict(item="Saturated teal/royal-blue and vermilion silk court drapes", src="palette / required_assets", tags=["drapes"], min=0.08),
    dict(item="Stark white vertical side letterbox bars and golden lower crest emblem", src="art style / palette", tags=["tv_frame"], min=0.14),
    dict(item="Eye-level portrait/two-shot court framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-6, pitch_max=6)),
    dict(item="Saturated royal court lighting with gold, vermilion red, teal-blue silk, and stark white borders", src="lighting", visual=True),
]
VISUAL = {7: "pass: high-key saturated court light with gold pillars, vermilion back wall, teal and royal-blue silk and stark white side bars; the golden crest emblem below is faint and the dice aura is two thin rings rather than a radiant glow"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    k.world_sky(zenith=(0.24, 0.14, 0.08), horizon=(0.45, 0.22, 0.10), ground=(0.14, 0.06, 0.04), strength=0.85)

    gold_wall = k.mat_noise("court_gold", (0.58, 0.40, 0.14), (0.82, 0.62, 0.22), scale=3.0, rough=0.45, bump=0.3)
    verm_mat = k.mat("court_verm", (0.68, 0.06, 0.05), rough=0.62)
    teal_silk = k.mat("court_teal", (0.04, 0.36, 0.48), rough=0.48)
    royal_blue = k.mat("court_blue", (0.06, 0.16, 0.48), rough=0.52)

    # Ornate gold & vermilion Sabha court
    court_parts = [
        k.plane("court_floor", 20.0, 20.0, (0.0, 2.5, 0.0), k.mat_noise("c_fl", (0.28, 0.12, 0.08), (0.48, 0.24, 0.14), scale=2.0, rough=0.35)),
        k.plane("court_back", 16.0, 8.0, (0.0, 6.2, 2.5), verm_mat, rot=(90, 0, 0)),
        k.pillar((-2.4, 4.8, 0.0), h=4.5, r=0.30, m=gold_wall, name="cp_l"),
        k.pillar((2.4, 4.8, 0.0), h=4.5, r=0.30, m=gold_wall, name="cp_r"),
        k.arch((-2.4, 4.8, 4.9), (2.4, 4.8, 4.9), 1.4, 0.42, gold_wall, name="c_arch", pointed=1.0),
    ]
    for o in court_parts:
        k.tag(o, "court")

    # Saturated teal & royal-blue silk court drapes
    for sx, m in ((-1, teal_silk), (1, royal_blue)):
        dr = A.drape(k, f"silk_drape{sx}", 1.8, 4.2, (sx * 1.9, 5.1, 0.2), -sx * 15, m, folds=6, depth=0.10)
        k.tag(dr, "drapes")

    # Crowned royal hero (Krishna/prince) + counselor courtier beside the dice table
    kr = k.hero("krishna", (-0.65, 2.2, 0.0), -18, "counsel", tag_name="royal_hero")
    A.slim(kr, 1)
    k.tag(k.cyl("hero_crown", 0.1, 0.2, (-0.65, 2.2, 1.8), gold_wall, seg=14, r2=0.03), "royal_hero")
    k.tag(A.drape(k, "verm_sash", 0.55, 0.9, (-0.65, 2.28, 0.45), -18, verm_mat, folds=4, depth=0.05), "royal_hero")

    courtier = k.kit("krk_kaurava_soldier", (0.85, 2.4, 0.0), 22, scale=0.98, m=k.mat("shakuni_robe", (0.24, 0.05, 0.06), 0.65))
    k.tag(courtier, "courtier")

    # Ivory dice board bathed in golden radial aura
    ivory = k.mat("ivory_dice", (0.94, 0.90, 0.80), rough=0.35)
    ped = k.box("dice_table", (0.9, 0.7, 0.72), (0.12, 1.65, 0.36), gold_wall)
    d1 = k.box("die1", (0.09, 0.20, 0.09), (0.04, 1.62, 0.78), ivory, rot=(0, 0, 22))
    d2 = k.box("die2", (0.09, 0.20, 0.09), (0.20, 1.68, 0.78), ivory, rot=(0, 0, -18))
    # thin emissive rings (a face-on k.halo renders as a solid disc that hides the hero)
    ring_m = k.emission("dice_ring_m", (1.0, 0.78, 0.24), 2.5)
    rings = [k.torus(f"dice_ring{i}", r, 0.012, (0.12, 1.75, 1.0), ring_m, rot=(90, 0, 0)) for i, r in enumerate((0.32, 0.46))]
    glow = k.light("POINT", (0.12, 1.55, 1.05), (1.0, 0.75, 0.3), 60, 0.1)
    glow.visible_camera = False
    for o in (ped, d1, d2, *rings):
        k.tag(o, "dice_aura")

    k.light("AREA", (0.0, -1.8, 3.2), (1.0, 0.92, 0.78), 700, 4.0, target=(0.0, 2.2, 1.3))
    k.light("AREA", (2.5, 1.5, 2.5), (1.0, 0.68, 0.28), 350, 2.5, target=(-0.6, 2.2, 1.4))

    cam = (0.0, -4.2, 1.55)
    k.camera(cam, (0.0, 2.5, 1.35), lens=50)

    # Stark white vertical side letterbox bars + golden trophy/crest emblem at bottom center
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 50.0
    hh = hw * 9.0 / 16.0
    white_bar = k.emission("tv_white", (0.95, 0.95, 0.95), 2.5)
    gold_emb = k.emission("tv_gold_emb", (0.95, 0.72, 0.16), 2.0)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    tv_objs = [
        card("lb_left", hw * 0.22, 2.0 * hh, -hw * 0.89, 0, white_bar),
        card("lb_right", hw * 0.22, 2.0 * hh, hw * 0.89, 0, white_bar),
        card("crest_bar", hw * 0.28, hh * 0.09, 0, -hh * 0.86, gold_emb),
    ]
    for o in tv_objs:
        k.tag(o, "tv_frame")

    k.post(bloom=0.45, contrast=8, saturation=1.18, vignette=0.18)
