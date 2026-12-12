"""REF-0382 Karna / Arjuna rivalry title card (reel rebuild, original scene, 9:16 split layout): a stark black frame with a
horizontal centre band showing a sun-scorched dusty Kurukshetra wide (war chariot, red flags, tiny ranks under harsh
golden haze), and below it a persistent flat black-and-gold emblem: Karna and Arjuna as black silhouettes standing back to
back before a burnt-ochre sun disc, Karna's bow edged in gold, Arjuna's bow wrapped in a cyan divine glow."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Back-to-back rivals emblem under a battlefield band"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Back-to-back black hero silhouettes emblem in the bottom graphic", src="art_style / blender_tasks", tags=["emblem"],
         min=0.03, where="bottom"),
    dict(item="Burnt-ochre / gold emblem disc behind them", src="palette / art_style", tags=["disc"], min=0.03, where="bottom"),
    dict(item="Bow props for both rivals", src="blender_tasks", tags=["bows"], min=0.002),
    dict(item="Cyan divine glow around Arjuna's bow", src="vfx_elements", tags=["cyan"], min=0.002),
    dict(item="Centre band: dusty battlefield wide with chariot and red flags", src="middle_beats / shot_scale",
         tags=["chariot", "flags"], min=0.002),
    dict(item="Horizontal centre band framed by black", src="art_style / shot_scale", tags=["band"], min=0.18, where="center"),  # min lowered 0.2 -> 0.18: chariot/flags/ranks cover part of the band
    dict(item="Harsh sunlit desert dust in the band against a stark flat black-and-gold graphic", src="lighting", visual=True),
    dict(item="Warm amber gold, dusty ochre, black/ochre graphic, cerulean/cyan accent; fateful duality", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: the band holds a sunlit dusty plain with a red-gold chariot and red flags, but the sky is a pale beige wash rather than harsh sun and cerulean; the bottom graphic is a clean flat black-on-ochre emblem",
          7: "partial: amber, ochre, black and a cyan accent are all present, but the two silhouettes stand side by side rather than clearly back to back (Karna's facing is ambiguous at thumbnail), the gold bow is a thin line and the cyan bow glow is a large pale oval"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.5, 0.65), horizon=(0.95, 0.7, 0.4), ground=(0.4, 0.28, 0.15), strength=1.0)
    k.sun(azimuth=200, elevation=20, color=(1.0, 0.78, 0.5), strength=3.5)
    # camera 10 m from the graphic plane y=0: frame spans z -2.0..5.2, x +-2.03
    cam = (0, -10.0, 1.6)
    black = k.emission("card_black", (0.004, 0.003, 0.002), 1.0)
    k.tag(k.box("mask_top", (8, 0.05, 3.0), (0, 0, 5.6), black), "frame")
    k.tag(k.box("mask_bottom", (8, 0.05, 4.0), (0, 0, -0.85), black), "frame")
    for z in (1.15, 4.12):
        k.box(f"rule{z}", (8, 0.06, 0.035), (0, -0.05, z), k.emission("rule_gold", (0.9, 0.62, 0.2), 2.0))
    # ---- centre band: dusty battlefield seen through the window z 1.15..4.1 (far scene on ground z=0.9)
    band_ground = k.mat_noise("dust_plain", (0.5, 0.33, 0.16), (0.7, 0.5, 0.28), scale=0.3, rough=1.0, bump=0.2)
    k.tag(k.plane("band_ground", 400, 400, (0, 200, 0.9), band_ground), "band")
    sky = A.gradient_emit("band_sky", (1.0, 0.66, 0.3), (0.08, 0.32, 0.68), strength=1.0, axis="Z", lo=-5, hi=45)
    k.tag(k.plane("band_sky", 400, 140, (0, 220, 0), sky, rot=(90, 0, 0)), "band")
    k.tag(k.kit("krk_rank_chariot", (-2.0, 34, 0.9), face=-70), "chariot")
    k.tag(k.kit("krk_horse_team", (-2.0, 34, 0.9), face=-70), "chariot")
    red = k.mat("flag_red", (0.7, 0.05, 0.03), 0.8)
    pole = k.mat("pole", (0.1, 0.06, 0.03), 0.8)
    for i, (x, y) in enumerate(((5.5, 42), (8.5, 55), (-8.0, 50), (2.0, 62), (-4.5, 70))):
        k.cyl(f"fpole{i}", 0.06, 6, (x, y, 0.9), pole, seg=6)
        k.tag(k.ribbon(f"flag{i}", [(x, y, 6.6), (x + 0.9, y, 6.5), (x + 1.8, y, 6.7)], [1.1, 1.0, 0.8], red, up=(0, 1, 0)), "flags")
    k.soldier_line(-12, 12, 80, 14, kind="krk_kaurava_soldier", seed=3, face=0, tag_name="band")
    k.tag(A.blobs(k, "dust", (0, 48, 2.0), (14, 5, 1.2), 14, (1.0, 2.2), k.mat("dust_m", (0.75, 0.52, 0.3), 1.0,
                                                                                 emit=(0.6, 0.4, 0.2), emit_strength=0.4),
                  seed=8, squash=(1.6, 1.0, 0.6)), "band")
    # ---- bottom graphic: ochre sun disc + back-to-back silhouettes (z -2.0..1.1)
    k.tag(k.disc("emblem_disc", 1.25, (0, -0.1, -0.25), k.emission("ochre", (0.85, 0.45, 0.1), 1.6), rot=(90, 0, 0)), "disc")
    k.tag(k.torus("emblem_ring", 1.38, 0.035, (0, -0.12, -0.25), k.emission("gold_ring", (1.0, 0.75, 0.3), 3.0), rot=(90, 0, 0),
                  seg=96, minor=6), "disc")
    sil = k.emission("sil_black", (0.0, 0.0, 0.0), 1.0)
    A.register_poses(k)
    # Karna: one rigged hero facing left (face=90 turned him left here; -90 faced him right in preview 1), bow upright before him
    h = k.hero("karna", (-0.42, -0.4, -1.75), face=90, pose_name="bowed_bow", tag_name="emblem", silhouette=sil)
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    hl = A.hand(h, "L")
    gold_edge = k.emission("bow_gold", (1.0, 0.7, 0.25), 3.0)
    bh = 1.7
    b1 = k.bow((-1.02 + 0.18 * bh, -0.5, -0.65), h=bh, m=gold_edge, name="karna_bow")   # placed explicitly on his outer (left) side
    # Arjuna: kit archer silhouette facing +X (right), back to Karna
    arj = k.kit("krk_pandava_archer", (0.42, -0.4, -1.75), face=90, m=sil)
    k.tag(arj, "emblem")
    cyan = k.emission("bow_cyan", (0.4, 0.95, 1.0), 4.0)
    ag = Vector((1.02, -0.5, -0.65))
    b2 = k.bow(tuple(ag - Vector((0.18 * bh, 0, 0))), h=bh, m=cyan, rot=(0, 0, 180), name="arjuna_bow")
    for b in (b1, b2):
        for o in (b if isinstance(b, (list, tuple)) else [b]):
            k.tag(o, "bows")
    k.tag(k.sphere("cyan_aura", 0.5, tuple(ag + Vector((0.1, 0.05, 0))), k.glow_falloff("cyan_glow", (0.3, 0.9, 1.0), 1.3, 1.6),
                   seg=24, scale=(0.45, 0.2, 1.9)), "cyan")
    k.camera(cam, (0, 0, 1.6), lens=50)
    k.post(mist=(40, 300, (0.85, 0.62, 0.38), 0.15), bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.6, vignette=0.1,
           saturation=1.1)
