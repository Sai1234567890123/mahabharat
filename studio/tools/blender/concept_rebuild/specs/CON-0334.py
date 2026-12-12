"""CON-0334 Noir powergrade chariot duel (Kurukshetra, 2D/3D hybrid): a wide side-on eye-level frame of Arjuna at full
draw on his chariot, graded stark black / grey / white with boiled ink outlines, while hand-drawn orange fire wisps
(the only colour pop) lick the wheel, a horizontal anamorphic flare streaks across from the low sun, and a white comic
speech bubble with a red mantra glyph breaks the top frame bar."""
import math
TITLE = "Noir powergrade chariot duel with Grease-Pencil fire and flare"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw on the chariot (hero foreground)", src="description / story_purpose", tags=["arjuna"], min=0.015),
    dict(item="Blocked-out chariot side-on", src="required_assets / camera", tags=["chariot"], min=0.05),
    dict(item="2D Grease-Pencil fire wisps (colour pop)", src="vfx", tags=["fire"], min=0.008),
    dict(item="Horizontal anamorphic lens-flare streak", src="vfx / lighting", tags=["flare"], min=0.003),
    dict(item="Stylised comic speech/mantra bubble breaking the frame bar", src="vfx", tags=["bubble"], min=0.006, where="upper_half"),
    dict(item="Eye-level wide side-on composition", src="camera", cam=dict(lens_max=40, z_min=1.0, z_max=2.6, pitch_min=-8, pitch_max=8)),
    dict(item="Stark monochrome high-contrast chiaroscuro with bright rim light", src="lighting / palette", visual=True),
    dict(item="Boiled ink outlines, graphic-novel noir with selective orange pop", src="style", visual=True),
]
VISUAL = {6: "pass: stark black/grey/white grade, hard white sky rim behind the chariot, deep black ground shadows",
          7: "partial: ink outlines and posterized noir read, orange fire wisps are the only colour pop; the line boil is static (one frame) and Arjuna reads small at the left edge, side-on rather than in an obvious full draw"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.05, 0.05), horizon=(0.85, 0.85, 0.85), ground=(0.04, 0.04, 0.04), strength=1.0,
                sun_dir=Vector((0.9, 0.6, 0.12)).normalized(), sun_color=(1, 1, 1), sun_glow=8.0, glow_size=0.05)
    k.sun(azimuth=150, elevation=14, color=(1, 1, 1), strength=7.0, angle=1.0)      # hard white rim from behind right
    k.ground(c1=(0.08, 0.08, 0.08), c2=(0.22, 0.22, 0.22), scale=0.4, bump=0.3)
    grey = k.mat("clay_grey", (0.35, 0.35, 0.35), 0.7)
    dark = k.mat("ink_dark", (0.03, 0.03, 0.03), 0.8)
    ch = k.kit("krk_arjuna_chariot", (0, 4, 0), 90, m=grey)
    k.tag(ch, "chariot")
    tm = k.kit("krk_horse_team", (6.8, 4, 0), 90, m=dark)
    k.tag(tm, "chariot")
    h = k.hero("arjuna", (-2.0, -1.2, 0), face=90, pose_name="bow_full_draw")
    A.slim(h, 1)
    k.set_mat(h.rig, k.mat("arjuna_grey", (0.8, 0.8, 0.8), 0.5))
    k.light("AREA", (-4.5, -4, 3.5), (1, 1, 1), 600, 1.5, target=(-2.0, -1.2, 1.3))
    # distant enemy silhouettes and banners as black ink shapes
    k.soldier_line(-30, 30, 40, 22, kind="krk_kaurava_soldier", m=dark, seed=2, face=0, jitter=2.0, tag_name="crowd")
    for i in range(6):
        k.box(f"pole{i}", (0.1, 0.1, 8), (-25 + i * 10, 38, 4), dark)
        k.plane(f"flag{i}", 2.2, 1.4, (-24 + i * 10, 38, 7.2), dark, rot=(90, 0, 0))
    # 2D fire wisps: flat orange ribbons curling up off the wheel and the ground (the only colour)
    fire = k.emission("gp_fire", (1.0, 0.22, 0.0), 1.6)
    core = k.emission("gp_fire_core", (1.0, 0.45, 0.02), 2.2)
    rnd = random.Random(5)
    F = []
    for i in range(9):
        x = 0.2 + i * 0.55 + rnd.uniform(-0.3, 0.3)
        y = 3.0 + rnd.uniform(-0.3, 0.3)
        hgt = rnd.uniform(0.8, 1.9)
        pts = [Vector((x + 0.25 * math.sin(t * 2.3 + i), y, 0.05 + t * hgt)) for t in [j / 6 for j in range(7)]]
        F.append(k.ribbon(f"wisp{i}", pts, [0.32, 0.36, 0.3, 0.22, 0.14, 0.07, 0.01], fire if i % 3 else core, up=(0, 1, 0)))
    for o in F:
        o.visible_shadow = False
        o.visible_diffuse = False
        k.tag(o, "fire")
    # anamorphic flare: thin horizontal streak through the low sun at the right edge
    fl = k.emission("flare_m", (0.9, 0.95, 1.0), 14)
    s = k.plane("flare", 20, 0.05, (2, -0.5, 2.75), fl, rot=(90, 0, 0))
    s.visible_shadow = False
    k.tag(s, "flare")
    s2 = k.plane("flare2", 12, 0.02, (3, -0.6, 2.9), fl, rot=(90, 0, 0)); s2.visible_shadow = False; k.tag(s2, "flare")
    # comic speech bubble (white with black ink ring, red mantra glyph) breaking the top bar
    cam = (0.0, -8.0, 1.6)
    paper = A.paper_mat("bubble_paper", (0.97, 0.97, 0.95))
    ink = k.emission("bubble_ink", (0.0, 0.0, 0.0), 0.0)
    red = k.emission("glyph_red", (0.9, 0.05, 0.03), 3)
    b = k.disc("bubble", 0.8, (2.4, 0.5, 3.95), paper, rot=(90, 0, 0)); b.scale = (1.45, 1, 1)
    k.tag(b, "bubble")
    rim = k.disc("bubble_rim", 0.87, (2.4, 0.52, 3.95), ink, rot=(90, 0, 0)); rim.scale = (1.42, 1, 1.0)
    k.tag(rim, "bubble")
    tail = k.cyl("bubble_tail", 0.35, 1.0, (1.9, 0.51, 3.1), paper, seg=3, r2=0.0, rot=(90, 0, 200)); tail.scale = (0.7, 0.7, 0.7); k.tag(tail, "bubble")
    for j, (dx, dz, w, hh) in enumerate(((-0.6, 0.1, 0.18, 0.9), (-0.25, 0.35, 0.7, 0.14), (0.25, 0.0, 0.16, 0.85),
                                         (0.55, 0.3, 0.5, 0.14), (0.75, -0.2, 0.14, 0.6))):
        g = k.plane(f"glyph{j}", w * 0.7, hh * 0.7, (2.4 + dx * 0.7, 0.45, 3.95 + dz * 0.7), red, rot=(90, 0, 0)); k.tag(g, "bubble")
    k.camera(cam, (0.0, 4.0, 2.2), lens=32)
    k.post(bloom=0.7, bloom_threshold=0.9, posterize=6, ink=1.0, contrast=25, vignette=0.35, grain=0.04)
