"""CON-0040 Shami Tree Weapon Awakening: twilight, near-black forest. Arjuna (back to camera) approaches a gnarled
ancient Shami tree on a low mound; the Pandavas' weapons are hidden in a cloth-wrapped bundle in its fork. Concentric
pale-gold and saffron energy rings pulse around the bundle, climb the trunk and ripple over the ground; low mist glows
with their light. Low push-in camera looking up. Palette: midnight indigo + gold/saffron (the concept text and the
REF-0014 note to move off neon magenta win over the style sheet's magenta/cyan)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shami Tree Weapon Awakening"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gnarled ancient Shami tree centred on its mound", src="description / assets (gnarled tree mesh)", tags=["shami_tree"], min=0.08, where="center"),
    dict(item="Arjuna approaching the tree", src="description", tags=["arjuna"], min=0.015),
    dict(item="Hidden weapons bundle in the branches above", src="description", tags=["weapons"], min=0.003),
    dict(item="Concentric pale-gold and saffron energy rings around the weapons and trunk", src="description / animation / assets (emissive torus)", tags=["rings"], min=0.01),
    dict(item="Ground-ripple light rings and glowing low mist", src="style vfx_elements / atmosphere", tags=["ground_rings", "mist"], min=0.003),
    dict(item="Slow low push-in camera looking up", src="camera_plan / style camera_angle", cam=dict(z_max=1.2, pitch_min=3, lens_max=35)),
    dict(item="Near-black twilight lit solely by the rising emissive rings through fog", src="lighting_plan / style lighting", visual=True),
    dict(item="Midnight indigo with pale gold and saffron glow, natural bark brown", src="description / palette", visual=True),
]
VISUAL = {6: "pass: near-black indigo night; the trunk, canopy underside, mound and Arjuna's back are lit only by the gold and saffron rings and their glow; fog is faked with glow cards so there is no real volumetric scatter", 7: "partial: midnight indigo sky with pale-gold and saffron rings reads right, but the lit canopy goes olive-yellow, the gnarled limbs read as straight spikes and the weapon bundle is small and hard to read inside the rings"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.035), horizon=(0.05, 0.045, 0.12), ground=(0.01, 0.01, 0.02), strength=1.0)
    k.ground(c1=(0.03, 0.03, 0.035), c2=(0.07, 0.06, 0.05), scale=0.5)
    soil = k.mat_noise("mound_m", (0.05, 0.04, 0.035), (0.12, 0.09, 0.06), scale=3, rough=0.95, bump=0.4)
    k.sphere("mound", 6.0, (0, 0, -4.6), soil, seg=32, scale=(1.3, 1.3, 1.0))

    bark = k.mat_noise("shami_bark", (0.06, 0.04, 0.03), (0.2, 0.13, 0.08), scale=6, rough=0.9, bump=0.8)
    leaf = k.mat_noise("shami_leaf", (0.02, 0.03, 0.015), (0.06, 0.07, 0.035), scale=8, rough=0.8, bump=0.4)
    wood, canopy = k.tree((0, 0, 1.2), h=9, trunk_r=0.75, canopy_r=6.5, bark=bark, leaf=leaf, seed=7, canopy_blobs=16, flat=0.45)
    k.tag(wood, "shami_tree"); k.tag(canopy, "shami_tree")
    # extra twisted gnarled limbs and buttress roots
    T = []
    for i, (ax, ay, L) in enumerate(((35, 20, 5.0), (-40, 10, 4.5), (20, -40, 4.0), (-25, -30, 4.2))):
        T.append(k.cyl(f"gnarl{i}", 0.35, L, (0, 0, 4.0 + 0.5 * i), bark, seg=8, r2=0.08, rot=(ax, ay, 0)))
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3
        T.append(k.cyl(f"buttress{i}", 0.3, 2.2, (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.3), bark, seg=8, r2=0.05,
                       rot=(math.degrees(math.sin(a)) * 1.1, -math.degrees(math.cos(a)) * 1.1, 0)))
    g = k.join(T, "gnarls")
    k.displace(g, 0.12, 0.6, 3)
    k.tag(g, "shami_tree")

    # hidden weapons: cloth-wrapped bundle lashed in the fork, bow tip and sword hilt poking out
    wz = 6.6
    cloth = k.mat("bundle_cloth", (0.42, 0.3, 0.2), 0.9)
    rope = k.mat("bundle_rope", (0.25, 0.18, 0.1), 0.9)
    W = [k.cyl("bundle", 0.32, 2.4, (-1.2, -0.3, wz - 0.2), cloth, seg=12, rot=(0, 75, 10))]
    for j in range(4):
        W.append(k.torus(f"lash{j}", 0.34, 0.03, (-0.95 + 0.45 * j, -0.3, wz - 0.1 + 0.1 * j), rope, rot=(0, 75, 10), seg=24, minor=5))
    W.append(k.bow((0.9, -0.3, wz + 0.4), h=1.8, m=k.mat("bow_wood", (0.3, 0.16, 0.06), 0.5), rot=(0, -60, 0), name="gandiva_tip"))
    W.append(k.sword((-1.4, -0.35, wz - 0.4), length=0.6, m=k.mat("hilt", (0.6, 0.45, 0.15), 0.3, metal=1.0), rot=(0, 160, 0)))
    for o in W:
        k.tag(o, "weapons")
    wc = Vector((-0.2, -0.3, wz))

    # concentric rings pulsing around the bundle (facing the camera), rising rings climbing the trunk
    cam = Vector((1.6, -12.5, 0.7))
    gold = k.emission("ring_gold", (1.0, 0.82, 0.48), 6.0)
    saff = k.emission("ring_saffron", (1.0, 0.45, 0.1), 6.0)
    R = []
    for i, rr in enumerate((0.9, 1.5, 2.2, 3.0)):
        t = k.torus(f"weapon_ring{i}", rr, 0.035 + 0.01 * i, (0, 0, 0), gold if i % 2 == 0 else saff, seg=96, minor=6)
        t.location = wc
        t.rotation_euler = (cam - wc).to_track_quat("Z", "Y").to_euler()
        R.append(t)
    for i, (z, rr) in enumerate(((1.6, 1.3), (2.8, 1.1), (4.0, 1.0), (5.2, 1.2))):
        R.append(k.torus(f"climb_ring{i}", rr, 0.04, (0, 0, z), saff if i % 2 == 0 else gold, seg=96, minor=6))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rings")
    halo = k.halo(tuple(wc), 1.4, color=(1.0, 0.65, 0.25), strength=1.2, face_to=tuple(cam), rings=0, name="weapon_glow")
    k.tag(halo, "rings")
    for p, c, e in ((wc + Vector((0, -1.2, 0)), (1.0, 0.75, 0.4), 250), (Vector((0, -1.6, 2.2)), (1.0, 0.5, 0.15), 700),
                    (Vector((0, -1.5, 4.6)), (1.0, 0.75, 0.4), 500)):
        k.light("POINT", tuple(p), color=c, energy=e, size=0.6)
    gr = k.shock_rings((0, 0, 1.25), [2.4, 3.6, 5.0], color=(1.0, 0.6, 0.2), strength=5.0, thick=0.04)
    for o in gr:
        k.tag(o, "ground_rings")
    # glowing low mist banks lit by the rings (soft glow cards, no volume)
    mist = A.cloud_cards(k, (0, -2, 0.8), (9, 5, 0.4), 14, r=(2.0, 4.0), c1=(0.12, 0.1, 0.3), c2=(0.6, 0.35, 0.15),
                         strength=0.25, seed=4, name="mist", squash=0.25, power=2.5)
    for o in mist:
        k.tag(o, "mist")
    # dark forest edge behind
    for i in range(9):
        x = -22 + 5.5 * i + (1.5 if i % 2 else 0)
        if abs(x) < 6:
            continue
        w2, c2 = k.tree((x, 14 + 3 * (i % 3), 0), h=12, trunk_r=0.5, canopy_r=4.5, bark=bark, leaf=leaf, seed=20 + i, canopy_blobs=8)

    # Arjuna approaching, back to camera, lit by the rings ahead
    k.hero("arjuna", (1.1, -8.0, 0), face=180 - 8, pose_name="stand")
    k.light("POINT", (1.1, -6.6, 1.9), color=(1.0, 0.6, 0.25), energy=120, size=0.5)

    k.camera(tuple(cam), (0, 0, 4.6), lens=26, dof_target=(1.1, -8.0, 1.4), fstop=5.6)
    k.post(bloom=0.5, bloom_threshold=0.9, vignette=0.35, mist=(8, 30, (0.06, 0.05, 0.12), 0.25), saturation=1.05, contrast=6)
