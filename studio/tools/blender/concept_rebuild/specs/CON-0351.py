"""CON-0351 Iris portal into the dark sanctum (2D anime outer frame -> photoreal sanctum): over-the-shoulder of
bare-chested Arjuna (devotee) on a reflective teal water walkway, facing a dead-centre symmetrical tiered granite
gopuram; in its doorway a glowing circular iris portal opens onto a pitch-black garbhagriha where a dark-stone deity
idol with gold crown and ornaments is lit only by flickering saffron oil lamps. Outer world: teal-cyan anime daylight
and ochre; inner world: pitch black and blazing lamp gold. (Deity is a generic Vishnu-form idol from primitives.)"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Iris portal from the gopuram into the lamp-lit sanctum"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dead-centre symmetrical tiered granite gopuram", src="description / required_assets", tags=["gopuram"], min=0.12),
    dict(item="Circular iris-portal ring in the doorway", src="vfx / description", tags=["iris"], min=0.004),
    dict(item="Dark sanctum idol with gold reliefs lit by oil lamps", src="description / lighting", tags=["idol", "lamps"], min=0.001),
    dict(item="Over-the-shoulder devotee (bare-chested Arjuna) facing the gopuram", src="camera_plan", tags=["arjuna"], min=0.03),
    dict(item="Reflective teal water walkway", src="description / camera_plan", tags=["water"], min=0.08),
    dict(item="Eye-level symmetrical framing", src="camera_plan", cam=dict(z_max=2.6, pitch_max=12, pitch_min=-12)),
    dict(item="Teal-green anime daylight outside, low-key orange oil-lamp chiaroscuro in pitch darkness inside",
         src="lighting", visual=True),
    dict(item="Anime teal-cyan and ochre, weathered granite grey, pitch-black void, blazing saffron lamp gold; pilgrimage awe",
         src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: teal anime sky and water outside against a pitch-black doorway where saffron lamps light a dark idol with gold aureole reads as the two-world transition; but the tiered gopuram is blocky (boxes, no sculpted deities) and the exterior is sunny rather than overcast grey",
          7: "partial: teal-cyan, ochre, granite grey, pitch black and lamp gold are all present, and the dead-centre iris framing gives the darshan awe; the rig is armoured with a quiver (no bare-chested Arjuna asset), and posterize flattens the granite to grey bands"}


def build(k):
    import math
    import bpy
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.05, 0.35, 0.42), horizon=(0.45, 0.8, 0.75), ground=(0.1, 0.2, 0.2), strength=0.7)
    k.sun(azimuth=25, elevation=40, color=(1.0, 0.92, 0.8), strength=2.4)
    k.ground(c1=(0.35, 0.28, 0.14), c2=(0.5, 0.4, 0.2), scale=0.5, loc=(0, 0, -0.3))
    granite = k.mat_noise("granite", (0.4, 0.38, 0.34), (0.58, 0.55, 0.5), scale=5.0, rough=0.8, bump=0.35)
    ochre = k.mat_noise("ochre_stone", (0.55, 0.38, 0.15), (0.7, 0.5, 0.22), scale=4.0, rough=0.8, bump=0.2)
    # walkway and reflecting pools
    water = k.mat("teal_water", (0.02, 0.25, 0.25), 0.04, spec=0.8)
    k.tag(k.plane("pool", 40, 40, (0, 15, -0.1), water), "water")
    for o in (k.box("walk", (2.6, 30, 0.3), (0, 12, 0.0), ochre),):
        k.tag(o, "walkway")
    # gopuram: base with doorway + stacked tapering tiers + barrel crown, centred on x=0
    G = [k.box("gp_base_l", (4.5, 6, 7), (-4.25, 28, 3.5), granite), k.box("gp_base_r", (4.5, 6, 7), (4.25, 28, 3.5), granite),
         k.box("gp_lintel", (4, 6, 2.0), (0, 28, 6.0), granite)]
    w, z = 13.0, 7.0
    for i in range(7):
        th = 2.2 - i * 0.12
        G.append(k.box(f"gp_tier{i}", (w, 5.2 - i * 0.4, th), (0, 28, z + th / 2), granite if i % 2 == 0 else ochre))
        G.append(k.box(f"gp_ledge{i}", (w + 0.5, 5.6 - i * 0.4, 0.25), (0, 28, z + th), granite))
        for sx in (-1, 1):
            for j in range(3):
                G.append(k.box(f"gp_niche{i}_{sx}_{j}", (0.5, 0.3, th * 0.6), (sx * (w / 2 - 0.8 - j * 1.6), 25.3 + i * 0.2, z + th / 2),
                               k.mat("niche_dark", (0.05, 0.06, 0.06), 0.9)))
        z += th
        w -= 1.3
    G.append(k.cyl("gp_crown", 1.4, w + 0.6, (-(w + 0.6) / 2, 28, z + 0.6), ochre, seg=20, rot=(0, 90, 0)))
    for x in (-(w / 2) + 0.4, 0, w / 2 - 0.4):
        G.append(k.cyl(f"kalasha{x:.1f}", 0.25, 1.2, (x, 28, z + 1.8), k.mat("kalasha_gold", (0.9, 0.6, 0.2), 0.3, metal=1.0), r2=0.05))
    for o in G:
        k.tag(o, "gopuram")
    # dark sanctum through the doorway
    void = k.mat("void", (0.003, 0.003, 0.003), 1.0)
    k.box("sanctum_back", (8, 0.5, 8), (0, 36, 4), void)
    for sx in (-1, 1):
        k.box(f"sanctum_side{sx}", (0.5, 8, 8), (sx * 2.0, 33, 4), void)
    k.box("sanctum_roof", (5, 8, 0.5), (0, 33, 5.2), void)
    # idol: dark stone standing deity with gold crown and ornaments
    dark = k.mat("idol_stone", (0.03, 0.03, 0.035), 0.35, spec=0.7)
    gold = k.mat("idol_gold", (1.0, 0.65, 0.2), 0.25, metal=1.0)
    I = [k.box("idol_plinth", (1.6, 1.0, 0.6), (0, 34.5, 0.3), dark),
         k.cyl("idol_legs", 0.35, 1.4, (0, 34.5, 0.6), dark, r2=0.3),
         k.sphere("idol_torso", 0.42, (0, 34.5, 2.35), dark, scale=(1.0, 0.7, 1.3)),
         k.sphere("idol_head", 0.25, (0, 34.5, 3.1), dark),
         k.cyl("idol_crown", 0.24, 0.8, (0, 34.5, 3.3), gold, r2=0.08),
         k.torus("idol_necklace", 0.32, 0.05, (0, 34.25, 2.6), gold, rot=(70, 0, 0), seg=32, minor=6),
         k.box("idol_namam", (0.12, 0.02, 0.22), (0, 34.24, 3.12), k.emission("namam_white", (1, 0.95, 0.9), 2.0)),
         k.torus("idol_aureole", 1.2, 0.07, (0, 34.9, 2.4), gold, rot=(90, 0, 0), seg=48, minor=6)]
    for sx in (-1, 1):
        I.append(k.cyl(f"idol_arm{sx}", 0.1, 1.0, (sx * 0.55, 34.5, 1.8), dark, r2=0.08))
        I.append(k.torus(f"idol_chakra{sx}", 0.2, 0.04, (sx * 0.75, 34.4, 3.0), gold, rot=(90, 0, 0), seg=24, minor=5))
    idol = k.join(I, "idol")
    idol.scale = (1.5, 1.5, 1.5)
    idol.location = (0, 34.5 * (1 - 1.5), 0)   # scale about the plinth (joined origin is the world origin)
    k.tag(idol, "idol")
    # oil lamps (two tiers of flames) flanking the idol
    flame = k.emission("lamp_flame", (1.0, 0.55, 0.12), 12.0)
    for sx in (-1, 1):
        for j, zz in enumerate((0.8, 1.5, 2.2, 2.9)):
            f = k.sphere(f"lamp{sx}{j}", 0.15, (sx * (1.2 + 0.1 * j), 33.6, zz), flame, seg=8, scale=(0.8, 0.8, 1.8))
            f.visible_shadow = False
            k.tag(f, "lamps")
        k.light("POINT", (sx * 1.0, 33.8, 1.3), color=(1.0, 0.5, 0.12), energy=250, size=0.15)
    for j in range(5):   # floor row of aarti lamps before the idol
        f = k.sphere(f"lamp_row{j}", 0.13, (-1.0 + j * 0.5, 32.8, 0.25), flame, seg=8, scale=(0.8, 0.8, 1.8))
        f.visible_shadow = False
        k.tag(f, "lamps")
    # carved pilasters and bands on the gopuram base face
    relief = k.mat_noise("relief_stone", (0.25, 0.24, 0.22), (0.42, 0.4, 0.36), scale=12.0, rough=0.85, bump=0.6)
    for sx in (-1, 1):
        for j in range(4):
            k.tag(k.box(f"pilaster{sx}{j}", (0.45, 0.4, 6.6), (sx * (2.4 + j * 1.15), 24.85, 3.3), relief), "gopuram")
        for zz in (1.2, 3.4, 5.6):
            k.tag(k.box(f"band{sx}{zz}", (4.5, 0.5, 0.3), (sx * 4.25, 24.8, zz), relief), "gopuram")
    # iris portal ring in the doorway (glow + hard ring)
    k.tag(k.torus("iris_ring", 1.9, 0.07, (0, 25.0, 2.6), k.emission("iris_m", (1.0, 0.8, 0.4), 6.0), rot=(90, 0, 0), seg=96,
                  minor=8), "iris")
    k.tag(k.torus("iris_halo", 1.9, 0.3, (0, 25.05, 2.6), k.glow_falloff("iris_glow", (1.0, 0.7, 0.3), 1.2, 1.5), rot=(90, 0, 0),
                  seg=96, minor=10), "iris_glow")
    # Arjuna, back to camera, OTS on the walkway
    h = k.hero("arjuna", (1.1, 8.6, 0.15), face=185, pose_name="stand", tag_name="arjuna")
    A.no_hero_subsurf()
    k.camera((0.4, 6.0, 1.75), (0.0, 28, 5.0), lens=30)
    k.post(bloom=0.35, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.3, saturation=1.1, contrast=8)
