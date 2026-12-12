"""REF-0183 (reel: 2.5D matte-card projection breakdown, neon night bridge action in a stylized cel/painterly look) as
a Mahabharata frame: night over Indraprastha. A low camera looks up along a lavender-steel and bronze truss causeway
between palace towers; Arjuna (the one rig) draws the Gandiva on the bridge, cyan and magenta astra energy bursting off
the arrow. Behind him the palace skyline is built as layered flat matte cards (shikharas, domes, gateway towers) that
fade from violet to lavender with distance, and a glowing cyan Sudarshana-wheel crest crowns the nearest rooftop.
Anime style. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indraprastha night: Arjuna on the neon truss causeway"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero warrior in a dramatic pose on the bridge", src="middle_beats / shot_scale", tags=["arjuna"],
         min=0.03),
    dict(item="Foreground truss bridge geometry (the only fully modelled hero set)", src="start_beats / blender_tasks",
         tags=["bridge"], min=0.08),
    dict(item="Palace skyline as layered flat matte cards behind", src="blender_tasks / mahabharata_application",
         tags=["skyline"], min=0.10),
    dict(item="Glowing cyan emblem crest on a rooftop", src="start_beats / vfx_elements", tags=["emblem"], min=0.004),
    dict(item="Cyan and magenta energy bursts with motion streaks", src="vfx_elements / end_beats",
         tags=["bursts"], min=0.01),
    dict(item="Low-angle sweep under/along the bridge, looking up", src="camera_angle", cam=dict(pitch_min=6)),
    dict(item="Cool indigo night lit by magenta and cyan emissive light with sharp rim highlights", src="lighting",
         visual=True),
    dict(item="Violet-indigo, lavender steel, electric cyan, neon magenta, warm gold accents; cel/painterly",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: magenta and cyan rims and bursts light Arjuna and the lavender truss with sharp anime highlights; the indigo night sky and far matte cards render near-black, so the electric sky glow is missing",
    7: "partial: lavender steel, bronze-gold rail, electric cyan crest and neon magenta streaks read well; violet-indigo backdrop too dark and posterize bands the deck underside into rainbow steps",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent5 as A5
    rnd = random.Random(183)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.01, 0.07), horizon=(0.25, 0.1, 0.35), ground=(0.03, 0.02, 0.06), strength=0.8,
                stars=0.4)
    cam = Vector((4.4, -6.4, 5.3))
    deck_z = 6.0

    # ---------------------------------------------------------------- skyline: layered matte cards
    layers = (  # (y, base colour, top colour, count, height range)
        (70, (0.3, 0.2, 0.5), (0.55, 0.45, 0.75), 9, (14, 30)),
        (45, (0.12, 0.07, 0.28), (0.32, 0.2, 0.5), 8, (12, 26)),
        (28, (0.04, 0.02, 0.12), (0.14, 0.07, 0.3), 7, (10, 22)),
    )
    S = []
    for li, (y, c0, c1, n, hr) in enumerate(layers):
        m = A5.gradient_emit(f"card{li}", c0, c1, strength=1.0, axis="Z", lo=0, hi=hr[1])
        span = 30 + y * 0.6
        for i in range(n):
            x = -span / 2 + (i + rnd.uniform(0.1, 0.9)) * span / n
            hh = rnd.uniform(*hr)
            w = rnd.uniform(4, 8)
            parts = [k.box(f"card{li}_{i}_body", (w, 0.1, hh * 0.6), (x, y, hh * 0.3), m)]
            if i % 3 == 0:                      # shikhara silhouette
                parts.append(k.cyl(f"card{li}_{i}_spire", w * 0.42, hh * 0.45, (x, y, hh * 0.6), m, seg=4, r2=0.2))
            elif i % 3 == 1:                    # dome + finial
                parts.append(k.sphere(f"card{li}_{i}_dome", w * 0.38, (x, y, hh * 0.6), m, seg=16))
                parts.append(k.cyl(f"card{li}_{i}_fin", 0.25, w * 0.6, (x, y, hh * 0.6 + w * 0.3), m, seg=6, r2=0.02))
            else:                               # gateway tower (gopuram block)
                parts.append(k.cyl(f"card{li}_{i}_gop", w * 0.45, hh * 0.35, (x, y, hh * 0.6), m, seg=4, r2=w * 0.2))
            o = k.join(parts, f"card{li}_{i}")
            from mathutils import Matrix        # pressed flat in place (join leaves the origin at 0): a matte card
            o.data.transform(Matrix.Translation((0, y, 0)) @ Matrix.Scale(0.02, 4, (0, 1, 0)) @
                             Matrix.Translation((0, -y, 0)))
            S.append(o)
            if li > 0:                          # lit window slits on the nearer cards
                wm = k.emission(f"win{li}_{i}", (1.0, 0.75, 0.35) if i % 2 else (0.3, 0.9, 1.0), 2.0)
                for j in range(rnd.randint(3, 7)):
                    S.append(k.box(f"win{li}_{i}_{j}", (0.35, 0.05, 0.9), (x + rnd.uniform(-w / 3, w / 3), y - 0.2,
                                                                       rnd.uniform(2, hh * 0.55)), wm))
    for o in S:
        k.tag(o, "skyline")

    # nearest rooftop tower carrying the cyan Sudarshana crest
    tower_m = k.mat("tower", (0.08, 0.06, 0.16), rough=0.6)
    k.tag(k.box("crest_tower", (5, 5, 18), (-7.5, 16, 9), tower_m), "skyline")
    cyan = k.emission("crest_cyan", (0.2, 0.95, 1.0), 3.0)
    E = [k.torus("crest_ring", 2.4, 0.2, (0, 0, 0), cyan, rot=(90, 0, 0), seg=48, minor=8),
         k.torus("crest_ring2", 0.9, 0.12, (0, 0, 0), cyan, rot=(90, 0, 0), seg=32, minor=6)]
    for i in range(12):
        a = math.radians(i * 30)
        E.append(A5.beam(k, f"crest_spoke{i}", (0.9 * math.cos(a), 0, 0.9 * math.sin(a)),
                         (2.4 * math.cos(a), 0, 2.4 * math.sin(a)), 0.09, 0.09, cyan, seg=6))
    crest = k.join(E, "crest")
    crest.location = (-7.5, 12.2, 21.5)
    crest.rotation_euler[2] = math.radians(-33)                  # turn the wheel face toward the camera
    k.tag(crest, "emblem")

    # ---------------------------------------------------------------- truss causeway (lavender steel + bronze)
    steel = A5.toon_mat("lav_steel", (0.55, 0.5, 0.78), flat=0.08, outline_w=0.12)
    bronze = A5.toon_mat("bronze", (0.75, 0.48, 0.2), flat=0.1, outline_w=0.12)
    B = [k.box("deck", (4.0, 60, 0.4), (0, 10, deck_z - 0.2), steel)]
    th = 3.0                                         # deck truss: chords hang below the deck (camera sweeps under it)
    for sx in (-1, 1):
        x = sx * 1.9
        B.append(k.box(f"top_chord{sx}", (0.3, 60, 0.35), (x, 10, deck_z - 0.5), bronze))
        B.append(k.box(f"bottom_chord{sx}", (0.3, 60, 0.35), (x, 10, deck_z - th), steel))
        B.append(k.box(f"rail{sx}", (0.08, 60, 0.08), (x, 10, deck_z + 1.0), bronze))
        for i in range(16):
            y0 = -18 + i * 3.6
            B.append(A5.beam(k, f"post{sx}_{i}", (x, y0, deck_z - th), (x, y0, deck_z - 0.5), 0.1, 0.1, steel, seg=6))
            B.append(A5.beam(k, f"diag{sx}_{i}", (x, y0, deck_z - th), (x, y0 + 3.6, deck_z - 0.5), 0.08, 0.08,
                             bronze, seg=6))
            B.append(A5.beam(k, f"stanchion{sx}_{i}", (x, y0, deck_z), (x, y0, deck_z + 1.0), 0.04, 0.04, steel, seg=6))
    for i in range(16):                              # cross braces under the deck
        y0 = -18 + i * 3.6
        B.append(A5.beam(k, f"xbrace{i}", (-1.9, y0, deck_z - th), (1.9, y0 + 3.6, deck_z - 0.5), 0.07, 0.07, steel,
                         seg=6))
    for i in range(3):                               # piers down into the dark
        y0 = 2 + i * 14
        B.append(k.box(f"pier{i}", (2.4, 2.4, deck_z), (0, y0, deck_z / 2 - th), steel))
    for o in B:
        k.tag(o, "bridge")

    # ---------------------------------------------------------------- Arjuna on the bridge, near rail
    h = k.hero("arjuna", (1.5, -2.0, deck_z), face=0, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    grip, sp = A1.drawn_bow(k, h, tag_name="arjuna")
    A5.tint_hero(h, (0.6, 0.45, 1.0), fac=0.25, blend="COLOR")

    # ---------------------------------------------------------------- energy bursts + motion streaks
    cyan_b = k.emission("burst_cyan", (0.25, 0.95, 1.0), 2.6)
    mag_b = k.emission("burst_mag", (1.0, 0.15, 0.75), 2.6)
    fwd = (grip - sp).normalized()
    tip = grip + fwd * 0.6
    V = [A5.starburst(k, "burst_c", tuple(tip), tuple(cam), 14, 0.12, 1.0, 0.08, cyan_b, seed=1),
         A5.starburst(k, "burst_m", tuple(tip + fwd * 0.4 + Vector((0, 0, 0.3))), tuple(cam), 10, 0.15, 1.4, 0.07,
                      mag_b, seed=2)]
    for i in range(7):                               # streaks trailing back from the arrow line
        off = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.6, 0.9)))
        p0 = sp + off - fwd * rnd.uniform(1.5, 3.5)
        p1 = tip + off * 0.3
        V.append(k.ribbon(f"streak{i}", [tuple(p0), tuple(p1)], [0.01, 0.08], cyan_b if i % 2 else mag_b,
                          up=(cam - tip).normalized()))
    for o in V:
        o.visible_shadow = False
        k.tag(o, "bursts")

    # ---------------------------------------------------------------- lights: indigo bounce + magenta / cyan rims
    k.light("AREA", (0, -12, 2), color=(0.35, 0.3, 0.8), energy=900, size=10, target=(0, 0, deck_z))
    k.light("SPOT", (-6, 4, deck_z + 6), color=(1.0, 0.2, 0.8), energy=4000, size=0.5, target=(1.5, -2, deck_z + 1),
            spot=40)
    k.light("SPOT", (6, 3, deck_z + 4), color=(0.2, 0.9, 1.0), energy=3500, size=0.5, target=(1.5, -2, deck_z + 1),
            spot=40)
    k.light("AREA", (5, -7, 7), color=(0.6, 0.5, 1.0), energy=350, size=2, target=(1.5, -2, deck_z + 1.2))
    k.light("POINT", tuple(tip), color=(0.4, 0.9, 1.0), energy=300, size=0.3).visible_camera = False

    k.camera(tuple(cam), (0.9, -1.0, deck_z + 1.5), lens=36)
    k.post(posterize=10, ink=0.8, bloom=0.4, saturation=1.2, contrast=10, vignette=0.25)
