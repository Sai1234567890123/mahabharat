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
    4: 'pass: monochrome midnight-cobalt megalithic walls and banded jambs, pierced by a blinding cyan-white doorway of light whose glow rims the inner jambs with a razor cyan edge',
    5: 'partial: a tiny black vow silhouette with raised blade stands in the lit doorway in the lower third under towering jambs, a strong solitary key-art read; the pointed arch crown is cut by the top edge and the faint ray cones only show as a soft cyan bloom',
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
    k.world_sky(zenith=(0.004, 0.01, 0.03), horizon=(0.012, 0.035, 0.09), ground=(0.004, 0.008, 0.022), strength=1.3)
    k.ground(c1=(0.012, 0.024, 0.055), c2=(0.025, 0.05, 0.10), scale=0.6)

    # huge weathered megalithic vault: twin jambs, pointed arch, massive flanking walls, a back wall with a narrow lit doorway
    vault_m = k.mat_noise("poster_vault_stone", (0.025, 0.05, 0.1), (0.07, 0.12, 0.22), scale=2.5, rough=0.72, bump=0.6)
    vault_parts = [
        k.pillar((-3.2, 12.0, 0.0), h=14.0, r=0.85, m=vault_m, bands=8, name="vault_jamb_L"),
        k.pillar((3.2, 12.0, 0.0), h=14.0, r=0.85, m=vault_m, bands=8, name="vault_jamb_R"),
        k.arch((-3.2, 12.0, 14.0), (3.2, 12.0, 14.0), 3.4, 1.1, vault_m, name="vault_arch", pointed=0.9),
        k.box("vault_wall_L", (16.0, 4.0, 26.0), (-12.0, 12.0, 13.0), vault_m),
        k.box("vault_wall_R", (16.0, 4.0, 26.0), (12.0, 12.0, 13.0), vault_m),
        k.box("vault_crown", (8.0, 4.0, 6.0), (0.0, 12.0, 22.0), vault_m),
        k.box("back_wall_L", (6.0, 1.0, 18.0), (-4.0, 17.0, 9.0), vault_m),
        k.box("back_wall_R", (6.0, 1.0, 18.0), (4.0, 17.0, 9.0), vault_m),
        k.box("back_wall_top", (2.2, 1.0, 12.0), (0.0, 17.0, 12.0), vault_m),
        k.box("poster_dais", (3.0, 2.4, 0.5), (0.0, 9.0, 0.25), vault_m),
        k.box("poster_step", (4.0, 3.0, 0.25), (0.0, 8.8, 0.125), vault_m),
    ]
    for o in vault_parts:
        k.tag(o, "vault")

    # tiny hero silhouette on the dais, blade raised in his vow
    sil = k.silhouette_mat("poster_hero_sil", (0.006, 0.012, 0.026))
    k.hero("arjuna", (0.0, 9.0, 0.5), face=0, pose_name="vow_raise", scale=1.12, silhouette=sil, tag_name="hero")
    k.tag(k.sword((-0.47, 8.9, 2.3), length=1.2, m=sil, rot=(-10, 16, 0), name="poster_blade"), "hero")

    # blinding cyan-white core: a narrow doorway of light in the back wall right behind him
    core = k.plane("poster_cyan_core", 2.0, 6.0, (0.0, 17.6, 3.0), k.emission("poster_core_em", (0.6, 0.97, 1.0), 9.0), rot=(90, 0, 0))
    core.visible_shadow = False
    k.tag(core, "rays")
    for o in a1.open_rays(k, (0.0, 17.4, 2.6), (0.0, 0.0, 1.2), n=12, length=14.0, spread=12.0, width=(0.3, 1.4),
                          color=(0.3, 0.85, 1.0), strength=0.3, seed=57, name="poster_rays"):
        k.tag(o, "rays")
    # razor rim light along the inner jambs + a cyan pool on the floor
    k.light("SPOT", (0.0, 16.9, 3.0), color=(0.35, 0.9, 1.0), energy=3.0e4, size=0.4, target=(0.0, 10.0, 3.0), spot=85, blend=0.15)
    jl = k.light("AREA", (0.0, 16.5, 12.0), color=(0.2, 0.7, 1.0), energy=4000, size=1.5, target=(0.0, 12.0, 14.0))
    jl.visible_camera = False
    # faint cobalt moon wash so the megalithic walls read as stone mass, not void
    wl = k.light("AREA", (0.0, 0.0, 14.0), color=(0.12, 0.25, 0.7), energy=6000, size=10.0, target=(0.0, 12.0, 8.0))
    wl.visible_camera = False

    # pulled-back low camera: the whole vault and its arch crown, hero small in the lower third
    k.camera((0.0, -4.0, 1.2), (0.0, 12.0, 7.6), lens=22)
    k.post(mist=(14, 50, (0.03, 0.12, 0.28), 0.4), bloom=0.9, bloom_threshold=0.9, vignette=0.45, contrast=14)
