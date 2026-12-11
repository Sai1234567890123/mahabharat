"""CON-0253 Stri Parva war-memorial gallery: a life-size patinated bronze warrior statue (Arjuna, braced) on a dark
plinth, cool top-rim spot on the bronze, behind him backlit vermilion-terracotta battle murals with parchment-white
warrior silhouettes and crimson script panels, smoky slate-teal gallery haze. Medium-wide, slightly low."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Stri Parva Memorial Gallery: Bronze Warrior before the Battle Murals"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Life-size patinated bronze warrior statue (medium-wide gallery framing)", src="description", tags=["statue"], min=0.05),
    dict(item="Statue plinth / gallery floor", src="description / style", tags=["plinth"], min=0.02),
    dict(item="Backlit glowing battle murals behind the statue", src="description / lighting", tags=["murals"], min=0.15),
    dict(item="Parchment-white battle silhouettes on the murals", src="palette", tags=["mural_figures"], min=0.02),
    dict(item="Illuminated crimson calligraphy / script panels", src="camera_plan / story_purpose", tags=["script"], min=0.01),
    dict(item="Low-angle heroic tilt on the statue", src="style camera_angle", cam=dict(z_max=1.6, pitch_min=2)),
    dict(item="Cool top-rim spot on aged bronze vs glowing vermilion-terracotta wall wash in smoky slate-teal haze", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: glowing terracotta wall wash with parchment-white archer/horsemen silhouettes and crimson script panels behind a spot-lit bronze warrior on a dark plinth; wash reads salmon-pink rather than deep vermilion, bronze reads more gold than olive patina, cool top rim and smoky haze are faint"}


def build(k):
    rnd = random.Random(253)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.01, 0.015, 0.02), horizon=(0.02, 0.03, 0.035), strength=0.5)
    floor = k.mat("gallery_floor", (0.02, 0.022, 0.025), rough=0.35, spec=0.6)
    k.plane("floor", 60, 40, (0, 2, 0), floor)
    # plinth
    pl_m = k.mat_noise("plinth_stone", (0.03, 0.03, 0.032), (0.08, 0.075, 0.07), scale=3, rough=0.6, bump=0.3)
    pl = [k.box("plinth", (1.8, 1.6, 1.0), (0, 0, 0.5), pl_m), k.box("plinth_cap", (2.0, 1.8, 0.12), (0, 0, 1.06), pl_m)]
    for o in pl:
        k.tag(o, "plinth")
    # bronze statue: the rigged hero wearing one patinated bronze material
    bronze = k.mat_noise("patina_bronze", (0.08, 0.12, 0.06), (0.36, 0.24, 0.1), scale=5, rough=0.45, metal=0.8, bump=0.4)
    k.hero("arjuna", (0, 0, 1.12), 20, "braced", tag_name="statue", silhouette=bronze)
    # mural wall: glowing vermilion-terracotta panels with cream warrior silhouettes
    wall_m = k.mat_noise("mural_glow", (0.6, 0.12, 0.03), (1.0, 0.35, 0.1), scale=1.2, rough=1.0, bump=0.0)
    for n in wall_m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Emission Strength"].default_value = 1.6
            src = n.inputs["Base Color"].links[0].from_socket if n.inputs["Base Color"].links else None
            if src is not None:
                wall_m.node_tree.links.new(src, n.inputs["Emission Color"])
    mu = []
    for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
        mu.append(k.box(f"mural{i}", (4.2, 0.2, 5.6), (x, 5.0, 3.1), wall_m))
        mu.append(k.box(f"mural_frame{i}", (4.5, 0.15, 6.0), (x, 5.12, 3.1), k.mat("frame_dark", (0.01, 0.01, 0.01), 0.6)))
    for o in mu:
        k.tag(o, "murals")
    cream = k.emission("parchment", (0.95, 0.85, 0.65), 2.2)
    figs = k.soldier_line(-8.0, 8.0, 4.85, 11, kind="krk_pandava_archer", m=cream, seed=3, face=90, jitter=0.2, scale=1.4,
                          tag_name="mural_figures")
    for r in figs:
        r.scale[0] *= 0.08
        r.location.z = 0.9
    cav = k.kit("krk_kaurava_cavalry", (-4.4, 4.85, 3.0), face=-90, scale=1.0, m=cream)
    cav.scale[0] *= 0.08
    k.tag(cav, "mural_figures")
    cav2 = k.instance(cav, (4.6, 4.85, 3.0), face=90, scale=1.0)
    cav2.scale[0] *= 0.08
    k.tag(cav2, "mural_figures")
    # crimson script panels flanking the plinth
    red = k.emission("script_red", (0.9, 0.05, 0.03), 4.0)
    dark = k.mat("panel_dark", (0.015, 0.012, 0.012), 0.5)
    sc = []
    for side in (-1, 1):
        x = side * 3.4
        sc.append(k.box(f"script_panel{side}", (1.2, 0.1, 2.4), (x, 1.5, 1.6), dark, rot=(0, 0, side * 20)))
        for j in range(9):
            for c in range(3):
                w = rnd.uniform(0.15, 0.3)
                sc.append(k.box(f"glyph{side}_{j}_{c}", (w, 0.04, 0.06), (x - 0.35 + c * 0.35 + rnd.uniform(-0.05, 0.05),
                                1.5 - 0.06, 2.6 - j * 0.22), red, rot=(0, 0, side * 20)))
    for o in sc:
        k.tag(o, "script")
    # lights: cool top rim spot on the bronze, warm amber key, crimson wash on the wall
    k.light("SPOT", (0, 2.2, 7.5), color=(0.55, 0.85, 1.0), energy=4500, size=0.3, target=(0, 0, 2.0), spot=22)
    k.light("SPOT", (-3.5, -4.5, 4.5), color=(1.0, 0.65, 0.3), energy=2500, size=0.5, target=(0, 0, 2.0), spot=18)
    k.light("AREA", (0, 3.5, 7.5), color=(1.0, 0.3, 0.12), energy=1200, size=10, target=(0, 5, 2))
    k.camera((1.0, -4.0, 1.0), (0, 0.5, 2.25), lens=32, dof_target=(0, 0, 2.0), fstop=4)
    k.post(mist=(5, 18, (0.12, 0.2, 0.22), 0.3), bloom=0.5, bloom_threshold=1.0, vignette=0.4, contrast=10, saturation=1.05)
