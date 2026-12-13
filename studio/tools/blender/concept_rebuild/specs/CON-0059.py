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
TARGET_CELL = None
VISUAL = {
    5: "partial: the warm sprite light catches his raised palm, cheek and gold jewellery against the dark green grove; the sprite glow reads as a pale disc and the haze cards show hard horizontal bands; Krishna is the adult rig (no child rig), warm-skinned",
}
# a2 fix pass (13 Dec): sprite moved onto the palm (hand_pos + 0.2 m), k.halo disc and the egg mist sphere replaced by
# a small glow and haze cards, camera closer (hero 0.058 -> 0.091), tree pushed back. Preview: auto 5/5, gate pass.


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
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.06, 0.04), horizon=(0.14, 0.22, 0.09), ground=(0.02, 0.03, 0.02), strength=0.7)
    k.ground(c1=(0.04, 0.06, 0.03), c2=(0.08, 0.12, 0.05), scale=0.6)

    # Young Krishna reaching gently toward the hovering messenger sprite
    import _agent2 as a2
    h = k.hero("krishna", (-0.15, 1.8, 0.0), face=12, pose_name="sprite_reach", scale=0.88, tag_name="hero")
    hp, _ = a2.hand_pos(h, "R")

    # Tiny luminescent golden messenger sprite just above the palm + small soft glow + firefly motes
    # (a2: the k.halo disc rendered as a solid face-on plate in front of him: replaced by a small glow sphere)
    sx, sy, sz = hp.x, hp.y, hp.z + 0.2
    sp_orb = k.sphere("sprite_core", 0.035, (sx, sy, sz), k.emission("sprite_em", (1.0, 0.90, 0.38), 6.0), seg=16)
    sp_glow = k.sphere("sprite_glow", 0.09, (sx, sy, sz), k.glow_falloff("sprite_glow_m", (1.0, 0.82, 0.3), 1.2, 2.2), seg=16)
    sp_motes = k.motes((sx, sy, sz), (0.45, 0.35, 0.35), n=35, r=(0.008, 0.02), color=(1.0, 0.90, 0.40), strength=3.0, seed=59, name="fireflies")
    for o in (sp_orb, sp_glow, sp_motes):
        o.visible_shadow = False
        k.tag(o, "sprite")

    # Local warm point light bouncing golden warmth onto palm and face
    k.light("POINT", (sx, sy - 0.05, sz), color=(1.0, 0.82, 0.32), energy=25, size=0.08)

    # Dark mossy forest foliage & ferns framing edges
    bark = k.mat_noise("moss_bark", (0.06, 0.08, 0.04), (0.12, 0.15, 0.07), scale=3.0, rough=0.9)
    leaf = k.mat("dark_foliage", (0.05, 0.09, 0.03), rough=0.85)
    tr, ca = k.tree((4.2, 7.0, 0.0), h=8.0, trunk_r=0.75, canopy_r=5.5, bark=bark, leaf=leaf, seed=59, roots=10, name="clearing_tree")
    k.tag(tr, "foliage"); k.tag(ca, "foliage")
    fg_dark = k.silhouette_mat("clearing_fern_sil", (0.02, 0.035, 0.015))
    k.tag(k.fern_card((-1.45, -0.4, -0.2), size=1.8, m=fg_dark, rot=(86, 0, -14), seed=59, name="cl_fern_L"), "foliage")
    k.tag(k.fern_card((1.45, -0.2, -0.2), size=1.9, m=fg_dark, rot=(86, 0, 14), seed=60, name="cl_fern_R"), "foliage")
    # inside dark foliage: more trunks and a midground fern wall behind him (was open banded haze)
    tr2, ca2 = k.tree((-4.0, 6.0, 0.0), h=8.5, trunk_r=0.6, canopy_r=5.0, bark=bark, leaf=leaf, seed=61, roots=6, name="clearing_tree_l")
    tr3, ca3 = k.tree((0.8, 11.0, 0.0), h=9.0, trunk_r=0.7, canopy_r=6.0, bark=bark, leaf=leaf, seed=62, roots=8, name="clearing_tree_b")
    for o in (tr2, ca2, tr3, ca3):
        k.tag(o, "foliage")
    mid_m = k.mat("mid_fern", (0.04, 0.08, 0.03), rough=0.9)
    for i, (x, y, sz, rz) in enumerate(((-2.6, 3.6, 2.4, 20), (-1.2, 4.4, 2.0, -10), (1.6, 4.0, 2.3, 12), (2.9, 3.2, 2.0, -25),
                                        (0.4, 5.2, 2.6, 5))):
        k.tag(k.fern_card((x, y, -0.1), size=sz, m=mid_m, rot=(0, 0, rz), seed=63 + i, name=f"mid_fern{i}"), "foliage")

    # Clearing mist & soft dappled sunbeam behind
    # a2: the mist sphere rendered as a giant flat egg: thin stacked haze cards instead
    for i, (y, z, w, hgt) in enumerate(((4.5, 0.6, 9, 1.4), (6.5, 1.2, 12, 2.2), (9.0, 1.8, 16, 3.0))):
        k.tag(a2.haze_card(f"clearing_mist{i}", (0.0, y, z), (w, hgt), color=(0.5, 0.58, 0.24), alpha=0.14, rot=(90, 0, 0)), "mist")
    k.light("SPOT", (3.5, 3.0, 6.0), color=(0.75, 0.88, 0.42), energy=1200, size=0.8, target=(-0.15, 1.8, 1.1), spot=45)

    k.camera((0.3, -0.9, 1.0), (-0.15, 1.8, 1.05), lens=35)
    k.post(mist=(5, 28, (0.22, 0.3, 0.12), 0.4), bloom=0.9, bloom_threshold=0.82, kuwahara=5, vignette=0.4, saturation=1.1)
