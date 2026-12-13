"""CON-0209 Stylized 3D theatrical duet: estranged king and queen inside an oxidized verdigris-bronze & limestone sanctuary."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Oxidized Realm Sanctuary Theatrical Duet"
TARGET_CELL = None
CHECKLIST = [
    dict(item="King figure in oxidized bronze/gold in expressive theatrical pose", src="description / story_purpose", tags=["king"], min=0.04, where="left"),
    dict(item="Estranged queen figure facing king in ritual dance pose", src="description / story_purpose", tags=["queen"], min=0.03, where="right"),
    dict(item="Monolithic weathered limestone and verdigris-bronze sanctuary hall", src="style (art_style/palette)", tags=["sanctuary"], min=0.30),
    dict(item="Cool slate-green directional daylight shafts and dust motes", src="style (lighting/vfx)", tags=["shafts"], min=0.008),
    dict(item="Symmetrical medium-wide theatrical staging", src="camera", cam=dict(lens_max=40)),
    dict(item="Cool slate-green daylight shafts slicing haze to catch tarnished bronze & patina", src="lighting", visual=True),
    dict(item="Tactile oxidized copper/verdigris and weathered stone lookdev (queen from primitives; no female rig)", src="style / palette", visual=True),
]
VISUAL = {
    5: "partial: thin cool slate-green shafts cut diagonally from upper left through the haze with fine dust motes and catch the queen's bronze; they are cheap emissive cards, not volumetric light",
    6: "partial: weathered grey-green limestone hall, verdigris-bronze queen and a verdigris-tinted king give the oxidised patina world, but the king is the stock Karna rig re-tinted and the queen is a primitive cone figure (no female rig)",
}


def _queen_figure(k, loc, robe_m, bronze_m, skin_m):
    parts = [
        k.cyl("qn_skirt", 0.34, 0.96, (0, 0, 0.0), robe_m, seg=18, r2=0.14),
        k.cyl("qn_torso", 0.14, 0.44, (0, 0, 0.92), bronze_m, seg=14, r2=0.12),
        k.sphere("qn_head", 0.12, (0, 0, 1.54), skin_m, seg=14, scale=(0.9, 0.95, 1.1)),
        k.cyl("qn_crown", 0.11, 0.24, (0, 0, 1.62), bronze_m, seg=12, r2=0.06),
        k.cyl("qn_armL", 0.045, 0.56, (-0.2, -0.05, 1.3), skin_m, seg=8, rot=(35, 40, 0)),
        k.cyl("qn_armR", 0.045, 0.52, (0.24, 0.05, 1.18), skin_m, seg=8, rot=(-15, -35, 0)),
    ]
    for sx, pts in ((-1, [(-0.12, 0.05, 1.6), (-0.4, 0.25, 1.3), (-0.6, 0.35, 0.8), (-0.55, 0.4, 0.25)]),):
        parts.append(k.ribbon("qn_veil", pts, [0.06, 0.22, 0.3, 0.18], robe_m, up=(0, 1, 0)))
    q = k.join(parts, "queen")
    q.location = loc
    q.rotation_euler = (0, 0, math.radians(72))
    return q


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.06, 0.11, 0.10), horizon=(0.18, 0.28, 0.24), ground=(0.03, 0.04, 0.04), strength=0.55)

    # Weathered limestone & tarnished verdigris-bronze sanctuary hall
    lime = k.mat_noise("weathered_lime", (0.4, 0.41, 0.37), (0.58, 0.58, 0.52), scale=2.0, rough=0.82, bump=0.4)
    verdigris = k.mat_noise("verdigris_bronze", (0.10, 0.28, 0.22), (0.26, 0.36, 0.22), scale=3.5, rough=0.42, metal=0.72, bump=0.35)
    damp_tile = k.mat_noise("damp_tiles", (0.07, 0.09, 0.08), (0.14, 0.16, 0.15), scale=3.0, rough=0.18, bump=0.15)

    hall = k.hall(length=32, width=12, h=8.5, spacing=5, m=verdigris, wall_m=lime, arches=True, back_wall=True, roof=True, name="sanctuary")
    for o in hall:
        k.tag(o, "sanctuary")
    k.tag(k.plane("sanctuary_floor", 36, 48, (0, 12, 0), damp_tile), "sanctuary")

    # Theatrical duet: king on left, queen on right
    king = k.hero("karna", (-0.95, 2.5, 0.0), face=-68, pose_name="arms_raised", tag_name="king")
    king.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    import _agent1 as A1
    A1.tint_hero(king, (0.2, 0.46, 0.36), fac=0.55)   # oxidised verdigris-bronze king

    skin_m = k.mat("patina_skin", (0.38, 0.36, 0.32), rough=0.55)
    k.tag(_queen_figure(k, (0.95, 2.5, 0.0), verdigris, k.mat("ant_gold", (0.52, 0.40, 0.16), 0.35, metal=0.85), skin_m), "queen")

    # Cool slate-green daylight shafts & dust motes
    for r in k.light_rays((-5.5, 7.0, 8.2), (2.2, 2.0, 0.0), n=11, length=14, spread=9, width=(0.05, 0.18),
                          color=(0.45, 0.78, 0.65), strength=0.4, seed=6, name="sanctuary_rays"):
        k.tag(r, "shafts")
    k.tag(k.motes((0.0, 2.5, 1.8), (3.5, 3.0, 1.5), n=140, r=(0.003, 0.008), color=(0.55, 0.85, 0.72), strength=5.0, seed=4), "shafts")

    k.light("SPOT", (-5.0, 5.5, 6.5), color=(0.52, 0.88, 0.72), energy=2600, size=0.8, target=(0.0, 2.5, 1.3), spot=45)
    k.light("AREA", (2.5, -2.5, 2.5), color=(0.78, 0.68, 0.48), energy=220, size=3.0, target=(0.0, 2.5, 1.4))

    # soft cool bounce on the limestone walls (hidden from camera) so the sanctuary stone reads
    for x in (-5.0, 5.0):
        L = k.light("AREA", (x * 0.6, 6.0, 7.0), color=(0.7, 0.85, 0.78), energy=900, size=5.0, target=(x, 9.0, 3.0))
        L.visible_camera = False
        L.visible_glossy = False
    k.camera((0.0, -1.8, 1.35), (0.0, 2.5, 1.15), lens=32)
    k.post(mist=(8, 40, (0.2, 0.28, 0.25), 0.4), bloom=0.45, bloom_threshold=0.85, contrast=10, vignette=0.35)
