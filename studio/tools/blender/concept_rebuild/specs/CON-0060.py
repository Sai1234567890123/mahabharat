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
    5: 'pass: clear storybook multiplane depth: dark burgundy-black fern silhouettes and violet wildflowers framing the lower corners, Arjuna lit on a mossy clearing beside a crisp diagonal gold shaft, and three receding misty sage-green tree layers behind; minor: the ferns read nearly black rather than burgundy and posterize leaves the shaft a muted gold',
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.18, 0.08), horizon=(0.62, 0.66, 0.32), ground=(0.04, 0.06, 0.03), strength=1.0)
    k.ground(c1=(0.06, 0.09, 0.035), c2=(0.14, 0.19, 0.07), scale=0.5)

    # Layer 1 (FG): Dark burgundy fern cards & violet wildflowers flanking edges
    fg_burg = k.emission("mp_burg_fern", (0.11, 0.012, 0.035), 0.8)
    fg_viol = k.emission("mp_violet_flower", (0.42, 0.14, 0.72), 1.3)
    k.tag(k.fern_card((-1.35, -2.9, -0.2), size=3.0, m=fg_burg, rot=(0, 0, -12), seed=60, name="mp_fern_L"), "fg_foliage")
    k.tag(k.fern_card((1.35, -2.8, -0.2), size=2.9, m=fg_burg, rot=(0, 0, 12), seed=61, name="mp_fern_R"), "fg_foliage")
    rnd = random.Random(60)
    stalk_m = k.emission("mp_stalk", (0.05, 0.01, 0.03), 1.0)
    for i in range(26):
        fx = rnd.choice((-1, 1)) * rnd.uniform(0.75, 1.4)
        fz = rnd.uniform(0.68, 1.05)
        fy = -2.0 + rnd.uniform(-0.2, 0.3)
        k.tag(k.cyl(f"violet_stalk{i}", 0.008, fz, (fx, fy, 0.0), stalk_m, seg=6), "fg_foliage")
        k.tag(k.sphere(f"violet_fl{i}", rnd.uniform(0.05, 0.09), (fx, fy, fz), fg_viol, seg=10, scale=(1.0, 0.5, 0.8)), "fg_foliage")

    # Layer 2 (MG): Hero & mossy grove stone bathed in crisp diagonal sunbeam
    moss_m = k.mat_noise("mp_moss_rock", (0.14, 0.22, 0.08), (0.30, 0.40, 0.12), scale=3.0, rough=0.85, bump=0.5)
    k.tag(k.sphere("mg_moss_mound", 1.4, (0.9, 4.4, 0.2), moss_m, seg=14, scale=(1.3, 1.0, 0.85)), "bg_layers")
    k.hero("arjuna", (-0.1, 1.5, 0.0), face=-18, pose_name="stand", tag_name="hero")

    for o in a1.open_rays(k, (6.0, 6.5, 9.0), (-1.6, 4.6, 0.0), n=8, length=30.0, spread=4.0, width=(0.15, 0.42),
                          color=(1.0, 0.7, 0.15), strength=0.5, seed=60, name="mp_beam"):
        k.tag(o, "sunbeam")

    # Layer 3 (BG): 2.5D layered painted canopy & misty forest silhouette planes in depth
    # receding painted silhouette layers: each row of trees a flat, paler, mistier tone (multiplane cards)
    for i, (y, col, st) in enumerate(((9.0, (0.05, 0.09, 0.035), 1.0), (15.0, (0.16, 0.24, 0.1), 1.0), (23.0, (0.38, 0.46, 0.22), 1.0))):
        lm = k.emission(f"bg_layer_m{i}", col, st)
        for j, tx in enumerate((-9.0, -4.5, 4.8, 9.5)):
            t3, c3 = k.tree((tx + i * 1.3, y, 0.0), h=9 + 2 * i, trunk_r=0.5 + 0.2 * i, canopy_r=4.5 + i, bark=lm, leaf=lm,
                            seed=600 + 10 * i + j, roots=4, name=f"bg_t{i}_{j}")
            k.tag(t3, "bg_layers"); k.tag(c3, "bg_layers")
    tr, ca = k.tree((0.4, 11.5, 0.0), h=10.5, trunk_r=1.1, canopy_r=8.5, bark=moss_m, leaf=k.mat("mp_leaf", (0.16, 0.28, 0.08), 0.85),
                    seed=60, roots=18, name="mp_banyan")
    k.tag(tr, "bg_layers"); k.tag(ca, "bg_layers")

    k.light("SPOT", (4.0, -1.5, 8.0), color=(1.0, 0.94, 0.45), energy=8000, size=0.6, target=(-0.1, 1.5, 0.9), spot=30)
    k.camera((0.0, -4.6, 1.3), (0.0, 5.5, 1.8), lens=32)
    k.post(mist=(8, 36, (0.50, 0.58, 0.22), 0.52), bloom=0.75, bloom_threshold=0.85, posterize=10, ink=0.85, vignette=0.35)
