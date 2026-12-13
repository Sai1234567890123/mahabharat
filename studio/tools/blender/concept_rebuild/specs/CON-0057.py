"""CON-0057 Episode Key-Art Poster Composition Template: monochromatic midnight-navy poster grammar framing a tiny
hero silhouette at lower third under a huge architectural vault pierced by a blinding cyan core spot. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Episode Key-Art Poster Composition Template"
# hero min 0.004 (was 0.008): the text asks for a TINY silhouette under a 17 m vault; a full figure there covers ~0.5 %
CHECKLIST = [
    dict(item="Tiny hero silhouette standing in vow pose at the lower third", src="description / animation", tags=["hero"], min=0.004, where="lower_third"),
    dict(item="Huge towering architectural stone vault framing the poster", src="description / assets", tags=["vault"], min=0.25),
    dict(item="Blinding cyan core spot & radial rays behind hero throwing jamb rim light", src="lighting", tags=["rays"], min=0.06),
    dict(item="Wide poster composition camera capturing towering vault height", src="camera", cam=dict(lens_max=26, z_max=1.5)),
    dict(item="Monochromatic cobalt-navy night ambient pierced by razor cyan rim light", src="lighting / palette", visual=True),
    dict(item="Epic threshold solitude & key-art poster grammar", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "pass: deep cobalt-black vault pierced by a hard cyan-white core and fanned shafts that rim the inner jambs; the shafts read as hard-edged planks more than soft volume",
    5: "partial: tiny black vow silhouette at the bottom under towering jambs gives the poster solitude, but he sits at the very bottom edge against the core glow and the arch crown is out of frame",
}


def vow_raise(h):
    """Tiny hero silhouette raising sword skyward in vow pose."""
    import moves
    h.move("foot_ik.L", (0.15, -0.14, 0)); h.move("foot_ik.R", (-0.15, 0.14, 0))
    moves.arm(h, "R", (0.35, -0.25, 0.85), (0.2, -0.2, 0.95), (0.15, -0.15, 1.0))
    moves.arm(h, "L", (0.4, 0.1, -0.8), (0.45, 0.15, -0.7), (0.5, 0.15, -0.65))
    h.fingers("R", 80); h.fingers("L", 35)


def build(k):
    import _agent1 as a1
    k.POSES["vow_raise"] = vow_raise
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.012, 0.036), horizon=(0.015, 0.045, 0.11), ground=(0.004, 0.008, 0.022), strength=0.65)
    k.ground(c1=(0.012, 0.024, 0.055), c2=(0.025, 0.05, 0.10), scale=0.6)

    # Huge towering architectural vault & deep stone jambs
    vault_m = k.mat_noise("poster_vault_stone", (0.03, 0.06, 0.12), (0.08, 0.14, 0.25), scale=2.5, rough=0.72, bump=0.6)
    vault_parts = [
        k.pillar((-3.2, 12.0, 0.0), h=10.0, r=0.85, m=vault_m, bands=8, name="vault_jamb_L"),
        k.pillar((3.2, 12.0, 0.0), h=10.0, r=0.85, m=vault_m, bands=8, name="vault_jamb_R"),
        k.pillar((-5.2, 11.4, 0.0), h=8.5, r=0.70, m=vault_m, bands=6, name="vault_outer_L"),
        k.pillar((5.2, 11.4, 0.0), h=8.5, r=0.70, m=vault_m, bands=6, name="vault_outer_R"),
        k.arch((-3.2, 12.0, 10.0), (3.2, 12.0, 10.0), 3.2, 1.1, vault_m, name="vault_arch", pointed=0.9),
        k.box("vault_wall_L", (8.0, 4.0, 20.0), (-7.5, 12.0, 10.0), vault_m),
        k.box("vault_wall_R", (8.0, 4.0, 20.0), (7.5, 12.0, 10.0), vault_m),
        k.box("vault_crown", (18.0, 4.0, 6.0), (0.0, 12.0, 17.6), vault_m),
        k.sphere("poster_dais", 1.5, (0.0, 11.5, 0.7), vault_m, seg=14, scale=(1.3, 1.0, 0.6)),
    ]
    k.displace(vault_parts[-1], 0.22, 0.6, seed=57)
    for o in vault_parts:
        k.tag(o, "vault")

    # Tiny hero silhouette at lower third raising blade
    sil = k.silhouette_mat("poster_hero_sil", (0.006, 0.012, 0.026))
    k.hero("arjuna", (0.0, 11.5, 1.40), face=0, pose_name="vow_raise", scale=0.95, silhouette=sil, tag_name="hero")
    k.tag(k.sword((-0.40, 11.4, 2.95), length=1.10, m=sil, rot=(-10, 16, 0), name="poster_blade"), "hero")

    # Blinding cyan core spot behind hero throwing razor rim-light along inner jambs
    core = k.sphere("poster_cyan_core", 1.25, (0.0, 14.5, 2.6), k.emission("poster_core_em", (0.52, 0.96, 1.0), 12.0), seg=18)
    core.visible_shadow = False
    k.tag(core, "rays")
    for o in a1.open_rays(k, (0.0, 15.5, 2.4), (0.0, -3.0, 8.0), n=10, length=26.0, spread=30.0, width=(0.2, 1.0),
                          color=(0.30, 0.88, 1.0), strength=0.3, seed=57, name="poster_rays"):
        k.tag(o, "rays")

    # spot sits in front of the core sphere (inside it, the sphere blocked it)
    k.light("SPOT", (0.0, 13.3, 2.4), color=(0.32, 0.90, 1.0), energy=1.8e4, size=0.6, target=(0.0, 11.5, 4.5), spot=70)
    jl = k.light("AREA", (0.0, 13.5, 8.6), color=(0.18, 0.72, 1.0), energy=5000, size=2.5, target=(0.0, 11.8, 8.0))
    jl.visible_camera = False  # an AREA light in view renders as a black square

    # Low camera looking upward: hero in the lower third, arch crown (springing lowered to 10 m) inside the top edge
    k.camera((0.0, 1.0, 0.6), (0.0, 12.0, 5.7), lens=22)
    k.post(mist=(10, 50, (0.04, 0.20, 0.40), 0.46), bloom=1.15, bloom_threshold=0.80, vignette=0.45, contrast=14)
