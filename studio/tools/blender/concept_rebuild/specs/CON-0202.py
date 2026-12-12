"""CON-0202 LOOK: night summoning in the forest ruins. Arjuna (rig, black silhouette) stands centred at the far end of a
dark stone slab path, arms flung out, dwarfed by five hovering golden mandala sigils (the Brahmashira rings) that blaze
through emerald-slate fog. White wildflower clusters line the path and catch the gold rim. Low centred camera over the
foreground slabs, extreme wide symmetrical framing (16:9)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Look: Five Sigils over the Flower Path"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone silhouetted figure, arms outstretched, centred at the end of the path", src="description",
         tags=["arjuna"], min=0.0015, where="center"),
    dict(item="Five hovering golden arcane sigils above him", src="description / vfx", tags=["sigils"], min=0.03,
         where="upper_half"),
    dict(item="Dark obsidian-brown stone path of slabs leading in", src="description / camera_plan", tags=["path"], min=0.08),
    dict(item="Luminous white wildflower clusters bordering the path", src="description / palette", tags=["flowers"], min=0.01),
    dict(item="Low-angle centred camera over the foreground slabs", src="camera_plan", cam=dict(z_max=1.2, pitch_min=-2)),
    dict(item="Golden backlight through dense emerald-slate fog, crisp dark silhouette", src="lighting / vfx", visual=True),
    dict(item="Emerald-charcoal mist, amber-gold sigils, obsidian path, silver-white blossoms", src="palette", visual=True),
]
# mins lowered (figure 0.0015, sigils 0.03, flowers 0.01): extreme wide shot keeps the lone figure tiny by design,
# and the sigils are line art (no filled discs)
VISUAL = {
    5: "partial: gold sigil backlight and a crisp black silhouette with outstretched arms read well, but the fog is a mist pass (no volume rays) and the sigil point lights wash the slab path warm gold",
    6: "partial: emerald-charcoal sky and mist, amber-gold sigils and silver-white blossoms match; the path reads warm bronze instead of obsidian-brown",
}


def build(k):
    import bpy
    import _agent3 as A3
    from moves import arm
    rnd = random.Random(202)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.03, 0.03), horizon=(0.05, 0.12, 0.1), ground=(0.02, 0.03, 0.03), strength=1.0)
    k.ground(size=300, c1=(0.03, 0.05, 0.04), c2=(0.06, 0.08, 0.06), scale=0.4, bump=0.4, loc=(0, 0, -0.02))
    cam = (0.0, -9.0, 0.7)
    # stone slab path from the camera to the figure
    slab = k.mat_noise("slab", (0.025, 0.018, 0.015), (0.06, 0.045, 0.035), scale=3, rough=0.45, bump=0.5)
    S = []
    y = -8.0
    while y < 9:
        w = rnd.uniform(1.1, 1.6)
        for sx in (-1, 1):
            S.append(k.box(f"slab{len(S)}", (w, rnd.uniform(0.9, 1.3), 0.12), (sx * (w / 2 + 0.03) + rnd.uniform(-0.1, 0.1), y, 0.05),
                           slab, rot=(0, 0, rnd.uniform(-6, 6))))
        y += rnd.uniform(1.0, 1.4)
    k.tag(k.join(S, "path"), "path")
    rk = k.mat_noise("rock", (0.03, 0.04, 0.035), (0.08, 0.09, 0.07), scale=2, rough=0.8, bump=0.6)
    R = A3.rocks(k, (0, 14, 0), (14, 3), 12, r=(1.0, 2.6), m=rk, seed=3, name="ruin")
    R += A3.rocks(k, (-9, 6, 0), (3, 10), 8, r=(0.8, 1.8), m=rk, seed=4, name="lrock")
    R += A3.rocks(k, (9, 6, 0), (3, 10), 8, r=(0.8, 1.8), m=rk, seed=5, name="rrock")
    k.join(R, "rocks")
    # white wildflower clusters both sides of the path
    petal = k.mat("petal", (0.9, 0.93, 0.95), 0.4, emit=(0.75, 0.85, 0.85), emit_strength=0.6)
    stem = k.mat("stem", (0.04, 0.09, 0.05), 0.8)
    F, G = [], []
    for i in range(260):
        sx = rnd.choice((-1, 1))
        yy = rnd.uniform(-4, 9)
        x = sx * (1.7 + abs(rnd.gauss(0, 1.6)))
        z = rnd.uniform(0.15, 0.55)
        F.append(k.sphere(f"fl{i}", rnd.uniform(0.04, 0.08), (x, yy, z), petal, seg=8, scale=(1, 1, 0.6)))
        if i % 3 == 0:
            G.append(k.cyl(f"st{i}", 0.012, z, (x, yy, 0), stem, seg=4))
    k.tag(k.join(F, "flowers"), "flowers")
    k.join(G, "stems")
    k.grass((7, 4), (4, 6), n=900, h=(0.2, 0.45), m=stem, seed=2)
    k.grass((-7, 4), (4, 6), n=900, h=(0.2, 0.45), m=stem, seed=3)
    # Arjuna at the end of the path, arms flung out, black silhouette
    sil = k.emission("sil_black", (0.0, 0.0, 0.0), 1.0)
    h = k.hero("arjuna", (0, 8.6, 0.12), face=0, pose_name="stand", tag_name="arjuna")
    for s in "LR":
        arm(h, s, (0.95, 0, 0.3), (0.95, 0, 0.35), (0.95, 0, 0.4))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.set_mat(h.rig, sil)
    A3.no_hero_subsurf()
    # five hovering sigils: a big central one behind/above him, two flanking pairs
    gold = k.emission("sigil_gold", (1.0, 0.68, 0.22), 14)
    G = []
    for i, (x, z, r) in enumerate(((0, 5.4, 2.6), (-5.2, 4.4, 1.6), (5.2, 4.4, 1.6), (-3.0, 8.0, 1.3), (3.0, 8.0, 1.3))):
        c = (x, 11.5, z)
        G.append(A3.sigil(k, c, r, gold, face_to=cam, spokes=12 if i == 0 else 8, poly=8 if i == 0 else 6, name=f"sigil{i}"))
        k.light("POINT", c, color=(1.0, 0.62, 0.25), energy=2500 if i == 0 else 900, size=r)
    for o in G:
        k.tag(o, "sigils")
    # backlight spilling over the path and rimming the flowers
    k.light("SPOT", (0, 14, 2.5), color=(1.0, 0.65, 0.3), energy=500, size=1.0, target=(0, 2, 0), spot=60)
    k.motes((0, 9, 4), (9, 4, 4), n=160, color=(1.0, 0.75, 0.35), strength=4, seed=1)
    k.camera(cam, (0, 9, 3.1), lens=24)
    k.post(mist=(4, 22, (0.08, 0.2, 0.17), 0.6), bloom=0.9, bloom_threshold=0.9, vignette=0.35, saturation=1.05, contrast=8)
