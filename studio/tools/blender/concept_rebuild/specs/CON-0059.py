"""CON-0059 Glowing Messenger Sprite in Mist: medium 35 mm low clearing shot as a tiny luminescent golden firefly orb
hovers above young Krishna's outstretched palm inside dark mossy foliage. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Glowing Messenger Sprite in Mist"
# sprite min 0.0015 (was 0.004): the text asks for a TINY firefly orb; the old pass needed a big glow disc to reach 0.4 %
CHECKLIST = [
    dict(item="Hero with outstretched palm in low clearing shot", src="description / assets", tags=["hero"], min=0.07, where="center"),
    dict(item="Luminescent golden messenger sprite hovering above palm", src="description / vfx", tags=["sprite"], min=0.0015),
    dict(item="Dark mossy forest foliage & ferns framing clearing", src="description", tags=["foliage"], min=0.08),
    dict(item="Enchanted green-gold clearing mist", src="vfx", tags=["mist"], min=0.04),
    dict(item="Medium 35 mm low clearing camera", src="camera", cam=dict(lens_min=28, lens_max=45, z_max=1.4)),
    dict(item="Local warm golden point-light bounce on outstretched palms", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: the warm golden sprite light catches Krishna's raised palm, gold ornaments and cheek inside a dark grove, with green-gold ground mist pools behind; the sprite reads as a small pale winged blob rather than a firefly orb, the undergrowth mounds render as flat black domes in the lower corners, and Krishna is the adult warm-skinned rig (no child rig)",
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
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.015), horizon=(0.04, 0.1, 0.06), ground=(0.01, 0.02, 0.01), strength=0.5)
    k.ground(c1=(0.025, 0.045, 0.02), c2=(0.06, 0.09, 0.035), scale=0.6)

    # Young Krishna reaching gently toward the hovering messenger sprite
    import _agent2 as a2
    h = k.hero("krishna", (-0.15, 1.8, 0.0), face=12, pose_name="sprite_reach", scale=0.88, tag_name="hero")
    hp, _ = a2.hand_pos(h, "R")

    # Tiny luminescent golden messenger sprite just above the palm + small soft glow + firefly motes
    # (a2: the k.halo disc rendered as a solid face-on plate in front of him: replaced by a small glow sphere)
    sx, sy, sz = hp.x, hp.y, hp.z + 0.2
    sp_orb = k.sphere("sprite_core", 0.035, (sx, sy, sz), k.emission("sprite_em", (1.0, 0.92, 0.5), 8.0), seg=16)
    wing_m = k.emission("sprite_wing", (1.0, 0.85, 0.45), 2.5)
    sp_glow = k.join([k.sphere(f"sprite_wing{j}", 0.05, (sx + dx, sy, sz + dz), wing_m, seg=12, scale=(1.0, 0.15, 0.45))
                      for j, (dx, dz) in enumerate(((-0.05, 0.02), (0.05, 0.02), (-0.04, -0.025), (0.04, -0.025)))], "sprite_wings")
    sp_motes = k.motes((sx, sy, sz), (0.45, 0.35, 0.35), n=35, r=(0.008, 0.02), color=(1.0, 0.90, 0.40), strength=3.0, seed=59, name="fireflies")
    for o in (sp_orb, sp_glow, sp_motes):
        o.visible_shadow = False
        k.tag(o, "sprite")

    # Local warm point light bouncing golden warmth onto palm and face
    k.light("POINT", (sx, sy - 0.05, sz), color=(1.0, 0.82, 0.32), energy=30, size=0.05)

    # Dark mossy forest foliage & ferns framing edges
    bark = k.mat_noise("moss_bark", (0.06, 0.08, 0.04), (0.12, 0.15, 0.07), scale=3.0, rough=0.9)
    leaf = k.mat("dark_foliage", (0.05, 0.09, 0.03), rough=0.85)
    tr, ca = k.tree((4.2, 7.0, 0.0), h=8.0, trunk_r=0.75, canopy_r=5.5, bark=bark, leaf=leaf, seed=59, roots=10, name="clearing_tree")
    k.tag(tr, "foliage"); k.tag(ca, "foliage")
    fg_dark = k.silhouette_mat("clearing_fern_sil", (0.02, 0.035, 0.015))
    k.tag(k.fern_card((-1.45, -0.4, -0.2), size=1.8, m=fg_dark, rot=(86, 0, -14), seed=59, name="cl_fern_L"), "foliage")
    k.tag(k.fern_card((1.45, -0.2, -0.2), size=1.9, m=fg_dark, rot=(86, 0, 14), seed=60, name="cl_fern_R"), "foliage")

    # Clearing mist & soft dappled sunbeam behind
    # a2: the mist sphere rendered as a giant flat egg: thin stacked haze cards instead
    # low enchanted ground mist (real volume, kept shallow) instead of hard-edged haze cards
    mist_m = k.glow_falloff("clearing_mist_m", (0.45, 0.6, 0.3), 0.45, 2.5)
    for i, (mx, my, mz, sx) in enumerate(((-2.5, 4.5, 0.3, 3.5), (2.8, 5.5, 0.35, 4.0), (0.0, 8.0, 0.5, 6.0), (-4.0, 9.5, 0.6, 5.0))):
        mb = k.sphere(f"mist_bank{i}", 1.0, (mx, my, mz), mist_m, seg=32, scale=(sx, 0.8, 0.45))
        mb.visible_shadow = False
        k.tag(mb, "mist")
    # more dark grove: trees and undergrowth behind and to the sides
    for i, (tx, ty, th, cr) in enumerate(((-3.6, 5.5, 7.0, 3.5), (-1.2, 8.5, 9.0, 4.5), (2.0, 9.5, 8.5, 4.0), (-5.5, 9.0, 8.0, 4.0))):
        t2, c2 = k.tree((tx, ty, 0.0), h=th, trunk_r=0.45, canopy_r=cr, bark=bark, leaf=leaf, seed=70 + i, roots=6, name=f"grove_t{i}")
        k.tag(t2, "foliage"); k.tag(c2, "foliage")
    bush_m = k.mat("undergrowth", (0.03, 0.07, 0.025), rough=0.85)
    for i, (bx, by, br) in enumerate(((-2.4, 3.6, 0.9), (2.2, 3.9, 1.0), (-1.0, 5.2, 0.8), (1.2, 5.6, 0.9))):
        bu = k.sphere(f"bush{i}", br, (bx, by, 0.2), bush_m, seg=20, scale=(1.4, 1.0, 0.8))
        k.tag(bu, "foliage")
    k.light("SPOT", (3.0, 5.5, 6.0), color=(0.85, 0.9, 0.45), energy=900, size=0.8, target=(-0.15, 1.8, 1.1), spot=40)

    k.camera((0.3, -0.9, 1.0), (-0.15, 1.8, 1.05), lens=35)
    k.post(mist=(5, 28, (0.05, 0.13, 0.07), 0.38), bloom=0.95, bloom_threshold=0.82, posterize=10, ink=0.85, vignette=0.4)
