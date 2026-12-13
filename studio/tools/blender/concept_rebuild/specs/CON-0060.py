"""CON-0060 Painted Multiplane Parallax Card Workflow: cost-effective 2.5D layered depth planes (dark FG ferns &
violet wildflowers -> lit MG hero in crisp diagonal sunbeam -> misty BG canopy layers). 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Painted Multiplane Parallax Card Workflow"
CHECKLIST = [
    dict(item="Dark foreground burgundy fern & violet wildflower silhouettes", src="lighting / assets", tags=["fg_foliage"], min=0.05, where="edges"),
    dict(item="Lit midground hero standing inside mossy clearing sunbeam", src="description", tags=["hero"], min=0.025, where="center"),
    dict(item="Crisp diagonal golden sunbeam cutting dark mossy forest shadows", src="lighting", tags=["sunbeam"], min=0.07),
    dict(item="Misty layered background painted canopy depth planes", src="description / assets", tags=["bg_layers"], min=0.14),
    dict(item="Wide-medium multiplane parallax camera", src="camera", cam=dict(lens_min=24, lens_max=40)),
    dict(item="Storybook multiplane depth separation & burgundy/violet/gold palette", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: clear three-plane depth (fern cards framing the edges, a lit hero on a mossy clearing in a crisp diagonal gold beam, dark misty trunks and canopy behind); the foreground ferns glow too bright a crimson instead of dark burgundy silhouettes, violet flowers barely show, and the backdrop is near-black rather than a misty painted gradient",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.14, 0.06), horizon=(0.45, 0.54, 0.18), ground=(0.04, 0.06, 0.03), strength=0.85)
    k.ground(c1=(0.06, 0.09, 0.035), c2=(0.14, 0.19, 0.07), scale=0.5)

    # Layer 1 (FG): Dark burgundy fern cards & violet wildflowers flanking edges
    fg_burg = k.emission("mp_burg_fern", (0.1, 0.012, 0.035), 0.6)
    fg_viol = k.mat("mp_violet_flower", (0.56, 0.18, 0.78), rough=0.65, emit=(0.35, 0.10, 0.50), emit_strength=0.6)
    k.tag(k.fern_card((-1.35, -2.9, -0.2), size=3.0, m=fg_burg, rot=(0, 0, -12), seed=60, name="mp_fern_L"), "fg_foliage")
    k.tag(k.fern_card((1.35, -2.8, -0.2), size=2.9, m=fg_burg, rot=(0, 0, 12), seed=61, name="mp_fern_R"), "fg_foliage")
    rnd = random.Random(60)
    for i in range(12):
        fx = rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.6)
        k.tag(k.sphere(f"violet_fl{i}", rnd.uniform(0.08, 0.14), (fx, -2.6 + rnd.uniform(-0.3, 0.4), rnd.uniform(0.55, 1.0)),
                       fg_viol, seg=8), "fg_foliage")

    # Layer 2 (MG): Hero & mossy grove stone bathed in crisp diagonal sunbeam
    moss_m = k.mat_noise("mp_moss_rock", (0.14, 0.22, 0.08), (0.30, 0.40, 0.12), scale=3.0, rough=0.85, bump=0.5)
    k.tag(k.sphere("mg_moss_mound", 1.4, (0.9, 4.4, 0.2), moss_m, seg=14, scale=(1.3, 1.0, 0.85)), "bg_layers")
    k.hero("arjuna", (-0.1, 1.5, 0.0), face=-18, pose_name="stand", tag_name="hero")

    for o in a1.open_rays(k, (6.0, 6.5, 9.0), (-1.6, 4.6, 0.0), n=8, length=12.5, spread=5.0, width=(0.15, 0.42),
                          color=(0.98, 0.94, 0.38), strength=0.9, seed=60, name="mp_beam"):
        k.tag(o, "sunbeam")

    # Layer 3 (BG): painted 2.5D depth layers: flat-shaded tree silhouettes that lighten into green-gold mist with
    # distance, in front of a glowing misty backdrop card (was dark rectangles over a black void)
    for i, (y, col, xs) in enumerate(((10.5, (0.05, 0.09, 0.04), (-6.5, 6.8)), (17.0, (0.12, 0.18, 0.08), (-9.0, -3.0, 4.5, 10.0)),
                                      (26.0, (0.24, 0.31, 0.13), (-13.0, -6.0, 1.5, 8.0, 14.0)))):
        lm = k.emission(f"bg_layer_m{i}", col, 1.0)
        for j, x in enumerate(xs):
            t, c = k.tree((x, y + rnd.uniform(-1, 1), 0.0), h=rnd.uniform(9, 12), trunk_r=0.7 - i * 0.1, canopy_r=rnd.uniform(4.5, 6.5),
                          bark=lm, leaf=lm, seed=70 + i * 10 + j, roots=8, name=f"bg_tree{i}_{j}")
            k.tag(t, "bg_layers"); k.tag(c, "bg_layers")
    k.plane("bg_mist_card", 90, 30, (0.0, 34.0, 10.0), k.emission("bg_mist_m", (0.38, 0.45, 0.2), 1.0), rot=(90, 0, 0))
    tr, ca = k.tree((0.4, 11.5, 0.0), h=10.5, trunk_r=1.1, canopy_r=8.5, bark=moss_m, leaf=k.mat("mp_leaf", (0.12, 0.22, 0.06), 0.85),
                    seed=60, roots=18, name="mp_banyan")
    k.tag(tr, "bg_layers"); k.tag(ca, "bg_layers")

    k.light("SPOT", (4.0, -1.5, 8.0), color=(1.0, 0.94, 0.45), energy=8000, size=0.6, target=(-0.1, 1.5, 0.9), spot=30)
    k.camera((0.0, -4.6, 1.3), (0.0, 5.5, 1.8), lens=32)
    k.post(mist=(8, 36, (0.42, 0.5, 0.2), 0.45), bloom=0.7, bloom_threshold=0.85, kuwahara=5, vignette=0.35, saturation=1.1)
