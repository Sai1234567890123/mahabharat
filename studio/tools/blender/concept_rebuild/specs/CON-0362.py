"""CON-0362 Stylized 3D heroic quest traversal (Journey meets Arcane): hooded royal-indigo traveler with ivory trim
leaping across a deep charcoal canyon chasm while firing a crimson-violet grapple tether toward a sunlit sandstone
colonnade pierced by vertical desert god-rays toward a glowing golden altar."""
import math
import random

TITLE = "Heroic traversal: royal indigo traveler grappling sunlit sandstone colonnade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Royal-indigo and ivory cloaked traveler leaping across the chasm", src="description / palette", tags=["traveler"], min=0.035),
    dict(item="Warm sandstone ochre temple colonnade with vertical desert sunbeams", src="lighting / required_assets", tags=["colonnade"], min=0.20),
    dict(item="Glowing crimson-purple grapple tether arcing to the pillar", src="description / palette", tags=["tether"], min=0.004),
    dict(item="Radiant golden treasure altar glowing in the background sanctuary", src="lighting / palette", tags=["golden_altar"], min=0.015),
    dict(item="Deep charcoal canyon chasm walls framing the plunge", src="lighting / palette", tags=["chasm"], min=0.14, where="bottom"),
    dict(item="Painted dust-cloud burst at grapple impact", src="vfx", tags=["dust_burst"], min=0.01),
    dict(item="Dutch-tilted low kinetic traversal angle", src="camera", cam=dict(lens_max=30, z_max=2.0, pitch_min=4)),
    dict(item="Harsh desert sun god-rays, deep charcoal chasm shadows, indigo cloak, crimson tether, and altar gold", src="lighting", visual=True),
]
VISUAL = {7: "partial: warm desert sun on ochre sandstone, indigo traveler, glowing crimson tether and a charcoal chasm below; the god-rays merge into one pale shaft, the gold altar reads only as a pale glow between the pillars, the cloak is a flat panel"}
# a2 fix pass (13 Dec): layout rebuilt: camera on the near rim, chasm below, temple on the far rim; traveler close to
# camera; bigger altar + glow; thicker tether. Preview 3: auto 7/7, gate pass.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.20, 0.36), horizon=(0.95, 0.62, 0.28), ground=(0.06, 0.05, 0.06),
                strength=0.95, sun_dir=(0.2, 0.92, 0.34), sun_color=(1.0, 0.78, 0.36), sun_glow=0.8, glow_size=0.3)
    k.sun(azimuth=145, elevation=28, color=(1.0, 0.84, 0.48), strength=4.5)

    sand = k.mat_noise("des_sandstone", (0.58, 0.40, 0.20), (0.78, 0.56, 0.30), scale=1.6, rough=0.78, bump=0.45)
    chasm_m = k.mat_noise("chasm_charcoal", (0.04, 0.04, 0.05), (0.12, 0.11, 0.12), scale=1.2, rough=0.9, bump=0.55)

    # a2 rebuild of the layout: camera on the near rim, the chasm opens below, the temple stands on the far rim (y 8+)
    # Deep charcoal canyon chasm: abyss floor, far cliff face under the temple deck, side walls
    chasm_floor = k.plane("chasm_abyss", 90.0, 90.0, (0.0, 10.0, -30.0), chasm_m)
    far_face = k.box("chasm_far_face", (60.0, 40.0, 30.0), (2.0, 28.0, -16.2), chasm_m)
    wall_l = k.box("chasm_wall_l", (20.0, 30.0, 30.0), (-22.0, 4.0, -15.5), chasm_m)
    wall_r = k.box("chasm_wall_r", (20.0, 30.0, 30.0), (24.0, 4.0, -15.5), chasm_m)
    for o in (chasm_floor, far_face, wall_l, wall_r):
        k.tag(o, "chasm")

    # Warm sandstone temple colonnade on the far rim + vertical sun god-rays
    bridge_deck = k.box("temple_deck", (14.0, 30.0, 1.2), (2.0, 23.0, -0.6), sand)
    k.tag(bridge_deck, "colonnade")
    for i in range(5):
        y = 10.0 + i * 4.0
        for sx in (-1, 1):
            p = k.pillar((2.0 + sx * 3.8, y, 0.0), h=7.5, r=0.48, m=sand, name=f"col_p{sx}_{i}")
            k.tag(p, "colonnade")
        lint = k.box(f"col_lint{i}", (9.2, 0.7, 0.6), (2.0, y, 7.8), sand)
        k.tag(lint, "colonnade")
    for r in k.light_rays((4.5, 18.0, 18.0), (2.0, 18.0, 0.0), n=8, length=20, spread=6, width=(0.3, 0.9),
                          color=(1.0, 0.84, 0.45), strength=1.6, seed=12):
        k.tag(r, "colonnade")

    # Radiant golden treasure altar at the far end of the colonnade, on a plinth
    gold_alt = k.mat("altar_gold", (1.0, 0.76, 0.18), rough=0.45, metal=0.9, emit=(1.0, 0.68, 0.16), emit_strength=2.0)
    altar = k.spire((2.0, 27.0, 0.0), h=9.0, r=2.6, m=gold_alt, tiers=5, name="treasure_altar")
    glow = k.sphere("altar_glow", 3.4, (2.0, 27.3, 5.6), k.glow_falloff("altar_glow_m", (1.0, 0.76, 0.22), 1.3, 1.6), seg=20)
    glow.visible_shadow = False
    k.tag(altar, "golden_altar")
    k.tag(glow, "golden_altar")

    # Royal-indigo & ivory cloaked traveler mid-leap above the chasm, close to camera
    indigo = k.mat("royal_indigo", (0.08, 0.10, 0.36), rough=0.68)
    ivory = k.mat("ivory_trim", (0.90, 0.86, 0.74), rough=0.65)
    tx, ty, tz = -1.1, 1.2, 1.2
    trav = k.hero("arjuna", (tx, ty, tz), -25, "levitate", tag_name="traveler", silhouette=indigo)
    A.slim(trav, 1)
    trav.rig.rotation_euler = (math.radians(10), math.radians(-12), math.radians(-25))
    poncho = A.drape(k, "indigo_poncho", 1.0, 0.9, (tx, ty + 0.16, tz + 0.62), -25, indigo, folds=5, depth=0.08)
    hem = k.box("ivory_hem", (1.12, 0.14, 0.1), (tx, ty + 0.12, tz + 0.62), ivory, rot=(0, 0, -25))
    k.tag(poncho, "traveler")
    k.tag(hem, "traveler")

    # Crimson-purple grapple tether from the traveler's hand to the near-left pillar's capital
    rh = A.hand(trav, "R")
    target_p = (2.0 - 3.8, 10.0 - 0.6, 6.8)
    teth_m = k.emission("crimson_tether", (0.92, 0.16, 0.58), 6.0)
    teth = A.beam(k, "grapple_tether", tuple(rh), target_p, 0.07, 0.06, teth_m, seg=10)
    k.tag(teth, "tether")

    # Painted dust-cloud burst at grapple impact point
    dust_m = k.mat("painted_dust", (0.78, 0.62, 0.42), rough=0.9)
    k.tag(A.blobs(k, "grapple_dust", target_p, (0.9, 0.9, 0.7), 10, (0.35, 0.7), dust_m, seed=62), "dust_burst")

    k.light("AREA", (-4.0, -3.0, 5.0), (0.65, 0.75, 1.0), 500, 4.0, target=(tx, ty, tz + 1.0))
    k.light("POINT", (2.0, 25.5, 4.0), (1.0, 0.72, 0.22), 2500, 1.5)

    k.camera((-1.6, -3.5, 1.5), (1.0, 12.0, 3.0), lens=24, roll=-10)
    k.post(mist=(14, 58, (0.76, 0.50, 0.26), 0.35), kuwahara=4, bloom=0.55, contrast=10, saturation=1.15, vignette=0.22)
