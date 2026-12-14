"""CON-0072 Multi-Depth VFX Card Sandwich: foreground, mid-ground and background snow / ember cards staggered in Z
around a crouching hero rising on a snowy night battlefield, green Astra lightning cracking behind. Stylized 3D."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Multi-Depth VFX Card Sandwich"
CHECKLIST = [
    dict(item="Hero crouching / rising, centred, medium full shot", src="style / camera", tags=["hero"], min=0.04, where="center"),
    dict(item="Jagged neon-green lightning bolts (2D card loop)", src="animation / vfx", tags=["lightning"], min=0.008),
    dict(item="Snow / spark cards staggered fg, mg and bg in Z", src="description / required_assets", tags=["cards"], min=0.006),
    dict(item="Wrecked chariot on a snowy night battlefield behind", src="hero_focus / description", tags=["set"], min=0.05),
    dict(item="Low-angle camera on the crouching hero", src="style / camera", cam=dict(z_max=1.0, pitch_min=0)),
    dict(item="Dark cool night lit almost entirely by neon-green emissive light + bloom", src="lighting", visual=True),
    dict(item="Palette charcoal, slate grey, snow white, radioactive green; depth layers read", src="palette / description", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: black snowy night lit almost only by the green strikes behind and the discharge at Arjuna's raised hand; he crouches low rising into the cast, the wrecked chariot and broken wheel pick up green rim and bloom",
    6: "partial: charcoal, neon green and snow white read and the three snow layers (fine near, mid, soft far) give depth without the old chunky flakes; the lit snowfield still goes pale mint rather than slate, and the far war-tent ridge barely separates from the night sky",
}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2  # noqa: F401  (registers crouch_cast)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.015, 0.025), horizon=(0.1, 0.12, 0.16), ground=(0.01, 0.01, 0.012), strength=0.6)

    gnd = k.plane("field", 120, 120, (0, 30, 0), a1.snow_ground_mat("field_snow", slate=(0.06, 0.065, 0.075), snow=(0.8, 0.83, 0.88), cover=0.42, scale=0.6))
    k.tag(gnd, "set")
    wreck_m = k.mat_noise("wreck_m", (0.05, 0.045, 0.04), (0.12, 0.1, 0.08), scale=6, rough=0.75, bump=0.4)
    wreck = k.kit("krk_chariot_wreck", (2.6, 6.0, 0), face=40, m=wreck_m)
    k.tag(wreck, "set")
    k.tag(a1.broken_wheel(k, (-2.6, 4.6, 0.9), r=1.0, face=70, tilt=(0, 18, 0), m=wreck_m, seed=72), "set")
    spear_m = k.mat("spear_m", (0.06, 0.05, 0.04), rough=0.7)
    for i, (x, y, rx, ry) in enumerate([(-4.0, 8.0, 12, -8), (-1.5, 10.5, -6, 14), (5.5, 9.0, 8, 20), (0.8, 13.0, -14, -6)]):
        s = k.cyl(f"spear{i}", 0.025, 2.6, (x, y, -0.3), spear_m, seg=6, rot=(rx, ry, 0))
        k.tag(s, "set")
    sil = k.silhouette_mat("ridge_sil")
    for i, x in enumerate((-14, -6, 4, 12)):
        k.kit("krk_war_tent", (x, 26, 0), face=10 * i, m=sil)

    h = k.hero("arjuna", (0.0, 2.4, 0.0), face=-8, pose_name="crouch_cast", tag_name="hero")
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = a1.bone_pt(h, ["DEF-hand.R", "ORG-hand.R", "hand_fk.R"], end="tail")

    green = k.emission("astra_green", (0.22, 1.0, 0.32), 5.0)
    core = k.emission("astra_core", (0.75, 1.0, 0.8), 5.5)
    for i, (p0, p1, w, m) in enumerate([((-1.5, 9.0, 9.0), (-0.6, 9.5, 0.0), 0.12, core), ((3.8, 12.0, 8.0), (2.9, 12.5, 0.0), 0.11, green),
                                         (tuple(hand), (1.6, 3.8, 3.4), 0.05, core), ((-5.5, 15.0, 7.0), (-4.2, 15.0, 0.0), 0.14, green)]):
        k.tag(a1.lightning_bolt(k, p0, p1, m, segments=12, jitter=0.5, width=w, seed=72 + i, forks=3, name=f"bolt{i}"), "lightning")

    # three Z-staggered card layers: big soft near flakes, mid snow + green sparks, fine far snow
    k.tag(a1.snow_flakes(k, (0.0, -0.6, 1.0), (1.4, 0.3, 0.8), n=30, seed=72, size=(0.005, 0.009), streak=0.015, strength=0.45,
                         name="snow_fg"), "cards")
    k.tag(a1.snow_flakes(k, (0.0, 3.0, 2.0), (3.0, 1.5, 2.0), n=500, seed=73, size=(0.008, 0.016), streak=0.03, strength=0.55, name="snow_mg"), "cards")
    k.tag(a1.snow_flakes(k, (0.0, 11.0, 4.0), (9.0, 4.0, 4.0), n=300, seed=74, size=(0.02, 0.035), streak=0.025, strength=0.3,
                         name="snow_bg"), "cards")
    k.tag(a1.embers(k, tuple(hand), (0.5, 0.4, 0.4), n=40, color=(0.4, 1.0, 0.45), strength=4.0, seed=72, name="sparks",
                    length=(0.04, 0.12), width=(0.01, 0.025)), "cards")

    for loc, e in ((tuple(hand), 140), ((-0.8, 9.2, 2.0), 500), ((3.0, 12.2, 2.0), 450), ((-4.6, 15.0, 2.0), 500), ((2.0, 4.6, 1.6), 110)):
        L = k.light("POINT", loc, color=(0.25, 1.0, 0.35), energy=e, size=0.3)
        L.visible_camera = False

    k.sun(165, 28, color=(0.55, 0.65, 0.9), strength=0.4)   # cool moon: slate snowfield and wreck read, green stays the key
    k.camera((0.3, -2.2, 0.5), (0.0, 2.4, 1.25), lens=32, dof_target=(0.0, 2.4, 1.2), fstop=4.0)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.4, contrast=12, grain=0.02)
