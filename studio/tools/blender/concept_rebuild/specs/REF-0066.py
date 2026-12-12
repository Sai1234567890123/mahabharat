"""REF-0066 Blender 5.1 stylised pipeline breakdown, Mahabharata take: an astra mudra beat. Top half: the lit render,
Arjuna low angle in a dark teal chamber lit by phosphor-green and red screens, wrestling crackling magenta-cyan plasma
between his hands. Bottom half: the grey clay viewport breakdown of the same set (split-frame like the reel)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Astra Mudra Plasma: Render over Clay Viewport Split"
TARGET_CELL = (6, 7)
CHECKLIST = [
    dict(item="Hero channelling energy, low-angle character shot", src="end_beats / camera_angle", tags=["hero"], min=0.05, where="upper_half"),
    dict(item="Crackling magenta-cyan plasma between the hands", src="end_beats / vfx", tags=["plasma"], min=0.01, where="upper_half"),
    dict(item="Phosphor-green / red CRT screens lighting the dark teal room", src="lighting / middle_beats", tags=["screens"], min=0.01),
    dict(item="Grey clay viewport breakdown in the lower half", src="animation_style", tags=["clay_view"], min=0.3, where="lower_third"),
    dict(item="Low angle looking up", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Neon magenta-cyan rim light against dark charcoal-teal", src="lighting / palette", visual=True),
    dict(item="Stylised painterly / ink-outline Blender look", src="art_style", visual=True),
]
VISUAL = {5: "pass: magenta and cyan rims and plasma arcs over a near-black teal chamber with green/red CRT screens", 6: "partial: kuwahara + ink give a painted edge, but the clay half is a simple blockout card, not a true viewport of the same set"}


def build(k):
    import _s4 as s
    from mathutils import Vector
    rnd = random.Random(5)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.012, 0.014), horizon=(0.005, 0.02, 0.022), strength=1.0)
    h = k.hero("arjuna", (0, 0, 0), 0, "mudra", tag_name="hero")
    hl, hr = s.bone(h, "hand_fk.L"), s.bone(h, "hand_fk.R")
    c = (hl + hr) / 2 + Vector((0, -0.12, 0.02))
    mag = k.emission("plasma_mag", (1.0, 0.15, 0.8), 25)
    cyan = k.emission("plasma_cyan", (0.2, 0.75, 1.0), 25)
    pl = []
    for i in range(7):
        a = c + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.2, 0.1), rnd.uniform(-0.3, 0.35)))
        b = c + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.2, 0.1), rnd.uniform(-0.3, 0.35)))
        pl.append(s.bolt(k, tuple(a), tuple(b), 7, 0.06, mag if i % 2 else cyan, i, f"arc{i}", w=0.012))
    pl.append(k.sphere("plasma_core", 0.09, c, k.emission("core", (0.9, 0.8, 1.0), 30), seg=16))
    pl.append(k.sphere("plasma_glow", 0.2, c, k.glow_falloff("pglow", (0.8, 0.3, 1.0), 1.5, 2.0), seg=24))
    for o in pl:
        k.tag(o, "plasma")
    k.light("POINT", tuple(c), (0.9, 0.3, 1.0), 120, size=0.1)
    k.light("AREA", (0.6, -1.0, 2.3), (0.4, 0.5, 0.6), 20, size=1.0, target=(0, 0, 1.5))
    k.light("SPOT", (-1.8, 1.2, 2.2), (0.2, 0.7, 1.0), 1800, size=0.2, target=(0, 0, 1.5), spot=35)
    k.light("SPOT", (1.8, 1.2, 2.0), (1.0, 0.15, 0.6), 1800, size=0.2, target=(0, 0, 1.5), spot=35)
    # dark teal chamber with CRT screens
    wall = k.mat("lab", (0.02, 0.05, 0.055), rough=0.7)
    room = [k.box("back", (8, 0.3, 6), (0, 2.6, 3), wall), k.plane("floor", 10, 10, (0, 0, 0), wall)]
    scr = []
    for i, (x, col) in enumerate(((-1.6, (0.1, 1.0, 0.35)), (1.7, (1.0, 0.12, 0.08)), (-0.6, (0.1, 1.0, 0.35)))):
        z = 2.1 + 0.6 * (i == 2)
        scr.append(k.box(f"crt{i}", (0.8, 0.5, 0.6), (x, 2.2, z), k.mat("crt_body", (0.03, 0.035, 0.035), rough=0.5)))
        scr.append(k.box(f"scr{i}", (0.62, 0.02, 0.44), (x, 1.94, z), k.emission(f"scr_m{i}", col, 3.5)))
    for o in room:
        k.tag(o, "room")
    for o in scr:
        k.tag(o, "screens")
    cam = k.camera((0.15, -2.0, 0.75), (0, 0, 1.05), lens=28, roll=-6)
    # lower half: grey clay viewport card parented to the camera, with clay CRT + hands blockout
    clay = k.mat("clay", (0.45, 0.45, 0.45), rough=0.6)
    card = k.plane("viewport", 0.76, 0.66, (0, 0, 0), clay)
    card.parent = cam
    card.location = (0, -0.33, -1.0)
    vp = [card]
    for i, (x, y, w, hh) in enumerate(((-0.15, -0.36, 0.26, 0.18), (0.16, -0.4, 0.18, 0.13), (0.0, -0.56, 0.5, 0.07))):
        b = k.box(f"vp_box{i}", (w, hh, 0.04), (0, 0, 0), clay)
        b.parent = cam
        b.location = (x, y, -0.98)
        vp.append(b)
    sph = k.sphere("vp_sphere", 0.05, (0, 0, 0), clay, seg=16)
    sph.parent = cam
    sph.location = (0.0, -0.2, -0.97)
    vp.append(sph)
    for o in vp:
        o.visible_shadow = False
        k.tag(o, "clay_view")
    lamp = k.light("AREA", (0, 0, 0), (1, 1, 1), 6, size=0.5)
    lamp.parent = cam
    lamp.location = (0.2, 0.0, -0.4)
    lamp.rotation_euler = (0.6, 0.3, 0)
    k.post(bloom=0.8, bloom_threshold=0.8, kuwahara=4, ink=0.5, vignette=0.2, contrast=10)
