"""REF-0143 Chandamama-style court plate (reel rebuild, original Mahabharata scene): a vertical classical Indian
gouache/tempera illustration: Draupadi (primitive, no female rig) seated on a gold throne in a vermilion silk saree
with gold border, crown and ornaments, Arjuna (rig) standing beside her crowned and jewelled with his bow, under
red-gold palace columns and emerald drapes, a cobalt sky beyond the arches; straight-on flat framing inside an
ornate gold page border, painterly (kuwahara) jewel-tone chiaroscuro."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Court Plate: Draupadi and Arjuna in Gouache"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned, jewelled hero with classical anatomy (Arjuna)", src="mahabharata_application / blender_tasks", tags=["arjuna"], min=0.05),
    dict(item="Heroine in a draped vermilion saree with gold ornaments (Draupadi)", src="mahabharata_application / middle_beats", tags=["draupadi"], min=0.03),
    dict(item="Red-gold palace court columns, arches and emerald drapes", src="start_beats / palette", tags=["palace"], min=0.15),
    dict(item="Ornamental crown / jewelry silhouettes", src="blender_tasks", tags=["jewelry"], min=0.003),
    dict(item="Straight-on flat illustration framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6, lens_min=40)),
    dict(item="Vermilion, antique gold, emerald, ochre skin and cobalt sky palette", src="palette", visual=True),
    dict(item="Gouache / tempera painterly storybook look with warm chiaroscuro", src="art_style / lighting", visual=True),
]
VISUAL = {5: "pass: cobalt sky through gold arches, vermilion columns and saree, antique gold throne/border, ochre skin; emerald only in the drape tops and Arjuna's sash", 6: "partial: kuwahara gives a flat gouache plate look inside a gold page border with warm key light, but Draupadi is a simple primitive (no female rig), the throne is a plain block and the gold bow is cut at the right edge"}
CAM = (0.0, -6.0, 1.4)


def build(k):
    import bpy
    import _agent1, _agent3 as A3, _agent4 as A4
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.08, 0.45), horizon=(0.1, 0.25, 0.7), ground=(0.05, 0.04, 0.03), strength=1.2)
    k.sun(azimuth=-35, elevation=40, color=(1.0, 0.85, 0.6), strength=3.0)
    verm = k.mat_noise("court_red", (0.6, 0.05, 0.02), (0.78, 0.12, 0.04), scale=3, rough=0.7, bump=0.2)
    gold = k.mat("antique_gold", (0.9, 0.6, 0.18), 0.35, metal=1.0)
    emer = k.mat_noise("emerald_silk", (0.02, 0.28, 0.12), (0.05, 0.42, 0.2), scale=6, rough=0.5, bump=0.1)
    floor = k.mat_noise("court_floor", (0.5, 0.32, 0.12), (0.66, 0.45, 0.2), scale=1.5, rough=0.6, bump=0.1)
    k.tag(k.box("floor", (12, 16, 0.2), (0, -1, -0.1), floor), "palace")
    # back wall with three arches open to the cobalt sky
    for x in (-3.6, 3.6):
        k.tag(k.box(f"wall{x}", (2.4, 0.5, 7.5), (x, 3.5, 3.75), verm), "palace")
    k.tag(k.box("lintel", (12, 0.5, 2.0), (0, 3.5, 6.5), verm), "palace")
    for i, x in enumerate((-1.6, 1.6)):
        k.tag(k.box(f"mid{i}", (0.5, 0.5, 5.5), (x * 0.5, 3.5, 2.75), verm), "palace")
    for i, (a, b) in enumerate([(-2.4, -0.8), (-0.8, 0.8), (0.8, 2.4)]):
        k.tag(k.arch((a, 3.25, 4.3), (b, 3.25, 4.3), 0.8, 0.2, m=gold, name=f"arch{i}"), "palace")
    # gold-banded columns in front
    for x in (-2.6, 2.6):
        k.tag(k.pillar((x, 1.2, 0), h=6.2, r=0.28, m=verm, bands=6, name=f"col{x}"), "palace")
        k.tag(k.cyl(f"capital{x}", 0.42, 0.35, (x, 1.2, 5.9), gold, seg=16, r2=0.3), "palace")
    # emerald drapes swagged between the columns
    k.tag(A4.drape(k, -2.6, 2.6, 5.3, 1.0, 1.0, emer, folds=11, depth=0.15, name="drape", sag=0.6), "palace")
    for sx in (-1, 1):
        k.tag(A4.drape(k, sx * 3.4 - 0.5, sx * 3.4 + 0.5, 6.2, 5.0, 1.0, emer, folds=5, depth=0.1, name=f"curtain{sx}"), "palace")
    # throne
    k.tag(k.box("throne_seat", (1.3, 0.9, 0.55), (-0.7, -0.4, 0.27), gold), "palace")
    k.tag(k.box("throne_back", (1.3, 0.2, 1.7), (-0.7, 0.05, 1.1), gold), "palace")
    k.tag(A3.sigil(k, (-0.7, 0.0, 2.2), 0.55, gold, face_to=CAM, spokes=12, name="throne_halo"), "palace")
    # Draupadi seated: vermilion saree, gold border
    saree = k.mat("dr_saree", (0.75, 0.04, 0.03), 0.55)
    border = k.mat("dr_border", (1.0, 0.7, 0.2), 0.3, metal=0.9)
    skin = k.mat("dr_skin", (0.62, 0.36, 0.18), 0.5)
    dr, hands = _agent1.woman(k, (-0.7, -0.45, 0.55), face=0, h=1.75, pose="seat", saree=saree, border=border, skin=skin,
                              veil=False)
    k.tag(dr, "draupadi")
    hz = 0.55 + (0.22 + 0.55 + 0.17) * 1.75 / 1.6
    k.tag(k.cyl("dr_crown", 0.09, 0.2, (-0.7, -0.46, hz + 0.08), border, seg=12, r2=0.04), "jewelry")
    k.tag(k.torus("dr_necklace", 0.12, 0.018, (-0.7, -0.52, hz - 0.3), border, rot=(70, 0, 0), seg=32, minor=6), "jewelry")
    # Arjuna standing at her side with bow
    h = k.hero("arjuna", (0.75, -0.8, 0), face=-12, pose_name="stand", scale=1.0, tag_name="arjuna")
    A3.no_hero_subsurf()
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    k.tag(k.cyl("ar_crown", 0.11, 0.26, (head.x, head.y, head.z + 0.12), gold, seg=12, r2=0.05), "jewelry")
    k.tag(k.torus("ar_necklace", 0.15, 0.02, (head.x, head.y - 0.06, head.z - 0.32), gold, rot=(70, 0, 0), seg=32, minor=6), "jewelry")
    k.tag(k.bow((head.x + 0.5, head.y - 0.1, 0.95), h=1.75, m=k.mat("bow_wood", (0.35, 0.18, 0.06), 0.5), name="gandiva"), "arjuna")
    # ornate gold page border (flat plate look)
    bm = k.emission("page_border", (0.85, 0.6, 0.2), 1.2)
    d = 3.0
    import mathutils
    for (w, hh, x, z) in ((1.4, 0.06, 0, 1.4 + 1.16), (1.4, 0.06, 0, 1.4 - 1.16), (0.05, 2.4, -0.645, 1.4), (0.05, 2.4, 0.645, 1.4)):
        k.tag(k.plane(f"border{x}{z}", w, hh, (x, CAM[1] + d, z), bm, rot=(90, 0, 0)), "border")
    k.light("AREA", (-3, -4, 4), color=(1.0, 0.8, 0.55), energy=500, size=3, target=(0, -0.6, 1.2))
    k.light("POINT", (2, 0, 1.2), color=(0.5, 0.2, 0.1), energy=60, size=1)
    k.camera(CAM, (0, 1.6, 1.4), lens=45)
    k.post(kuwahara=6, saturation=1.35, contrast=14, vignette=0.25, bloom=0.3)
