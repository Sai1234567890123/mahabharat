"""CON-0347 Pashupata awakening at the Indrakila shrine (2D anime / cel-shaded sakuga): low-to-high wide up mossy stone
temple stairs at night, lined with warm amber lanterns; Arjuna stands on the top landing before the overgrown shrine
holding the glowing crescent Pashupata aloft, a blue sky bolt cracks down onto the shikhara and a horizontal golden
shockwave ring tears outward; dark mossy branches frame the top corners."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Pashupata awakening on the Indrakila shrine stairs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna on the temple stairs raising the divine weapon", src="description / story_purpose", tags=["arjuna"], min=0.006),
    dict(item="Mossy stepped stone temple stairs and shrine", src="description / required_assets", tags=["temple"], min=0.08),
    dict(item="Warm amber lanterns lighting the stairs", src="description / lighting", tags=["lanterns"], min=0.002),
    dict(item="Blue sky bolt and horizontal golden shockwave ring", src="vfx", tags=["bolt", "shock"], min=0.003),
    dict(item="Mossy tree branches bordering the frame", src="camera_plan", tags=["branches"], min=0.03, where="edges"),
    dict(item="Low-to-high wide framing up the stairs", src="camera_plan", cam=dict(z_max=3.0, pitch_min=8)),
    dict(item="Cool emerald-teal moonlit night broken by amber lanterns, overtaken by golden-white weapon radiance",
         src="lighting", visual=True),
    dict(item="Forest emerald, midnight blue, amber, crimson-gold, solar-gold blast; sacred, mystical", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: amber lanterns, a blue sky bolt striking the raised weapon and golden shockwave rings read, but the weapon aura renders as a big pale disc that washes out Arjuna (he reads small at its base) and the moonlit night shadows come out olive rather than emerald-teal",
          7: "partial: midnight blue sky, amber lanterns, gold rings and mossy stone are there and the shrine reads as sacred, but posterize pushes the moss to olive/khaki and the crimson-gold armour is lost in the aura glow"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(4)
    k.render_setup(samples=20, style="anime", exposure=0.3)
    k.world_sky(zenith=(0.01, 0.03, 0.09), horizon=(0.03, 0.14, 0.16), ground=(0.01, 0.03, 0.02), strength=0.8)
    k.sun(azimuth=200, elevation=35, color=(0.45, 0.8, 0.85), strength=1.6)
    k.ground(c1=(0.02, 0.06, 0.03), c2=(0.04, 0.1, 0.05), scale=0.5)
    stone = k.mat_noise("moss_stone", (0.06, 0.12, 0.08), (0.2, 0.24, 0.2), scale=3.0, rough=0.9, bump=0.4)
    moss = k.mat_noise("moss", (0.02, 0.14, 0.05), (0.08, 0.3, 0.1), scale=6.0, rough=1.0, bump=0.3)
    dstone = k.mat_noise("shrine_stone", (0.02, 0.05, 0.045), (0.07, 0.1, 0.09), scale=3.0, rough=0.9, bump=0.4)
    T = []
    # 12 steps climbing from y=0 to the landing at z=4.8
    for i in range(12):
        T.append(k.box(f"step{i}", (5.0, 0.8, 0.4 * (i + 1)), (0, 0.8 * i + 0.4, 0.2 * (i + 1)), stone))
    T.append(k.box("landing", (12, 8, 4.8), (0, 13.6, 2.4), stone))
    for s in (-1, 1):
        T.append(k.box(f"balustrade{s}", (0.7, 10, 1.2), (s * 2.85, 4.8, 0.6), stone, rot=(-31, 0, 0)))
        T[-1].location.z = 2.9
        T.append(k.box(f"wall{s}", (3, 10, 5.0), (s * 4.7, 5.0, 2.5), moss))
    # shrine: plinth, doorway box and a stepped shikhara, overgrown
    T.append(k.box("shrine_base", (6, 5, 3.2), (0, 14.5, 6.4), dstone))
    T.append(k.box("shrine_door", (1.6, 0.1, 2.2), (0, 11.95, 5.9), k.emission("door_glow", (1.0, 0.6, 0.2), 2.0)))
    T.append(k.spire((0, 14.5, 8.0), h=9.0, r=3.0, m=dstone, tiers=7, name="shikhara"))
    for o in T:
        k.tag(o, "temple")
    for s in (-1, 1):
        k.tag(A.blobs(k, f"moss_clumps{s}", (s * 4.4, 5, 4.8), (1.2, 4.5, 0.4), 10, (0.4, 0.9), moss, seed=2 + s,
                      squash=(1.4, 1.0, 0.5)), "temple")
    # amber lanterns on posts along both stair sides
    lm = k.emission("lantern_m", (1.0, 0.55, 0.15), 8.0)
    post_m = k.mat("lantern_post", (0.05, 0.03, 0.02), 0.8)
    for i, y in enumerate((0.6, 3.6, 6.6, 9.4)):
        z0 = min(4.8, 0.2 + 0.5 * y)
        for s in (-1, 1):
            k.cyl(f"lpost{i}{s}", 0.06, 1.4, (s * 3.0, y, z0 + 0.6), post_m, seg=6)
            k.tag(k.box(f"lantern{i}{s}", (0.32, 0.32, 0.45), (s * 3.0, y, z0 + 2.2), lm), "lanterns")
            k.light("POINT", (s * 3.0, y - 0.4, z0 + 2.2), color=(1.0, 0.55, 0.2), energy=400, size=0.3)
    # Arjuna on the top landing, weapon raised in both hands
    A.register_poses(k)
    h = k.hero("arjuna", (0, 10.6, 4.8), face=0, pose_name="arms_raised", tag_name="arjuna")
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    pL, pR = A.hand(h, "L"), A.hand(h, "R")
    c = (pL + pR) / 2
    c.z += 0.45
    # crescent Pashupata (golden-white arc) with its aura
    arc = k.smear(tuple(c), 0.9, 15, 165, width=0.22, color=(1.0, 0.9, 0.55), strength=6.0, plane_rot=(90, 0, 0), name="crescent")
    k.tag(arc, "shock")
    aura = k.halo(tuple(c), 1.6, color=(1.0, 0.8, 0.35), strength=4.0, face_to=(0, -3, 1.4), rings=1, name="aura")
    k.tag(aura, "aura")
    k.light("POINT", tuple(c), color=(1.0, 0.85, 0.5), energy=350, size=0.5)
    k.light("SPOT", (0, 3.0, 3.5), color=(1.0, 0.7, 0.35), energy=600, size=0.5, target=(0, 10.6, 5.8), spot=20)
    # horizontal golden shockwave ring tearing outward at landing level
    for o in k.shock_rings((0, 11, 5.6), (3.5, 6.5), color=(1.0, 0.78, 0.3), strength=4.0, thick=0.05, squash=1.0, name="shock"):
        k.tag(o, "shock")
    # blue sky bolt onto the shikhara
    bm = k.emission("bolt_m", (0.55, 0.8, 1.0), 10.0)
    k.tag(A.bolt(k, (-3.5, 9.0, 13.5), (c.x, c.y - 0.3, c.z + 0.9), 10, 0.6, bm, seed=5, name="bolt", w=0.3), "bolt")
    k.tag(A.bolt(k, (-9, 20, 14), (-3.0, 11.5, 10.5), 8, 0.6, bm, seed=9, name="bolt_b", w=0.25), "bolt")
    # dark jungle behind, mossy branches across the top corners
    leaf = k.mat("jungle_leaf", (0.01, 0.06, 0.03), 0.9)
    for s in (-1, 1):
        k.tag(A.blobs(k, f"jungle{s}", (s * 14, 22, 8), (6, 6, 6), 16, (2.5, 4.5), leaf, seed=7 + s), "temple")
    bark = k.mat_noise("bark", (0.03, 0.025, 0.02), (0.07, 0.08, 0.04), scale=8, rough=1.0)
    for s in (-1, 1):
        B = [A.beam(k, f"branch{s}", (s * 4.5, -1.0, 5.9), (s * 1.3, 0.0, 5.1), 0.2, 0.04, bark)]
        B.append(A.beam(k, f"twig{s}", (s * 2.4, -0.5, 5.3), (s * 2.0, -0.6, 4.3), 0.06, 0.02, bark))
        B.append(A.blobs(k, f"leaves{s}", (s * 2.9, -0.6, 5.4), (1.1, 0.35, 0.25), 12, (0.25, 0.5), leaf, seed=11 + s,
                         squash=(1.4, 1.0, 0.6)))
        B.append(A.blobs(k, f"hang_moss{s}", (s * 1.9, -0.5, 4.6), (0.4, 0.2, 0.4), 6, (0.08, 0.16), moss, seed=13 + s,
                         squash=(0.6, 0.6, 1.8)))
        for o in B:
            k.tag(o, "branches")
    k.tag(k.motes((0, 11, 6), (6, 4, 3), n=60, r=(0.03, 0.06), color=(1.0, 0.8, 0.4), strength=8.0, seed=3, name="sparks"), "shock")
    k.camera((0, -6.0, 2.5), (0, 10.6, 7.0), lens=50)
    k.post(mist=(25, 60, (0.03, 0.12, 0.13), 0.35), bloom=0.4, bloom_threshold=1.0, posterize=10, ink=0.8, vignette=0.3,
           saturation=1.15)
