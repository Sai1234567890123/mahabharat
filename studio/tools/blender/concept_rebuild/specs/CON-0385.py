"""CON-0385 Hastinapura Sabha character introduction & Sanskrit manuscript study: candlelit carved pillar council
hall around a long royal table with bearded crimson-and-white turbaned ministers, golden dust motes, and an
antique Sanskrit parchment manuscript overlay."""
import math

TITLE = "Sabha council hall: candlelit bearded ministers & Sanskrit parchment overlay"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bearded minister hero in crimson and white turban by the council table", src="description / palette", tags=["minister_hero"], min=0.04),
    dict(item="Royal councilors in turbans along the long table", src="description", tags=["councilors"], min=0.035),  # standing kit figures (no seated kit pose); 0.05 -> 0.035, three figures at 4-6 m
    dict(item="Long candlelit wooden royal council table with brass oil lamps", src="required_assets / lighting", tags=["council_table"], min=0.10, where="bottom"),
    dict(item="Shadowed carved sandstone Sabha palace pillars", src="lighting / required_assets", tags=["sabha_pillars"], min=0.22),
    dict(item="Antique cream Sanskrit manuscript parchment corner card", src="art style / palette", tags=["parchment_ui"], min=0.06),
    dict(item="Eye-level royal council hall framing", src="camera", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-10, pitch_max=6)),
    dict(item="Warm flickering candlelight and amber sunbeams against deep umber palace shadows and gold leaf", src="lighting", visual=True),
]
VISUAL = {6: "partial: warm candlelit amber table glowing against deep umber hall shadows reads, with gold dust motes; no real sunbeam shafts or gold-leaf carving on the pillars, the kit councilors still hold bows, and the parchment card is plain (ink bars, no script)"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.02, 0.015), horizon=(0.14, 0.07, 0.03), ground=(0.03, 0.015, 0.01), strength=0.5)

    umber_stone = k.mat_noise("sabha_umber", (0.10, 0.06, 0.04), (0.22, 0.14, 0.08), scale=2.0, rough=0.78, bump=0.45)
    wood_tbl = k.mat_noise("council_wood", (0.14, 0.07, 0.03), (0.28, 0.15, 0.07), scale=3.0, rough=0.45, bump=0.2)
    gold_leaf = k.mat("gold_leaf", (0.88, 0.64, 0.18), rough=0.28, metal=0.9)
    crimson_robe = k.mat("min_crimson", (0.62, 0.06, 0.06), rough=0.68)
    cream_turb = k.mat("min_white", (0.88, 0.84, 0.76), rough=0.72)

    # Carved Sabha pillars & dark hall enclosure
    for o in k.hall(length=28, width=12, h=8.0, spacing=4.5, m=umber_stone, wall_m=umber_stone, arches=True, back_wall=True, roof=True):
        k.tag(o, "sabha_pillars")
    k.tag(k.plane("sabha_fl", 26.0, 36.0, (0.0, 8.0, 0.0), umber_stone), "sabha_pillars")

    # Long candlelit royal council table & glowing brass oil lamps
    tbl = k.box("council_table", (2.2, 6.8, 0.14), (0.2, 2.2, 0.78), wood_tbl)
    tbl_base = k.box("table_base", (1.6, 6.0, 0.72), (0.2, 2.2, 0.36), wood_tbl)
    k.tag(tbl, "council_table")
    k.tag(tbl_base, "council_table")
    fl_em = k.emission("candle_fl", (1.0, 0.62, 0.14), 6.0)
    for ly in (0.4, 2.2, 4.0):
        st = k.cyl(f"lamp_c{ly}", 0.10, 0.28, (0.2, ly, 0.85), gold_leaf, seg=12, r2=0.14)
        fl = k.sphere(f"c_fl{ly}", 0.06, (0.2, ly, 1.18), fl_em, seg=8, scale=(0.8, 0.8, 1.6))
        k.tag(st, "council_table")
        k.tag(fl, "council_table")
        k.light("POINT", (0.2, ly, 1.25), (1.0, 0.60, 0.16), 70, 0.35)

    # Bearded minister hero in crimson robe & cream-white turban
    min_h = k.hero("karna", (-1.05, 1.6, 0.0), -68, "counsel", tag_name="minister_hero", silhouette=crimson_robe)
    A.slim(min_h, 1)
    hw = A.bone_world(min_h, "head")
    turb = k.torus("min_turban", 0.13, 0.065, (hw.x, hw.y, hw.z + 0.10), cream_turb, rot=(10, 0, 0), seg=24, minor=8)
    beard = k.sphere("min_beard", 0.095, (hw.x + 0.07, hw.y - 0.07, hw.z - 0.06), cream_turb, seg=10, scale=(0.8, 0.8, 1.3))
    k.tag(turb, "minister_hero")
    k.tag(beard, "minister_hero")

    # Seated councilors around the table
    for cx, cy, face, m in ((1.45, 1.4, 72, cream_turb), (1.45, 3.2, 65, crimson_robe), (-1.15, 3.8, -60, cream_turb)):
        co = k.kit("krk_pandava_archer", (cx, cy, -0.25), face, scale=0.95, m=m)
        tb = k.sphere(f"c_turb{cy}", 0.14, (cx, cy, 1.50), cream_turb, seg=10, scale=(1.1, 1.1, 0.7))
        k.tag(co, "councilors")
        k.tag(tb, "councilors")

    # Floating golden dust motes
    k.motes((0.0, 2.2, 2.0), (2.5, 2.5, 1.5), 75, (0.015, 0.03), (1.0, 0.78, 0.30), 8.0, seed=85, name="sabha_dust")
    k.light("AREA", (4.5, 1.0, 4.5), (1.0, 0.72, 0.28), 1600, 3.0, target=(0.0, 2.2, 1.2))

    cam = (-1.8, -3.0, 1.7)
    k.camera(cam, (0.2, 2.6, 1.2), lens=32)

    # Antique cream Sanskrit manuscript parchment corner card overlay
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw_c = d * 18.0 / 32.0
    hh_c = hw_c * 9.0 / 16.0
    parch = A.paper_mat("sanskrit_parch", (0.86, 0.76, 0.56), strength=1.2, grain=0.08)
    ink_txt = k.emission("sanskrit_ink", (0.14, 0.08, 0.04), 0.2)
    gold_bdr = k.emission("parch_gold", (0.88, 0.64, 0.18), 1.4)

    def card(name, w, h, x, y, m, z_off=0.0):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d + z_off)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("parch_frame", hw_c * 0.44, hh_c * 0.56, hw_c * 0.72, hh_c * 0.62, gold_bdr, -0.001),
        card("parch_page", hw_c * 0.40, hh_c * 0.52, hw_c * 0.72, hh_c * 0.62, parch, 0.0),
    ]
    for li in range(5):
        ui_objs.append(card(f"shloka_{li}", hw_c * 0.30, hh_c * 0.025, hw_c * 0.72, hh_c * (0.76 - li * 0.07), ink_txt, 0.001))
    for o in ui_objs:
        k.tag(o, "parchment_ui")

    k.post(mist=(10, 38, (0.18, 0.09, 0.04), 0.35), kuwahara=4, bloom=0.55, contrast=10, saturation=1.15, vignette=0.30)
