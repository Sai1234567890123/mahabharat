"""REF-0297 rebuilt as the playbook's 'Silhouette' plate for our series: the five Pandavas at their exile campfire
(9:16, concept-art matte painting with a composition overlay). A ground-level shot: five black silhouettes stand on a
dark ridge against an ember-gold sunset that cools to crimson and violet overhead; Bhima's gada and Arjuna's bow make
the shapes readable; a small fire on the left third throws sparks. Thin gold rule-of-thirds guide lines float over the
frame like the reel's wireframe guides. Arjuna is the one rig; the other four are bakes of his posed rig (one-rig
rule), scaled and propped to tell them apart."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Silhouette plate: the Pandavas at the exile fire"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Five Pandava silhouettes standing in a row", src="mahabharata_application / start_beats", tags=["pandavas"], min=0.04),
    dict(item="Campfire on the left third with sparks", src="mahabharata_application / lighting", tags=["fire"], min=0.003),
    dict(item="Dark ridge ground under the figures", src="start_beats", tags=["ridge"], min=0.1, where="bottom"),
    dict(item="Gold rule-of-thirds geometric guide lines over the frame", src="vfx_elements / start_beats", tags=["guides"],
         min=0.002),
    dict(item="Ground-level silhouette angle", src="camera_angle", cam=dict(z_max=1.0, lens_max=50, pitch_min=0)),
    dict(item="Golden sunset backlight turning the figures to pure silhouette", src="lighting", visual=True),
    dict(item="Ember-gold sky, crimson and coral bands, pitch-black figures, matte-painting finish", src="palette / art_style",
         visual=True),
]
VISUAL = {
    5: "pass: low sun glow behind the right of the group backlights all five into pure black silhouettes; the fire adds a "
       "warm accent on the left third",
    6: "partial: ember-gold horizon, crimson far hills, violet zenith and pitch-black figures with soft kuwahara; the black "
       "ridge fills the lower 40 % (heavy), Arjuna's bow is lost against his body and there are no coral silk accents",
}


def _gz(x, y):
    """ridge height (matches the terrain hill below)"""
    return -1.0 + 1.6 * math.exp(-(x * x + y * y) / 49.0)


def build(k):
    import random
    from mathutils import Vector
    import _agent5 as a5
    rnd = random.Random(297)
    k.render_setup(samples=16, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.04, 0.12), horizon=(1.0, 0.55, 0.18), ground=(0.02, 0.01, 0.01), strength=1.3,
                sun_dir=(0.15, 1, 0.04), sun_color=(1.0, 0.7, 0.3), sun_glow=4.0, glow_size=0.014)
    cam = (0.5, -11.0, -0.3)
    black = k.emission("silhouette_black", (0.006, 0.004, 0.004), 1.0)

    # ridge: a low dark hump the figures stand on
    k.tag(a5.terrain(k, "ridge", (80, 60), (0, 0, -1.0), k.mat("ridge_m", (0.01, 0.008, 0.008), 1.0, spec=0.0), res=100,
                     hills=((0, 0, 1.6, 7),), noise=0.08, noise_scale=0.4, seed=1), "ridge")
    k.mountains((0, 160), 500, 30, depth=10, m=k.emission("far_hills", (0.25, 0.08, 0.06), 1.0), seed=3, peaks=9)

    # Arjuna (rig) with bow, then four bakes of him
    h = k.hero("arjuna", (0.9, 0, _gz(0.9, 0)), face=0, pose_name="stand", tag_name="pandavas", silhouette=black)
    a5.no_hero_subsurf()
    meshes = a5.bake_hero(h)
    P = []
    for nm, x, sc, fc in (("yudhishthira", -0.3, 1.0, 10), ("bhima", -1.6, 1.13, -8), ("nakula", 2.1, 0.95, -12),
                          ("sahadeva", 3.0, 0.94, 5)):
        P.append(a5.place_baked(meshes, (x, 0, _gz(x, 0) - 0.03), face=fc, name=nm, scale=sc, m=black))
    for o in P:
        k.tag(o, "pandavas")
    # props: Arjuna's bow, Bhima's gada, Yudhishthira's spear
    k.tag(k.bow((1.3, -0.05, _gz(1.3, 0) + 0.15), h=1.7, m=black, name="bow"), "pandavas")
    k.tag(a5.gada(k, Vector((-2.05, -0.05, _gz(-2, 0) + 0.4)), Vector((-2.25, -0.05, _gz(-2, 0) + 1.8)), black, r=0.2, name="gada"), "pandavas")
    k.tag(a5.beam(k, "spear", Vector((-0.75, 0, _gz(-0.75, 0))), Vector((-0.8, 0, _gz(-0.75, 0) + 2.35)), 0.02, 0.012, black, seg=6), "pandavas")

    # campfire on the left third, slightly in front of the group
    fmats = (k.emission("fire_out", (1.0, 0.25, 0.05), 3.0), k.emission("fire_mid", (1.0, 0.55, 0.12), 3.5),
             k.emission("fire_core", (1.0, 0.9, 0.55), 4.0))
    k.tag(a5.fire(k, "fire", (-1.4, -1.9, _gz(-1.4, -1.9) - 0.05), 0.9, 0.7, fmats, seed=2, n=4), "fire")
    k.light("POINT", (-1.4, -2.2, _gz(-1.4, -1.9) + 0.5), color=(1.0, 0.5, 0.15), energy=80, size=0.3)
    k.motes((-1.4, -1.9, _gz(-1.4, -1.9) + 1.3), (0.6, 0.3, 1.2), n=60, r=(0.008, 0.018), color=(1.0, 0.6, 0.2), strength=4.0, seed=3, name="sparks")

    # thin gold thirds guides parented to the camera (wireframe-overlay beat)
    c = k.camera(cam, (0.6, 10, 2.6), lens=32)
    gm = k.emission("guide_gold", (1.0, 0.82, 0.45), 1.6)
    hw, hh, d, w = 0.316, 0.5625, 1.0, 0.0022
    G = []
    for i, x in enumerate((-hw / 3, hw / 3)):
        G.append(k.plane(f"guide_v{i}", w, 2 * hh, (x, 0, -d), gm))
    for i, y in enumerate((-hh / 3, hh / 3)):
        G.append(k.plane(f"guide_h{i}", 2 * hw, w, (0, y, -d), gm))
    for o in G:
        o.parent = c
        o.visible_shadow = False
        k.tag(o, "guides")

    k.post(bloom=0.4, kuwahara=4, vignette=0.35, contrast=10, saturation=1.15)
