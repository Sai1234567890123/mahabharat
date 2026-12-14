"""CON-0379 2D anime pre-vis animatic duel (Ashwatthama / Shakuni psychological arena): rough black ink linework
with pale ice-blue shadow fills across a white-paper 'BG-ARENA' perspective grid, spinning foreground card, pink
energy tether, and crimson impact splatter slash."""
import math
import random

TITLE = "2D anime pre-vis duel: ice-blue ink fighters, BG-ARENA grid & crimson slash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two stylized ink-and-ice-blue combatants trading blows", src="description / palette", tags=["duelists"], min=0.04),
    dict(item="Perspective BG-ARENA floor and ceiling layout grid", src="description / art style", tags=["arena_grid"], min=0.22),
    dict(item="Spinning foreground talisman/card prop", src="vfx / description", tags=["card_prop"], min=0.01),
    dict(item="Pink energy tether connecting across the arena", src="vfx / palette", tags=["tether_fx"], min=0.004),
    dict(item="Crimson impact splatter slash and timing bursts", src="vfx / palette", tags=["impact_slash"], min=0.01),
    dict(item="Eye-level wide arena perspective tracking angle", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-6, pitch_max=8)),
    dict(item="Clean paper grey-white tone with black ink lines, pale ice-blue fills, and lavender/magenta accents", src="palette", visual=True),
]
VISUAL = {6: "pass: paper grey-white floor and lavender-grey wall with black ink grid, pale ice-blue hero and dark ink foe, magenta tether and card symbol; crimson slash reads more pink-red than deep crimson, and the ceiling grid bands into noisy ink streaks"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.52, 0.50, 0.62), horizon=(0.72, 0.70, 0.80), ground=(0.56, 0.56, 0.60), strength=1.05)

    # Perspective BG-ARENA floor & ceiling layout grid (light lavender-grey <0.85 lum for sanity pass)
    paper_g = k.mat("anim_paper", (0.58, 0.58, 0.64), rough=0.9, spec=0.05)
    grid_ink = k.emission("bg_grid_ink", (0.06, 0.06, 0.10), 0.2)
    grid_lav = k.emission("bg_grid_lav", (0.45, 0.36, 0.65), 0.5)
    fl = k.plane("bg_arena_fl", 60.0, 60.0, (0.0, 8.0, 0.0), paper_g)
    k.tag(fl, "arena_grid")
    for gi in range(-10, 11):
        lx = k.box(f"ag_x{gi}", (28.0, 0.03, 0.01), (0.0, 3.0 + gi * 1.4, 0.005), grid_ink)
        ly = k.box(f"ag_y{gi}", (0.03, 28.0, 0.01), (gi * 1.4, 3.0, 0.005), grid_ink)
        cx = k.box(f"cg_x{gi}", (28.0, 0.03, 0.01), (0.0, 4.0 + gi * 1.8, 5.2), grid_lav)
        for o in (lx, ly, cx):
            o.visible_shadow = False
            k.tag(o, "arena_grid")

    # Ink-and-ice-blue stylized anime combatants
    ice_blue = k.mat("ice_fill", (0.58, 0.74, 0.88), rough=0.75)
    ink_dark = k.mat("ink_tone", (0.14, 0.16, 0.22), rough=0.8)
    ar = k.hero("karna", (-1.1, 2.2, 0.0), -65, "sword_draw", tag_name="duelists", silhouette=ice_blue)
    A.slim(ar, 1)
    foe = k.kit("krk_kaurava_soldier_b", (1.2, 2.8, 0.0), 110, scale=1.04, m=ink_dark)
    k.tag(foe, "duelists")

    # Spinning foreground talisman/dice card
    card_w = k.emission("card_face", (0.94, 0.94, 0.98), 1.4)
    card_b = k.emission("card_edge", (0.05, 0.05, 0.08), 0.0)
    card = k.join([
        k.box("card_rim", (0.38, 0.02, 0.56), (0.0, 0.0, 0.0), card_b),
        k.box("card_in", (0.32, 0.025, 0.50), (0.0, 0.0, 0.0), card_w),
        k.box("card_sym", (0.14, 0.03, 0.14), (0.0, 0.0, 0.0), k.emission("c_mag", (0.92, 0.12, 0.45), 3.0), rot=(0, 45, 0)),
    ], "spinning_card")
    card.location = (-1.25, -0.4, 1.25)
    card.rotation_euler = (math.radians(22), math.radians(-28), math.radians(18))
    card.visible_shadow = False
    k.tag(card, "card_prop")

    # Pink energy tether & crimson impact splatter slash
    pink_em = k.emission("pink_tether", (0.98, 0.28, 0.72), 2.5)
    teth = A.beam(k, "tether_beam", (-0.8, 2.0, 1.45), (1.0, 2.7, 1.55), 0.06, 0.05, pink_em, seg=10)
    k.tag(teth, "tether_fx")

    crim = k.emission("crimson_slash", (0.98, 0.08, 0.18), 2.5)
    slash = k.smear((0.1, 2.4, 1.5), 1.35, -30, 145, width=0.3, color=(0.98, 0.08, 0.18), strength=2.5, plane_rot=(72, 18, 0), name="imp_slash")
    k.tag(slash, "impact_slash")
    rnd = random.Random(79)
    for si in range(8):
        ang = 2 * math.pi * si / 8 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(0.6, 1.2)
        sp = k.ribbon(f"splat{si}", [(0.1, 2.4, 1.5), (0.1 + math.cos(ang) * L, 2.4 + math.sin(ang) * 0.3, 1.5 + math.sin(ang) * L)],
                      [0.14, 0.01], crim, up=(0, 1, 0))
        sp.visible_shadow = False
        k.tag(sp, "impact_slash")

    k.light("AREA", (-3.0, -3.5, 6.0), (0.95, 0.96, 1.0), 1200, 5.0, target=(0.0, 2.4, 1.2))
    k.camera((-0.3, -2.6, 1.5), (0.1, 3.0, 1.45), lens=28)
    k.post(posterize=6, ink=1.0, contrast=12, saturation=1.1, vignette=0.1)
