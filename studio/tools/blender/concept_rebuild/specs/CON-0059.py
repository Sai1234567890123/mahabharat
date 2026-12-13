"""CON-0059 Glowing Messenger Sprite in Mist: medium 35 mm low clearing shot as a tiny luminescent golden firefly orb
hovers above young Krishna's outstretched palm inside dark mossy foliage. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Glowing Messenger Sprite in Mist"
CHECKLIST = [
    dict(item="Hero with outstretched palm in low clearing shot", src="description / assets", tags=["hero"], min=0.07, where="center"),
    dict(item="Luminescent golden messenger sprite hovering above palm", src="description / vfx", tags=["sprite"], min=0.004),
    dict(item="Dark mossy forest foliage & ferns framing clearing", src="description", tags=["foliage"], min=0.08),
    dict(item="Enchanted green-gold clearing mist", src="vfx", tags=["mist"], min=0.04),
    dict(item="Medium 35 mm low clearing camera", src="camera", cam=dict(lens_min=28, lens_max=45, z_max=1.4)),
    dict(item="Local warm golden point-light bounce on outstretched palms", src="lighting", visual=True),
]
TARGET_CELL = (2, 7)
VISUAL = {
    5: "pending: ready for L4 render",
}


def sprite_reach(h):
    """Outstretched palm held forward-up to greet a hovering forest sprite."""
    import moves
    moves.arm(h, "R", (0.22, -0.65, -0.25), (0.05, -0.92, 0.15), (0.02, -0.95, 0.18), palm=(0, 0, 1))
    moves.arm(h, "L", *moves.DOWN)
    h.fingers("R", 12, spread=8)
    h.turn("head", "X", -6)
    h.turn("head", "Z", -10, keep=True)


def build(k):
    import _agent1 as a1
    k.POSES["sprite_reach"] = sprite_reach
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.06, 0.04), horizon=(0.14, 0.22, 0.09), ground=(0.02, 0.03, 0.02), strength=0.7)
    k.ground(c1=(0.04, 0.06, 0.03), c2=(0.08, 0.12, 0.05), scale=0.6)

    # Young Krishna reaching gently toward the hovering messenger sprite
    k.hero("krishna", (-0.15, 1.8, 0.0), face=12, pose_name="sprite_reach", scale=0.88, tag_name="hero")

    # Tiny luminescent golden messenger sprite + soft halo + firefly motes
    sx, sy, sz = -0.22, 1.15, 1.24
    sp_orb = k.sphere("sprite_core", 0.045, (sx, sy, sz), k.emission("sprite_em", (1.0, 0.90, 0.38), 28.0), seg=16)
    sp_halo = k.halo((sx, sy, sz), 0.22, color=(1.0, 0.85, 0.30), strength=6.0, face_to=(0.35, -1.6, 1.05), rings=1, rays=8, name="sprite_halo")
    sp_motes = k.motes((sx, sy, sz), (0.45, 0.35, 0.35), n=35, r=(0.008, 0.02), color=(1.0, 0.90, 0.40), strength=14.0, seed=59, name="fireflies")
    for o in (sp_orb, sp_halo, sp_motes):
        o.visible_shadow = False
        k.tag(o, "sprite")

    # Local warm point light bouncing golden warmth onto palm and face
    k.light("POINT", (sx, sy - 0.05, sz + 0.05), color=(1.0, 0.82, 0.32), energy=55, size=0.08)

    # Dark mossy forest foliage & ferns framing edges
    bark = k.mat_noise("moss_bark", (0.06, 0.08, 0.04), (0.12, 0.15, 0.07), scale=3.0, rough=0.9)
    leaf = k.mat("dark_foliage", (0.05, 0.09, 0.03), rough=0.85)
    tr, ca = k.tree((2.4, 5.5, 0.0), h=8.0, trunk_r=0.75, canopy_r=5.5, bark=bark, leaf=leaf, seed=59, roots=10, name="clearing_tree")
    k.tag(tr, "foliage"); k.tag(ca, "foliage")
    fg_dark = k.silhouette_mat("clearing_fern_sil", (0.02, 0.035, 0.015))
    k.tag(k.fern_card((-1.45, -0.4, -0.2), size=1.8, m=fg_dark, rot=(86, 0, -14), seed=59, name="cl_fern_L"), "foliage")
    k.tag(k.fern_card((1.45, -0.2, -0.2), size=1.9, m=fg_dark, rot=(86, 0, 14), seed=60, name="cl_fern_R"), "foliage")

    # Clearing mist & soft dappled sunbeam behind
    mist_m = k.glow_falloff("clearing_mist_m", (0.48, 0.56, 0.22), 0.75, 1.8)
    mc = k.sphere("clearing_mist", 1.0, (0.0, 6.5, 1.5), mist_m, seg=14, scale=(6.0, 2.0, 2.2))
    mc.visible_shadow = False
    k.tag(mc, "mist")
    k.light("SPOT", (3.5, 3.0, 6.0), color=(0.75, 0.88, 0.42), energy=1200, size=0.8, target=(-0.15, 1.8, 1.1), spot=45)

    k.camera((0.35, -1.6, 1.05), (-0.15, 1.8, 1.25), lens=35)
    k.post(mist=(5, 28, (0.28, 0.36, 0.14), 0.42), bloom=0.95, bloom_threshold=0.82, posterize=10, ink=0.85, vignette=0.4)
