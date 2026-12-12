"""REF-0289 as a Mahabharata frame (9:16): Vana Parva, Arjuna vs the Kirata (Shiva as the hunter) in a nocturnal
forest. Arjuna (rig, cyan-tinted) and the Kirata (a frozen copy of the posed rig, re-skinned black with a crimson
rim, so still one rig) clash mid-frame; a cyan and a crimson blade smear cross between them over grey blockout
trunks under a midnight-indigo canopy, a violet lightning fork overhead. Low angle, painterly neon."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna vs the Kirata: neon clash in the night forest"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-lit hero fighter (Arjuna)", src="start_beats / blender_tasks", tags=["arjuna"], min=0.03),
    dict(item="Crimson fighter opposing him (the Kirata)", src="start_beats / blender_tasks", tags=["kirata"], min=0.03),
    dict(item="Cyan vs crimson neon slash smears clashing", src="vfx_elements / end_beats", tags=["smears"], min=0.02),
    dict(item="Dark forest of grey blockout trees", src="start_beats / blender_tasks", tags=["forest"], min=0.15),
    dict(item="Forest lightning bolt", src="vfx_elements", tags=["lightning"], min=0.003),
    dict(item="Low-angle forest duel framing", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Midnight indigo ambient pierced by cyan, crimson and magenta emissive light", src="lighting / palette",
         visual=True),
    dict(item="Painterly finish with readable red-vs-blue silhouettes", src="art_style / blender_tasks", visual=True),
]
VISUAL = {
    6: "pass: midnight-indigo forest, cyan-lit Arjuna vs crimson-rimmed Kirata, cyan/red smears and a magenta glow behind; the lightning reads as thin white needles rather than a violet fork",
    7: "partial: red-vs-blue silhouettes read instantly at thumbnail; kuwahara softens edges but it is closer to stylised 3D than a Fortiche-style painted final, and the Kirata is a mirrored copy of Arjuna's pose",
}


def build(k):
    import _agent1 as A1
    import _agent4 as A4
    rnd = random.Random(289)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.015, 0.07), horizon=(0.1, 0.06, 0.22), ground=(0.01, 0.01, 0.03), strength=0.8)
    k.ground(size=200, c1=(0.03, 0.03, 0.06), c2=(0.07, 0.06, 0.12), scale=1.5)
    # grey blockout forest: trunks + simple canopy blobs, indigo-grey
    bark = k.mat("blockout_bark", (0.3, 0.3, 0.36), rough=0.9)
    leaf = k.mat("blockout_leaf", (0.07, 0.07, 0.14), rough=0.9)
    for i in range(34):
        x = rnd.uniform(-9, 9); y = rnd.uniform(2.5, 24)
        if abs(x) < 1.6 and y < 6:
            continue
        hgt = rnd.uniform(9, 16)
        k.tag(k.cyl(f"trunk{i}", rnd.uniform(0.2, 0.45), hgt, (x, y, 0), bark, seg=10), "forest")
        k.tag(k.sphere(f"canopy{i}", rnd.uniform(2.0, 3.5), (x, y, hgt), leaf, seg=10, scale=(1, 1, 0.7)), "forest")
    for i, x in enumerate((-2.6, 2.7)):
        k.tag(k.cyl(f"near_trunk{i}", 0.5, 16, (x, 1.2, 0), bark, seg=12), "forest")
    # Arjuna, sword drawn, facing screen right
    h = k.hero("arjuna", (-0.75, 0, 0), face=70, pose_name="sword_draw", tag_name="arjuna")
    A4.no_hero_subsurf()
    baked = A4.bake_hero(h)
    # Kirata: frozen copy of the pose, mirrored to face screen left, black with a crimson rim
    kir = A4.place_baked(baked, (0.8, 0.35, 0), face=-70, name="kirata", scale=1.04)
    rim = A1.rim_outline_mat("kirata_rim", core=(0.02, 0.0, 0.01), rim=(1.0, 0.05, 0.1), edge=(1.0, 0.5, 0.55),
                             strength=2.2)
    for o in kir.children:
        o.data.materials.clear(); o.data.materials.append(rim)
        k.tag(o, "kirata")
    A1.tint_hero(h, (0.1, 0.6, 1.0), fac=0.8)
    s, _, _ = A4.hold_sword(k, h, side="R", length=1.0, m=k.emission("blade_c", (0.5, 0.95, 1.0), 2.5))
    k.tag(s, "arjuna")
    # crossing neon smears: cyan from Arjuna, crimson from the Kirata
    k.tag(k.smear((-0.1, 0.1, 1.35), 1.1, 200, 360, width=0.22, color=(0.1, 0.9, 1.0), strength=1.6,
                  plane_rot=(90, 25, 0), name="smear_cyan"), "smears")
    k.tag(k.smear((0.2, 0.2, 1.25), 1.0, -20, 160, width=0.2, color=(1.0, 0.08, 0.2), strength=1.6,
                  plane_rot=(90, -30, 0), name="smear_red"), "smears")
    k.tag(k.motes((0, 0.2, 1.3), (0.5, 0.3, 0.5), n=40, r=(0.01, 0.03), color=(1.0, 0.9, 1.0), strength=3, seed=3,
                  name="clash_sparks"), "smears")
    # violet lightning fork through the canopy, magenta glow low behind
    lm = k.emission("bolt_m", (0.75, 0.6, 1.0), 2.8)
    k.tag(A1.bolt(k, (-3, 16, 15), (1.5, 9, 3.5), lm, width=0.18, jag=0.6, seed=4), "lightning")
    k.tag(k.sphere("magenta_glow", 3.0, (0.5, 18, 1.0), k.glow_falloff("mag_m", (0.9, 0.1, 0.8), 0.9, 3.0), seg=16),
          "glow")
    # coloured key lights: cyan on Arjuna, crimson on the Kirata, faint indigo fill
    k.light("POINT", (-1.6, -1.0, 1.8), color=(0.1, 0.75, 1.0), energy=700, size=0.3)
    k.light("POINT", (2.0, -0.8, 2.0), color=(1.0, 0.1, 0.2), energy=200, size=0.3)
    k.light("POINT", (0, 0.1, 1.3), color=(1.0, 0.8, 1.0), energy=40, size=0.2)
    k.light("AREA", (0, 8, 6), color=(0.3, 0.25, 0.8), energy=1200, size=10, target=(0, 0, 1))
    k.camera((0.1, -3.4, 0.45), (0, 2, 1.85), lens=26)
    k.post(mist=(8, 30, (0.12, 0.08, 0.25), 0.4), bloom=0.4, kuwahara=5, contrast=10, saturation=1.25, vignette=0.35)
