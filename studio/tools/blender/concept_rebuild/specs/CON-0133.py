"""CON-0133 Classic shot/reverse-shot dialogue & emotional beat pacing for the final Karna vs Arjuna duel.
Practical mythological TV-epic aesthetic: eye-level waist-up chariot portrait of Arjuna with ornate crown drawing
Gandiva, framed by a large carved wooden/bronze wheel behind him on pale Kurukshetra sand under a pale-blue sky, with a
neon-green serpent arrow trail, an electric-blue counter flash and dusty wheel kickup."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "TV-Epic Chariot Duel Portrait Framed by Carved Wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna waist-up in his chariot drawing Gandiva, gold armour and crown", src="original_shot_description / style", tags=["arjuna"], min=0.06, where="center"),
    dict(item="Carved chariot rail and canopy posts around the hero", src="style shot_scale", tags=["chariot"], min=0.04),
    dict(item="Large carved wooden/bronze chariot wheel framing the composition", src="style camera_angle", tags=["wheel"], min=0.03),
    dict(item="Neon-green serpent arrow trail and electric-blue counter flash", src="style vfx_elements", tags=["astra_fx"], min=0.006),
    dict(item="Dusty wheel kickup over wide pale Kurukshetra sands", src="style palette / vfx_elements", tags=["dust"], min=0.02),
    dict(item="Eye-level waist-up dialogue/duel framing", src="camera_plan / camera_angle", cam=dict(lens_min=35, z_min=1.3, z_max=2.3)),
    dict(item="Diffused dusty afternoon daylight: pale-blue sky, beige sand, gold armour, neon VFX accent", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "partial: soft dusty daylight on a waist-up crowned Arjuna at full draw, the gold-trimmed carved wheel and canopy posts framing him, beige dust banks and a pale-blue sky; the green serpent trail reads as a small squiggle at the right edge, the blue counter flash is faint, the sky is washed toward grey-white, and Karna's far chariot falls outside the frame",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as A
    rnd = random.Random(133)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.26, 0.48, 0.8), horizon=(0.7, 0.78, 0.86), ground=(0.58, 0.5, 0.36), strength=1.0)
    k.sun(azimuth=-120, elevation=40, color=(1.0, 0.92, 0.78), strength=3.6, angle=4.0)
    k.ground(size=400, c1=(0.56, 0.47, 0.33), c2=(0.72, 0.62, 0.46), scale=0.45, rough=0.9, bump=0.35)

    D = 0.6                                                  # chariot deck height
    wood_m = k.mat_noise("carved_wood", (0.24, 0.13, 0.06), (0.42, 0.25, 0.12), scale=7.0, rough=0.6, bump=0.6)
    gold_m = k.mat("gold_trim", (0.8, 0.58, 0.22), rough=0.38, metal=0.9)
    cloth_m = k.mat_noise("canopy_cloth", (0.6, 0.12, 0.06), (0.75, 0.3, 0.08), scale=10, rough=0.85)
    ch = [k.box("deck", (1.9, 1.5, 0.12), (0, 0.15, D - 0.06), wood_m),
          k.box("rail_front", (1.6, 0.1, 0.85), (0.1, -0.58, D + 0.42), wood_m),
          k.box("rail_front_trim", (1.64, 0.13, 0.07), (0.1, -0.58, D + 0.86), gold_m),
          k.box("rail_front_band", (1.64, 0.12, 0.05), (0.1, -0.58, D + 0.55), gold_m),
          k.box("rail_side", (0.1, 1.4, 0.85), (0.9, 0.15, D + 0.42), wood_m),
          k.box("rail_side_trim", (0.13, 1.44, 0.07), (0.9, 0.15, D + 0.86), gold_m)]
    for i in range(5):     # carved lotus bosses on the front panel
        ch.append(k.sphere(f"boss{i}", 0.06, (-0.5 + i * 0.3, -0.64, D + 0.42), gold_m, seg=12, scale=(1, 0.5, 1)))
    for x, y in ((-0.85, -0.55), (0.9, -0.55), (0.9, 0.85), (-0.85, 0.85)):
        ch.append(k.cyl(f"post{x}{y}", 0.045, 2.9, (x, y, D), wood_m, seg=10))
        ch.append(k.torus(f"postring{x}{y}", 0.06, 0.018, (x, y, D + 1.6), gold_m, seg=16, minor=6))
    ch.append(k.box("canopy", (2.0, 1.7, 0.12), (0.02, 0.15, D + 2.95), cloth_m))
    for o in ch:
        k.tag(o, "chariot")

    wh = k.wheel((-1.25, 0.75, 1.3), r=1.3, spokes=16, m=wood_m, rim_m=gold_m, face=104, name="carved_wheel")
    k.tag(wh, "wheel")

    h = k.hero("arjuna", (0.05, 0.05, D), face=-28, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    grip, sp = a1.drawn_bow(k, h, tag_name="arjuna")
    d = (grip - sp).normalized()

    green = k.emission("serpent_green", (0.2, 1.0, 0.3), 4.0)
    blue = k.emission("counter_blue", (0.3, 0.7, 1.0), 4.5)
    tip = grip + d * 0.25
    fx = [k.ribbon("arrow_glow", [tuple(sp), tuple(tip)], [0.02, 0.03], green, up=(0, 0, 1))]
    pts = [tip + d * (0.06 * i) + Vector((0, 0, 0.06 * math.sin(i * 1.1))) for i in range(10)]
    fx.append(k.ribbon("serpent_trail", [tuple(p) for p in pts], [0.09 - 0.008 * i for i in range(9)] + [0.0], green, up=(-d.y, d.x, 0)))
    far = pts[-1] + d * 0.15
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        e = far + Vector((math.cos(a) * 0.28, 0, math.sin(a) * 0.28))
        fx.append(a1.lightning_bolt(k, tuple(far), tuple(e), blue, segments=5, jitter=0.05, width=0.035, seed=133 + i, forks=1,
                                    name=f"counter{i}"))
    for o in fx:
        o.visible_shadow = False
        k.tag(o, "astra_fx")
    L = k.light("POINT", tuple(tip + d * 0.4), color=(0.3, 1.0, 0.4), energy=25, size=0.1)
    L.visible_camera = False

    dc = A.solid_clouds((-3.2, 5.0, 0.9), (3.0, 1.5, 0.6), n=12, r=(0.7, 1.4), c1=(0.7, 0.6, 0.45), c2=(0.84, 0.76, 0.62),
                        seed=133, emit=0.3, name="wheel_dust")
    k.tag(dc, "dust")
    sil = k.silhouette_mat("far_army", (0.42, 0.4, 0.38))
    k.kit("krk_rank_chariot", (9.0, 38.0, 0.0), face=200, m=sil)       # Karna's chariot far across the sand (the reverse shot)

    k.light("AREA", (1.6, -2.8, 2.6), color=(1.0, 0.95, 0.85), energy=120, size=2.5, target=(0.0, 0.0, D + 1.6))
    k.light("AREA", (0.2, -2.4, 0.6), color=(0.9, 0.75, 0.55), energy=70, size=2.5, target=(0.0, 0.0, D + 1.4))   # sand bounce

    k.camera((0.85, -3.1, 2.15), (0.12, 0.2, 2.0), lens=45)
    k.post(mist=(25, 160, (0.78, 0.8, 0.8), 0.22), bloom=0.35, bloom_threshold=1.0, contrast=6, saturation=1.05, vignette=0.15)
