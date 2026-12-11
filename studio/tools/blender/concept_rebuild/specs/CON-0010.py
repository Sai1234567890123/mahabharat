"""CON-0010 Moonlit Palace Hall Ambush (Hastinapur, SabhaCast). Anime cel look of REF-0004: the corridor fight with
tall blue-lit arched windows, one warm wall lamp and cloaked sentries vs an acrobat dropping in with a blade arc.
Note: REF-0004 is a 16:9 reel but similarity.sheet_cells assumes 9:16 cells, so TARGET_CELL indexes the 3x10 tall grid
(1, 2) = the column holding the window-hall frames (real 16:9 cell row 4, col 2)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Moonlit Palace Hall Ambush"
TARGET_CELL = (1, 2)
CHECKLIST = [
    dict(item="Stone arch hall with tall moonlit arched windows", src="description / assets", tags=["hall"], min=0.25),
    dict(item="Four armed sentries drawing swords", src="description / assets", tags=["sentries"], min=0.06),
    dict(item="Agile intruder dropping from the high arches", src="description / animation", tags=["intruder"], min=0.01,
         where="top"),
    dict(item="Warm wall diyas making orange lamp pools", src="description / lighting", tags=["diyas"], min=0.002),
    dict(item="Smear blade arc + billowing ribbon", src="animation / vfx", tags=["smear"], min=0.005),
    dict(item="Low wide 24 mm symmetrical hall", src="camera", cam=dict(lens_max=26, z_max=1.4)),
    dict(item="Cool indigo moonbeams vs warm orange lamp pools", src="lighting", visual=True),
    dict(item="Anime cel-shading with heavy bloom, tense nocturnal ambush", src="style / vfx", visual=True),
]
VISUAL = {6: "partial: blue moonlit windows vs two warm diya pools read; posterize bands the lamp falloff on the wall "
               "into orange/red/green rings, and the moonlight does not pool on the floor",
          7: "partial: cel posterize + ink + bloom read as anime; but only two sentries read clearly (the other two hide "
             "behind them, their swords float), and the intruder is small and lost in the smear (auto fail)"}


def build(k):
    import math
    import _agent2 as B
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.03), horizon=(0.02, 0.03, 0.07), ground=(0.01, 0.01, 0.02), strength=0.5)
    stone = k.mat_noise("hall_stone", (0.05, 0.045, 0.06), (0.09, 0.075, 0.08), scale=2.0, rough=0.8, bump=0.3)
    floor = k.mat("hall_floor", (0.03, 0.03, 0.045), rough=0.55, spec=0.4)
    k.box("floor", (40, 30, 0.2), (0, 2, -0.1), floor)
    moon = k.emission("moon_glass", (0.15, 0.4, 1.0), 2.5)
    frame = k.mat("mullion", (0.02, 0.02, 0.035), rough=0.7)
    hall = [k.box("back_wall", (40, 0.6, 14), (0, 5, 7), stone)]
    wins = []
    for i, x in enumerate((-9, -3, 3, 9)):
        # window: lit rectangle + semicircular head, dark mullions in front
        wins.append(k.box(f"win{i}", (3.0, 0.1, 4.2), (x, 4.65, 3.9), moon))
        wins.append(k.cyl(f"winhead{i}", 1.5, 0.1, (x, 4.6, 6.0), moon, rot=(90, 0, 0), seg=24))
        for dx in (-0.75, 0, 0.75):
            hall.append(k.box(f"mv{i}{dx}", (0.12, 0.12, 5.6), (x + dx, 4.5, 4.5), frame))
        for z in (3.0, 4.6, 6.0):
            hall.append(k.box(f"mh{i}{z}", (3.0, 0.12, 0.12), (x, 4.5, z), frame))
        hall.append(k.box(f"sill{i}", (3.6, 0.6, 0.3), (x, 4.4, 1.7), stone))
    for x in (-12, -6, 0, 6, 12):
        hall.append(k.pillar((x, 4.0, 0), h=9.0, r=0.45, m=stone, name=f"col{x}"))
    for i, x in enumerate((-12, -6, 0, 6)):
        hall.append(k.arch((x, 4.0, 10.6), (x + 6, 4.0, 10.6), 1.8, 0.6, stone, name=f"arch{i}", pointed=1.0))
    for o in hall + wins:
        k.tag(o, "hall")
    # moonbeams through the windows onto the floor
    for i, x in enumerate((-9, -3, 3, 9)):
        k.light("AREA", (x, 4.2, 4.2), color=(0.35, 0.5, 1.0), energy=250, size=3.0, target=(x * 0.8, -3, 0))
    # warm wall diyas on the pillars
    diyas = []
    for x in (-6, 6):
        diyas.append(k.box(f"bracket{x}", (0.4, 0.5, 0.15), (x, 3.4, 5.0), frame))
        f = k.sphere(f"diya{x}", 0.3, (x, 3.3, 5.3), k.glow_falloff("diya_flame", (1.0, 0.55, 0.15), 60, 1.2), seg=12,
                     scale=(1, 1, 1.8))
        f.visible_shadow = False
        diyas.append(f)
        k.light("POINT", (x, 3.0, 5.4), color=(1.0, 0.5, 0.15), energy=400, size=0.2)
    for o in diyas:
        k.tag(o, "diyas")
    # four sentries drawing swords (kit soldiers: RAM limits rigged heroes), cloaked dark
    cloak = k.silhouette_mat("sentry_sil", (0.05, 0.035, 0.03))
    steel = k.mat("steel", (0.85, 0.9, 1.0), rough=0.15, metal=1.0, emit=(0.6, 0.8, 1.0), emit_strength=3)
    k.soldier_line(-4.6, -1.8, -5.6, 2, kind="krk_kaurava_soldier", m=cloak, face=35, jitter=0.2, scale=1.1,
                   tag_name="sentries")
    k.soldier_line(1.8, 4.6, -5.6, 2, kind="krk_kaurava_soldier_b", m=cloak, face=-35, jitter=0.2, scale=1.1,
                   tag_name="sentries")
    for x in (-5.0, -2.2, 2.2, 5.0):
        k.tag(k.sword((x, -5.9, 1.3), 1.0, steel, rot=(0, 40 * (1 if x > 0 else -1), 0), name=f"sw{x}"), "sentries")
    # intruder dropping from the arches: pale-lit acrobat, head down-ish, cyan smear + ribbon
    pale = k.mat("intruder_m", (0.75, 0.8, 0.95), rough=0.5, emit=(0.4, 0.55, 1.0), emit_strength=0.6)
    h3 = k.hero("arjuna", (0.6, -2.5, 3.4), face=0, pose_name="levitate", scale=1.0, tag_name="intruder", silhouette=pale)
    h3.rig.rotation_euler = (math.radians(-30), math.radians(25), 0)
    s3, _, _ = B.hold_sword(h3, "R", 1.0, steel, name="sw3")
    k.tag(s3, "intruder")
    sm = k.smear((0.8, -2.7, 4.3), 1.6, -40, 220, width=0.35, color=(0.45, 0.85, 1.0), strength=12, plane_rot=(90, 0, 15),
                 name="smear")
    k.tag(sm, "smear")
    rib = B.bezier((0.4, -2.4, 4.9), (-1.0, -2.2, 6.2), (-2.6, -2.0, 5.6), n=24)
    r = k.ribbon("uttariya", rib, [0.25 * (1 - i / 24) + 0.03 for i in range(25)], k.emission("rib_m", (0.85, 0.9, 1.0), 2.5),
                 up=(0, 1, 0))
    k.tag(r, "smear")
    k.light("SPOT", (3, -4, 8), color=(0.6, 0.75, 1.0), energy=1500, size=0.5, target=(0.6, -2.5, 4.2), spot=25)
    k.camera((0, -10.5, 1.0), (0, 2, 3.6), lens=24)
    k.post(bloom=0.9, bloom_threshold=0.8, posterize=12, ink=0.9, vignette=0.35, saturation=1.15, contrast=10)
