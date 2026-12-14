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
    5: 'partial: cool slate-green haze fills a symmetrical verdigris-bronze pillared nave and a hard spot pool falls between the pair, catching the bronze bevels; the haze is even, so no distinct diagonal god-ray shafts read, and the back wall is a plain grey-green haze field',
    6: 'pass: both rulers read as oxidized bronze with verdigris in the crevices: the king reaching toward the kneeling, veiled queen in anjali on a damp stone dais, hammered-bronze pillars with antique-gold glints; the queen is a primitive figure (no female rig) and the king is the Karna rig re-skinned in bronze, so faces read as statues',
}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent3
    import _agent5 as a5
    a5.register_poses(k)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.15, 0.14), horizon=(0.26, 0.32, 0.3), ground=(0.05, 0.06, 0.06), strength=0.6)

    # weathered limestone and tarnished verdigris-bronze sanctuary, damp reflective tiles, symmetrical nave
    lime = k.mat_noise("weathered_lime", (0.36, 0.37, 0.34), (0.56, 0.56, 0.5), scale=2.0, rough=0.85, bump=0.5)
    verdigris = a5.aged_bronze_mat("verdigris_pillars", verd_amount=0.7)
    damp_tile = k.mat_noise("damp_tiles", (0.1, 0.12, 0.11), (0.2, 0.22, 0.2), scale=3.0, rough=0.16, bump=0.15)
    hall = k.hall(length=32, width=12, h=8.5, spacing=5, m=verdigris, wall_m=lime, arches=True, back_wall=True, roof=True, name="sanctuary")
    for o in hall:
        k.tag(o, "sanctuary")
    k.tag(k.plane("sanctuary_floor", 36, 48, (0, 12, -0.01), damp_tile), "sanctuary")
    k.tag(k.box("dais", (5.0, 3.6, 0.18), (0.0, 3.2, 0.09), k.mat_noise("dais_stone", (0.12, 0.13, 0.12), (0.22, 0.23, 0.21), scale=3.0, rough=0.3, bump=0.2)), "sanctuary")

    # the duet on the dais: oxidized-bronze king reaching toward the kneeling, veiled queen (primitive figure, no female rig)
    bronze = a5.aged_bronze_mat("king_bronze", verd_amount=0.45)
    king = k.hero("karna", (-0.85, 3.1, 0.18), face=68, pose_name="embrace", tag_name="king", silhouette=bronze)
    king.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    saree = a5.aged_bronze_mat("queen_verdigris", bronze=(0.25, 0.16, 0.08), verd=(0.12, 0.42, 0.33), verd_amount=0.8)
    gold = k.mat("antique_gold", (0.62, 0.46, 0.18), rough=0.35, metal=0.9)
    q, _ = a1.woman(k, (0.75, 3.0, 0.18), face=-62, h=1.7, pose="kneel", saree=saree, border=gold,
                    skin=k.mat("patina_skin", (0.16, 0.17, 0.13), rough=0.5), name="queen", veil=True)
    k.tag(q, "queen")

    # cool slate-green daylight shafts through real haze, a few dust motes
    vol = k.volume_box((10.0, 7.0, 7.5), (0.0, 4.2, 3.75), density=0.04, color=(0.75, 0.9, 0.85), anisotropy=0.55, name="haze")
    k.tag(vol, "shafts")
    k.tag(k.motes((0.0, 3.2, 2.0), (3.0, 2.5, 1.6), n=60, r=(0.004, 0.008), color=(0.7, 0.9, 0.8), strength=1.5, seed=4), "shafts")
    s1 = k.light("SPOT", (-5.0, 1.2, 7.6), color=(0.55, 0.9, 0.75), energy=24000, size=0.2, target=(0.4, 5.6, 0.0), spot=11)
    s2 = k.light("SPOT", (5.0, 7.5, 7.6), color=(0.5, 0.82, 0.72), energy=3000, size=0.3, target=(-0.6, 2.8, 0.0), spot=14)
    for L in (s1, s2):
        L.data.spot_blend = 0.15
        L.visible_camera = False
    for sx in (-1, 1):                 # wash the limestone nave walls and pillars so the hall reads through the haze
        k.light("AREA", (sx * 3.0, 4.0, 7.0), color=(0.7, 0.85, 0.8), energy=550, size=4.0, target=(sx * 5.5, 12.0, 3.0)).visible_camera = False
    k.light("AREA", (0.0, 8.0, 6.5), color=(0.65, 0.82, 0.76), energy=700, size=5.0, target=(0.0, 30.0, 3.0)).visible_camera = False
    k.light("AREA", (1.5, -2.5, 2.6), color=(0.85, 0.78, 0.62), energy=180, size=3.0, target=(0.0, 3.0, 1.0)).visible_camera = False

    k.camera((0.0, -1.6, 1.45), (0.0, 3.0, 1.25), lens=32)
    k.post(mist=(10, 40, (0.2, 0.28, 0.26), 0.3), bloom=0.3, contrast=10, vignette=0.3)
