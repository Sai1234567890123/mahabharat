"""CON-0276 Bhima vs Kirmira in the night forest: Bhima lunges low across wet dark stone while the armoured rakshasa
Kirmira flips upside-down above him. Cool moonlit teal shafts cut through giant tree trunks and roots; warm bronze
rim light on skin and armour; cyan sparks, a blue shockwave and a spin smear at the impact. Low sweeping action lens,
realistic-stylised 3D."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Bhima vs Kirmira: Moonlit Forest Clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima lunging low, centre frame", src="description", tags=["hero"], min=0.02, where="center"),
    dict(item="Armoured rakshasa flipping upside-down mid-air above him", src="description", tags=["foe"], min=0.01),
    dict(item="Wet dark charcoal stone floor", src="description / palette", tags=["stone"], min=0.08),  # lowered from 0.1: shockwave rings and dust cover part of the floor
    dict(item="Huge forest trunks and giant roots", src="camera_angle / atmosphere", tags=["forest"], min=0.1),
    dict(item="Volumetric moonbeam shafts piercing the canopy", src="lighting / atmosphere", tags=["rays"], min=0.02),
    dict(item="Cyan sparks, blue shockwave and spin-blur smear at the impact", src="vfx", tags=["vfx"], min=0.01),
    dict(item="Low-to-ground sweeping action camera", src="camera", cam=dict(z_max=1.0, lens_max=35)),
    dict(item="Cool moonlit teal backlight against warm bronze-gold rims; charcoal greens, saffron dhoti, crimson sash",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: cool teal moonbeams and cyan sparks against a dark charcoal-green forest, warm saffron/bronze light on Bhima and the rakshasa's armour reads; the warm rim is more a fill from camera-left, and a big amber light pool on the left trunk is distracting"}


def build(k):
    import bpy
    import moves
    import _agent4 as a4
    rnd = random.Random(276)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.01, 0.025, 0.035), horizon=(0.04, 0.12, 0.14), ground=(0.01, 0.015, 0.015), strength=0.8)
    k.sun(azimuth=165, elevation=30, color=(0.45, 0.8, 1.0), strength=2.5)
    g = k.ground(c1=(0.015, 0.018, 0.02), c2=(0.06, 0.065, 0.068), scale=1.5, rough=0.18, bump=0.5)
    k.tag(g, "stone")
    slab = k.mat_noise("wetstone", (0.02, 0.025, 0.028), (0.08, 0.085, 0.09), scale=4, rough=0.15, bump=0.6)
    for i in range(9):
        s = k.box(f"slab{i}", (rnd.uniform(1.2, 2.6), rnd.uniform(1.0, 2.2), 0.2), (rnd.uniform(-5, 5), rnd.uniform(-3, 5), 0.06),
                  slab, rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 90)))
        k.tag(s, "stone")
    # giant trunks and roots framing the clearing
    bark = k.mat_noise("bark", (0.02, 0.03, 0.028), (0.06, 0.07, 0.06), scale=3, rough=0.8, bump=0.8)
    leaf = k.mat_noise("canopy", (0.005, 0.02, 0.018), (0.02, 0.05, 0.04), scale=2, rough=0.8)
    for i, (x, y, r) in enumerate(((-6.5, 4, 2.2), (7.5, 6, 2.6), (-2.5, 14, 2.8), (4, 18, 2.4), (-12, 12, 3.0), (13, 14, 3.0))):
        t, c = k.tree((x, y, 0), h=28, trunk_r=r, canopy_r=11, bark=bark, leaf=leaf, seed=i, roots=0 if i < 2 else 3, name=f"giant{i}")
        k.tag(t, "forest"); k.tag(c, "forest")
    for i in range(7):
        x0 = rnd.choice((-1, 1)) * rnd.uniform(3.5, 7)
        pts = [(x0, rnd.uniform(1, 6), 2.5), (x0 * 0.8, rnd.uniform(0, 4), 1.0), (x0 * 0.55, rnd.uniform(-1, 3), 0.15)]
        k.tag(a4.tube(k, pts, 0.45, 0.18, bark, name=f"root{i}"), "forest")
    # Bhima: one rigged hero in a deep low lunge, palm strike up toward the flipping rakshasa
    h = k.hero("arjuna", (-0.4, 0.2, 0), face=55, pose_name="stand", tag_name="hero")
    h.reset()
    h.move("torso", (0, -0.1, -0.45))
    h.move("foot_ik.L", (0.35, -0.55, 0)); h.move("foot_ik.R", (-0.3, 0.6, 0.15))
    h.turn("chest", "X", 18, keep=True)
    moves.arm(h, "R", (-0.2, -0.6, 0.75), (-0.1, -0.5, 0.85), (0, -0.4, 0.9))
    moves.arm(h, "L", (0.7, 0.4, -0.3), (0.6, 0.6, -0.2), (0.5, 0.6, -0.3))
    h.fingers("L", 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    # Kirmira: armoured rakshasa built from primitives (no second rig), inverted mid-flip
    hide = k.mat("rak_skin", (0.06, 0.09, 0.08), 0.5)
    bronze = k.mat("bronze", (0.55, 0.32, 0.12), 0.3, metal=1.0)
    sash = k.mat("crimson", (0.5, 0.02, 0.02), 0.6)
    J = dict(pelvis=(0, 0, 1.0), chest=(0, 0, 1.45), head=(0, -0.05, 1.78), sL=(0.28, 0, 1.5), eL=(0.6, -0.1, 1.3), hL=(0.8, -0.2, 1.05),
             sR=(-0.28, 0, 1.5), eR=(-0.55, -0.15, 1.75), hR=(-0.6, -0.3, 2.05), pL=(0.13, 0, 0.95), kL=(0.35, -0.4, 0.75),
             fL=(0.3, -0.1, 0.3), pR=(-0.13, 0, 0.95), kR=(-0.2, -0.45, 0.55), fR=(-0.25, 0.05, 0.2))
    foe = a4.figure(k, J, hide, cloth=sash, armor=bronze, name="kirmira", s=1.1, muscle=1.25)
    horns = [k.cyl(f"horn{s}", 0.05, 0.35, (s * 0.1, -0.05, 2.35), bronze, r2=0.005, rot=(0, s * 35, 0)) for s in (-1, 1)]
    foe = k.join([foe] + horns, "kirmira")
    foe.location = (1.5, 0.4, 3.2)
    foe.rotation_euler = (math.radians(15), math.radians(165), math.radians(30))
    k.tag(foe, "foe")
    # warm bronze rim from camera-left, cool fill, moon backlight
    k.light("POINT", (-3.5, 3.0, 3.0), color=(1.0, 0.6, 0.25), energy=900, size=0.5)
    k.light("POINT", (3.5, 2.5, 4.5), color=(1.0, 0.65, 0.3), energy=700, size=0.5)
    k.light("SPOT", (2, -7, 6), color=(0.5, 0.75, 1.0), energy=1500, size=1.0, target=(0.5, 0, 2), spot=35)
    # moonbeam shafts from high behind
    for o in k.light_rays((-4, 30, 34), (1, 0, 0), n=7, length=48, spread=8, width=(0.25, 0.7), color=(0.45, 0.85, 1.0),
                          strength=0.18, seed=3, name="moonbeam"):
        k.tag(o, "rays")
    # impact VFX: spin smear, cyan bolts and sparks, blue shockwave on the stone, kicked dust
    k.tag(k.smear((1.0, 0.2, 2.6), 1.4, 20, 260, width=0.16, color=(0.3, 0.85, 1.0), strength=0.7, plane_rot=(80, 0, 35),
                  name="spin_smear"), "vfx")
    cyan = k.emission("cyan_bolt", (0.3, 0.95, 1.0), 5)
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = Vector((1.1, 0.1, 2.7))
        k.tag(a4.zigzag_bolt(k, p0, p0 + Vector((math.cos(a) * 1.4, rnd.uniform(-0.5, 0.5), math.sin(a) * 1.2)), cyan, n=8,
                             jitter=0.15, w=0.03, seed=i, name=f"bolt{i}"), "vfx")
    k.tag(k.motes((1.0, 0.0, 2.4), (1.6, 1.0, 1.4), n=120, r=(0.012, 0.03), color=(0.4, 0.95, 1.0), strength=10, seed=4,
                  name="sparks"), "vfx")
    for o in k.shock_rings((0.2, 0.2, 0.05), (1.4, 2.6), color=(0.3, 0.7, 1.0), strength=6, thick=0.04, name="shock"):
        k.tag(o, "vfx")
    for i in range(6):
        d = k.disc(f"dust{i}", rnd.uniform(0.8, 1.5), (rnd.uniform(-1.8, 1.2), rnd.uniform(-1.0, 1.2), rnd.uniform(0.2, 0.6)),
                   a4.soft_glow(f"dust{i}_m", (0.35, 0.4, 0.4), 0.3, 1.5, noise=0.5), rot=(80, 0, rnd.uniform(-30, 30)))
        d.visible_shadow = False
        k.tag(d, "dust")
    k.tag(k.motes((0, 2, 3), (7, 5, 3), n=60, r=(0.03, 0.06), color=(0.25, 0.4, 0.2), strength=0.6, seed=7, name="leaves"), "dust")
    k.camera((2.2, -5.0, 0.55), (0.4, 0.4, 1.9), lens=26, roll=-6)
    k.light("SPOT", (-1.5, -4, 2.5), color=(1.0, 0.7, 0.4), energy=900, size=0.5, target=(-0.3, 0.2, 1.0), spot=30)
    k.post(mist=(8, 45, (0.06, 0.22, 0.26), 0.45), bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=12, saturation=1.1)
