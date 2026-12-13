"""CON-0390 Krishna Raas-leela outdoor dance performance (mocap/pose reference): locked-off eye-level wide shot in
even overcast daylight showing two matching dancers in dark charcoal dotted attire on fresh green lawn backed by
deep olive trees and a crisp white Krishna sculpture."""
import math
import random

TITLE = "Raas-leela outdoor dance reference: matching duo before white Krishna sculpture"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two matching dancers in dark charcoal attire performing synchronized mudras", src="description / palette", tags=["dancers"], min=0.05),
    dict(item="Crisp white Krishna sculpture on pedestal in the background", src="description / palette", tags=["white_sculpture"], min=0.03),
    dict(item="Fresh green grass lawn stage floor", src="palette / description", tags=["green_lawn"], min=0.22, where="bottom"),
    dict(item="Deep olive-green tree-line enclosing the lawn", src="palette", tags=["tree_line"], min=0.20),
    dict(item="Locked-off eye-level wide full-body framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-5, pitch_max=6)),
    dict(item="Flat even overcast daylight with soft shadows across lawn and olive trees", src="lighting", visual=True),
]
VISUAL = {5: "partial: grey overcast sky and soft shadows read as flat daylight, but the canopy renders brighter green than deep olive"}


def _polka_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.72
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 24.0; vo.inputs["Randomness"].default_value = 0.15
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.22
    nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.04, 0.045, 0.05, 1)
    mx.inputs["B"].default_value = (0.82, 0.82, 0.84, 1)
    nt.links.new(lt.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.56, 0.62, 0.68), horizon=(0.76, 0.80, 0.82), ground=(0.14, 0.26, 0.10), strength=1.05)
    k.sun(azimuth=-35, elevation=58, color=(0.95, 0.98, 1.0), strength=2.4)

    # Fresh green grass lawn
    lawn_m = k.mat_noise("fresh_lawn", (0.10, 0.34, 0.08), (0.20, 0.50, 0.12), scale=1.5, rough=0.88, bump=0.35)
    lawn = k.plane("green_lawn", 90.0, 90.0, (0.0, 14.0, 0.0), lawn_m)
    gr = k.grass((0.0, 1.0), (9.0, 6.0), n=5000, h=(0.04, 0.09), m=lawn_m, seed=90, lean=0.15)
    k.tag(lawn, "green_lawn")
    k.tag(gr, "green_lawn")

    # Deep olive tree-line behind
    bark = k.mat_noise("ol_bark", (0.14, 0.11, 0.07), (0.24, 0.18, 0.11), scale=3.5, rough=0.9)
    olive_leaf = k.mat_noise("olive_tree", (0.08, 0.16, 0.05), (0.16, 0.28, 0.08), scale=2.2, rough=0.8)
    for tx, ty, sd in ((-7.5, 11.0, 1), (-2.8, 13.5, 2), (3.2, 13.0, 3), (7.8, 11.5, 4)):
        tr, lf = k.tree((tx, ty, 0.0), h=6.2, trunk_r=0.38, canopy_r=3.6, bark=bark, leaf=olive_leaf, seed=sd, roots=4, name=f"otree{sd}")
        k.tag(tr, "tree_line")
        k.tag(lf, "tree_line")

    # Crisp white Krishna sculpture on pedestal in background center
    white_sc = k.mat("white_krishna_sc", (0.86, 0.87, 0.88), rough=0.45)
    ped = k.box("sc_ped", (1.8, 1.8, 1.1), (0.0, 9.5, 0.55), white_sc)
    statue = k.guardian_statue((0.0, 9.5, 1.1), h=3.4, m=white_sc, face=0.0, weapon="none", name="white_sculpture")
    # statue sits ~8 m back; mins below are for a 16:9 full-body duo frame
    k.tag(ped, "white_sculpture")
    k.tag(statue, "white_sculpture")

    # Two matching dancers in dark charcoal polka-dot attire performing Raas-leela mudra & stance
    polka = _polka_mat("dance_polka")
    # one rig, baked and repeated so the duo truly matches (one-rig rule)
    import bpy, _agent2 as B
    d1 = k.hero("krishna", (-1.0, 0.0, 0.0), -12, "mudra", tag_name="dancers", silhouette=polka)
    A.slim(d1, 1)
    bpy.context.view_layer.update()
    meshes = B.bake_hero(d1)
    d2 = B.place_baked(meshes, (1.0, 0.0, 0.0), face=24, name="dancer2")
    for o in d2.children:
        k.tag(o, "dancers")

    k.light("AREA", (0.0, -4.0, 8.0), (0.96, 0.98, 1.0), 1400, 8.0, target=(0.0, 3.0, 1.2))
    k.camera((0.0, -5.6, 1.4), (0.0, 4.0, 1.5), lens=34)
    k.post(contrast=4, saturation=1.08, vignette=0.10)
