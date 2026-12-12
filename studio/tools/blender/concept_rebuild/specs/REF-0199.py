"""REF-0199 (reel: 2.5D parallax flythrough of floating cut-out mythological paintings of the Dashavatara in violet and
magenta nebula, ending on a golden-haloed saffron figure above a blue-skinned warrior bathed in cosmic light) as a
Mahabharata frame: the opening-credits / creation prologue. A tilted floating camera among gold-framed painted plates
staggered in depth, each carrying our own simple avatar motif (Matsya fish, Kurma turtle, Varaha boar, Narasimha's
maned head, Vamana's parasol) in gold relief, nebula clouds and stardust behind; centre, Krishna (the one rig,
hue-shifted blue) in cosmic light under a saffron Narayana figure ringed by a golden halo. No reel artwork is copied:
plates are procedural paint. 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dashavatara plates in the cosmic nebula"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Floating painted plates staggered in Z-depth (multi-plane parallax)", src="art_style / blender_tasks",
         tags=["plates"], min=0.1),
    dict(item="Avatar motifs on the plates (Matsya, Kurma, Varaha, Narasimha, Vamana)", src="start_beats / middle_beats",
         tags=["avatars"], min=0.008),
    dict(item="Blue-skinned warrior bathed in cosmic light", src="end_beats", tags=["krishna"], min=0.02),
    dict(item="Golden-haloed saffron figure above him", src="end_beats", tags=["saffron"], min=0.008),
    dict(item="Radial aura blooms / golden halo rings", src="lighting / vfx_elements", tags=["halo"], min=0.004),
    dict(item="Glowing violet-magenta nebula clouds", src="start_beats / vfx_elements", tags=["nebula"], min=0.12),
    dict(item="Floating golden / white light motes and starfield depth", src="vfx_elements", tags=["motes"], min=0.001),
    dict(item="Self-illuminated paintings, magenta/violet blooms, cyan-gold aura rims; violet, magenta, indigo, saffron, "
              "vermilion, gold, cyan", src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: self-lit painted plates, strong magenta/violet nebula with a cyan bloom, gold rayed halo and cyan aura "
       "ring read well; Krishna's skin reads grey-mauve rather than clearly blue and his costume stays red",
}


def motif(k, kind, m, name):
    """small avatar relief built around the origin in the XZ plane (faces -Y), ~1 m across"""
    P = []
    if kind == "matsya":
        P.append(k.sphere(name + "_body", 1.0, (0, 0, 0), m, seg=20, scale=(0.42, 0.06, 0.18)))
        P.append(k.ribbon(name + "_tail", [(0.38, 0, 0), (0.62, 0, 0)], [0.05, 0.36], m, up=(0, 1, 0)))
        P.append(k.ribbon(name + "_fin", [(-0.05, 0, 0.15), (0.12, 0, 0.3)], [0.18, 0.02], m, up=(0, 1, 0)))
        for i in range(4):
            P.append(k.torus(name + f"_wave{i}", 0.12, 0.012, (-0.45 + i * 0.3, 0, -0.38), m, rot=(90, 0, 0), seg=24, minor=4))
    elif kind == "kurma":
        P.append(k.sphere(name + "_shell", 1.0, (0, 0, 0.0), m, seg=24, scale=(0.48, 0.06, 0.28)))
        P.append(k.sphere(name + "_head", 0.1, (-0.55, 0, 0.02), m, seg=12))
        for sx in (-1, 1):
            P.append(k.sphere(name + f"_flip{sx}", 1.0, (sx * 0.3, 0, -0.24), m, seg=12, scale=(0.16, 0.05, 0.07)))
        P.append(k.cyl(name + "_mount", 0.06, 0.6, (0, 0, 0.2), m, seg=8, r2=0.01))
    elif kind == "varaha":
        P.append(k.sphere(name + "_body", 1.0, (0, 0, 0), m, seg=20, scale=(0.4, 0.06, 0.22)))
        P.append(k.sphere(name + "_head", 1.0, (-0.42, 0, 0.05), m, seg=16, scale=(0.18, 0.05, 0.13)))
        P.append(k.ribbon(name + "_tusk", [(-0.52, 0, 0.0), (-0.62, 0, 0.12)], [0.03, 0.005], m, up=(0, 1, 0)))
        for sx in (-0.25, -0.1, 0.12, 0.27):
            P.append(k.box(name + f"_leg{sx}", (0.06, 0.04, 0.22), (sx, 0, -0.27), m))
        P.append(k.sphere(name + "_earth", 0.16, (-0.62, 0, 0.32), m, seg=16))
    elif kind == "narasimha":
        P.append(k.torus(name + "_mane", 0.3, 0.1, (0, 0, 0.1), m, rot=(90, 0, 0), seg=32, minor=8))
        P.append(k.sphere(name + "_face", 0.22, (0, 0, 0.1), m, seg=16, scale=(1, 0.3, 1.1)))
        P.append(k.cyl(name + "_body", 0.25, 0.55, (0, 0, -0.65), m, seg=12, r2=0.18))
        for sx in (-1, 1):
            P.append(k.ribbon(name + f"_arm{sx}", [(sx * 0.22, 0, -0.2), (sx * 0.5, 0, 0.05), (sx * 0.6, 0, 0.35)],
                              [0.08, 0.07, 0.04], m, up=(0, 1, 0)))
    else:  # vamana with parasol
        P.append(k.cyl(name + "_body", 0.15, 0.45, (0, 0, -0.5), m, seg=12, r2=0.1))
        P.append(k.sphere(name + "_head", 0.1, (0, 0, 0.03), m, seg=12))
        P.append(k.cyl(name + "_stick", 0.012, 0.75, (0.22, 0, -0.4), m, seg=6))
        P.append(k.cyl(name + "_parasol", 0.32, 0.12, (0.22, 0, 0.35), m, seg=20, r2=0.02))
    return k.join(P, name)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent4 as a4
    rnd = random.Random(199)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.005, 0.04), horizon=(0.06, 0.02, 0.09), ground=(0.01, 0.005, 0.03), strength=1.0)
    cam = (0.2, -7.5, 2.5)

    # ---------------------------------------------------------------- nebula and stars
    NB = []
    NB += a1.cloud_cards(k, (-6, 30, 6), (14, 6, 10), 18, r=(5, 11), c1=(0.45, 0.08, 0.55), c2=(0.85, 0.12, 0.55),
                         strength=1.0, seed=1, name="neb_mag", squash=0.6, power=2.0)
    NB += a1.cloud_cards(k, (7, 34, 2), (14, 6, 12), 16, r=(5, 12), c1=(0.15, 0.08, 0.6), c2=(0.35, 0.15, 0.8),
                         strength=0.9, seed=2, name="neb_vio", squash=0.6, power=2.0)
    NB += a1.cloud_cards(k, (0, 26, -6), (10, 4, 3), 8, r=(4, 7), c1=(0.05, 0.4, 0.6), c2=(0.1, 0.7, 0.8),
                         strength=0.6, seed=3, name="neb_cyan", squash=0.5, power=2.2)
    for o in NB:
        k.tag(o, "nebula")
    st = k.motes((0, 22, 3), (22, 8, 20), n=900, r=(0.02, 0.06), color=(1.0, 0.95, 0.9), strength=10, seed=4, name="stars")
    gm = k.motes((0, 0, 3), (5, 5, 5), n=220, r=(0.01, 0.03), color=(1.0, 0.8, 0.4), strength=12, seed=5, name="gold_motes")
    k.tag(gm, "motes")
    k.tag(st, "motes")

    # ---------------------------------------------------------------- painted plates with avatar reliefs
    frame_m = k.mat("plate_frame", (0.8, 0.55, 0.2), rough=0.3, metal=1.0)
    paints = [((0.12, 0.05, 0.35), (0.85, 0.35, 0.1)), ((0.5, 0.06, 0.05), (0.95, 0.6, 0.15)),
              ((0.05, 0.12, 0.4), (0.3, 0.6, 0.75)), ((0.35, 0.04, 0.25), (0.95, 0.45, 0.2)),
              ((0.1, 0.05, 0.3), (0.65, 0.2, 0.55))]
    relief = k.emission("relief_m", (1.0, 0.72, 0.3), 2.2)
    dark_relief = k.mat("relief_dark", (0.05, 0.02, 0.06), rough=0.6)
    plates = [("matsya", (-2.6, -2.5, 5.2), (1.7, 2.2), (8, 0, 28)), ("kurma", (2.7, -1.5, 4.6), (1.9, 2.4), (-6, 0, -30)),
              ("varaha", (-3.2, 1.5, 1.4), (2.1, 2.6), (4, 0, 35)), ("narasimha", (3.3, 2.5, 1.0), (2.2, 2.8), (-4, 0, -32)),
              ("vamana", (-0.6, 7.0, 7.4), (2.4, 3.0), (0, 0, 8))]
    PL, AV = [], []
    for i, (kind, loc, (w, hgt), rot) in enumerate(plates):
        pm = a4.noise_emission_mat(f"paint{i}", paints[i][0], paints[i][1], strength=1.1, scale=2.5 + i * 0.4)
        card = k.plane(f"plate{i}", w, hgt, loc, pm, rot=(90 + rot[0], rot[1], rot[2]))
        PL.append(card)
        bars = [k.box(f"plate{i}_t", (w + 0.1, 0.05, 0.06), (0, 0, 0), frame_m), k.box(f"plate{i}_b", (w + 0.1, 0.05, 0.06), (0, 0, 0), frame_m),
                k.box(f"plate{i}_l", (0.06, 0.05, hgt), (0, 0, 0), frame_m), k.box(f"plate{i}_r", (0.06, 0.05, hgt), (0, 0, 0), frame_m)]
        offs = [(0, hgt / 2), (0, -hgt / 2), (-w / 2, 0), (w / 2, 0)]
        for b, (ox, oz) in zip(bars, offs):
            b.parent = card
            b.location = (ox, oz, 0.0)        # plane local: X across, Y up (rotated 90 about X)
            b.rotation_euler = (math.radians(-90), 0, 0)
            PL.append(b)
        mo = motif(k, kind, relief if i % 2 == 0 else dark_relief, f"avatar_{kind}")
        mo.parent = card
        mo.location = (0, 0, 0.05)
        mo.rotation_euler = (math.radians(-90), 0, 0)
        mo.scale = (w * 0.75, w * 0.75, w * 0.75)
        AV.append(mo)
    for o in PL:
        k.tag(o, "plates")
    for o in AV:
        k.tag(o, "avatars")

    # ---------------------------------------------------------------- saffron Narayana figure and golden halo above
    saff = k.mat("saffron", (0.95, 0.42, 0.05), rough=0.5, emit=(1.0, 0.45, 0.05), emit_strength=1.2)
    sf = [k.cyl("saffron_robe", 0.38, 1.1, (0, 1.2, 3.0), saff, seg=16, r2=0.22),
          k.sphere("saffron_head", 0.16, (0, 1.2, 4.3), saff, seg=16),
          k.cyl("saffron_crown", 0.12, 0.28, (0, 1.2, 4.42), k.emission("crown_m", (1.0, 0.8, 0.3), 3), seg=12, r2=0.05)]
    for i, (sx, z) in enumerate(((-1, 3.95), (1, 3.95), (-1, 3.6), (1, 3.6))):
        sf.append(k.ribbon(f"saffron_arm{i}", [(sx * 0.25, 1.2, z), (sx * 0.55, 1.15, z + 0.15 - 0.1 * i), (sx * 0.75, 1.1, z + 0.45 - 0.2 * i)],
                           [0.1, 0.09, 0.07], saff, up=(0, 1, 0)))
    for o in sf:
        k.tag(o, "saffron")
    ring_m = k.emission("halo_ring", (1.0, 0.75, 0.3), 4.0)
    H = []
    for i, r in enumerate((0.75, 1.0, 1.35)):
        H.append(k.torus(f"halo{i}", r, 0.025 if i else 0.04, (0, 1.35, 4.25), ring_m, rot=(90, 0, 0), seg=96, minor=6))
    ray_m = k.glow_falloff("halo_ray_m", (1.0, 0.7, 0.3), 1.4, 1.0)
    for i in range(16):
        a = 2 * math.pi * i / 16
        L = 2.1 if i % 2 else 2.8
        H.append(k.ribbon(f"halo_ray{i}", [(math.cos(a) * 1.4, 1.4, 4.25 + math.sin(a) * 1.4),
                                            (math.cos(a) * L, 1.4, 4.25 + math.sin(a) * L)], [0.06, 0.0], ray_m, up=(0, 1, 0)))
    for o in H:
        o.visible_shadow = False
        k.tag(o, "halo")

    # ---------------------------------------------------------------- Krishna, blue-skinned, in cosmic light
    h = k.hero("krishna", (0, -1.6, 0.0), face=-8, pose_name="mudra", tag_name="krishna")
    a1.tint_hero(h, (0.1, 0.3, 0.85), fac=0.45, blend="COLOR")
    aura_m = k.emission("aura_m", (0.3, 0.9, 1.0), 2.5)
    for i, r in enumerate((1.05, 1.25)):
        a = k.torus(f"aura{i}", r, 0.02, (0, -1.25, 0.95), aura_m, rot=(90, 0, 0), seg=96, minor=6, scale=(0.7, 1, 1))
        a.visible_shadow = False
        k.tag(a, "halo")
    k.light("SPOT", (0.5, -5.5, 4.5), color=(1.0, 0.85, 0.6), energy=1800, size=0.5, target=(0, -1.6, 1.0), spot=30).visible_camera = False
    k.light("POINT", (-1.4, -0.6, 1.8), color=(0.3, 0.85, 1.0), energy=700, size=0.5).visible_camera = False
    k.light("POINT", (1.5, -0.6, 1.5), color=(0.9, 0.2, 0.8), energy=600, size=0.5).visible_camera = False

    k.camera(cam, (0.0, 2, 2.5), lens=30, roll=-7)
    k.post(bloom=0.6, kuwahara=4, vignette=0.35, saturation=1.2, contrast=8)
