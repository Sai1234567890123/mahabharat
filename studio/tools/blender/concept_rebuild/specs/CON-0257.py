"""CON-0257 Patala cavern wrath (Bhima's mace strike framing): a warrior braced on a lava-cracked cavern floor thrusts a
golden gada straight at the lens, extreme low wide-angle foreshortening, molten amber and crimson lava underlight
against pitch-black obsidian walls, drifting embers, an emerald energy glint. No Hanuman rig exists: the Karna rig
stands in for the mace-wielder (see VISUAL)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Patala Cavern: Golden Gada Thrust at the Lens"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Divine warrior in a ferocious foreshortened hero pose", src="description / camera_plan", tags=["warrior"], min=0.05),
    dict(item="Golden gada thrusting directly toward the lens", src="camera_plan", tags=["gada"], min=0.03),
    dict(item="Pitch-black Patala cavern walls", src="lighting / atmosphere", tags=["cavern"], min=0.2),
    dict(item="Molten lava cracks underlighting the floor", src="lighting", tags=["lava"], min=0.05),
    dict(item="Drifting fire embers", src="lighting / required_assets (fire_ember_niagara)", tags=["embers"], min=0.002),
    dict(item="Extreme low-angle wide lens", src="camera_plan", cam=dict(z_max=0.8, pitch_min=8, lens_max=22)),
    dict(item="Molten gold, ember orange, blood crimson, bronze armour against obsidian-umber stone; emerald accent", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: lava-cracked floor glowing molten orange under a dark umber cavern, crimson rim glow, embers and emerald glints round a braced warrior (Karna rig stands in: no Panchmukhi Hanuman rig, no multiple heads/arms); the gada head nearest the lens blows out to a glowing orange orb, its shaft barely reads, and walls read dark red rather than pitch black"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(257)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.004, 0.002, 0.002), horizon=(0.02, 0.006, 0.004), strength=0.4)
    lava = a4.magma_mat(k, "lava_floor", strength=10.0, scale=1.6, width=0.05)
    fl = k.plane("floor", 60, 60, (0, 10, 0), lava)
    k.tag(fl, "lava")
    rock = k.mat_noise("obsidian_umber", (0.008, 0.006, 0.005), (0.05, 0.03, 0.02), scale=1.2, rough=0.5, bump=0.8)
    cv = []
    for i in range(16):
        a = math.radians(-20 + i * 230 / 15)
        r = rnd.uniform(7, 10)
        o = k.sphere(f"cave{i}", rnd.uniform(3.5, 5.5), (math.cos(a) * r, 3 + math.sin(a) * r, rnd.uniform(2, 7)), rock, seg=20,
                     scale=(1, 1, 1.8))
        k.displace(o, strength=1.0, size=1.2, seed=i)
        cv.append(o)
    roof = k.sphere("cave_roof", 14, (0, 4, 16), rock, seg=24, scale=(1.2, 1.2, 0.5))
    k.displace(roof, strength=1.5, size=2.0, seed=40)
    cv.append(roof)
    for i in range(14):
        cv.append(k.cyl(f"stal{i}", rnd.uniform(0.3, 0.8), rnd.uniform(2, 5), (rnd.uniform(-7, 7), rnd.uniform(2, 10), 10.5), rock, seg=7,
                        r2=0.05, rot=(180, 0, 0)))
    for o in cv:
        k.tag(o, "cavern")
    # the warrior, braced, lit from below by the lava
    k.hero("karna", (0, 0.6, 0), -10, "braced", tag_name="warrior")
    # golden gada thrust at the lens: shaft from his hands toward the camera, the great head nearest the lens
    gold = k.mat("gada_gold", (1.0, 0.62, 0.2), rough=0.25, metal=1.0)
    from mathutils import Vector
    A, B = Vector((0.4, 0.4, 1.2)), Vector((0.75, -0.65, 0.95))
    ax = (B - A).normalized()
    rot = ax.to_track_quat("Z", "Y").to_euler()
    sh = k.cyl("gada_shaft", 0.04, (B - A).length, (0, 0, 0), gold)
    sh.location, sh.rotation_euler = A, rot
    gd = [sh, k.sphere("gada_head", 0.27, tuple(B), gold, seg=24, scale=(1, 1, 1))]
    bd = k.torus("gada_band", 0.26, 0.035, tuple(B - ax * 0.15), gold)
    bd.rotation_euler = rot
    sp = k.cyl("gada_spike", 0.05, 0.2, (0, 0, 0), gold, r2=0.0)
    sp.location, sp.rotation_euler = B + ax * 0.22, rot
    gd += [bd, sp]
    for i in range(8):
        a = 2 * math.pi * i / 8
        gd.append(k.sphere(f"gada_stud{i}", 0.05, (B.x + math.cos(a) * 0.26, B.y, B.z + math.sin(a) * 0.26), gold, seg=8))
    for o in gd:
        k.tag(o, "gada")
    em = []
    em.append(k.motes((0, 1, 2.5), (6, 4, 3), n=420, r=(0.008, 0.02), color=(1.0, 0.45, 0.1), strength=14, seed=5, name="embers"))
    em.append(k.motes((0.6, 0.2, 1.3), (0.6, 0.4, 0.6), n=40, r=(0.01, 0.02), color=(0.2, 1.0, 0.45), strength=20, seed=6, name="emerald_glints"))
    for o in em:
        k.tag(o, "embers")
    k.light("AREA", (0, 0, 0.15), color=(1.0, 0.3, 0.06), energy=900, size=4, target=(0, 0.6, 2))
    k.light("POINT", (-2.5, 3.5, 2.5), color=(1.0, 0.08, 0.04), energy=500, size=1.0)
    k.light("SPOT", (1.5, -3.0, 3.0), color=(1.0, 0.75, 0.35), energy=300, size=0.3, target=(0.2, 0.4, 1.2), spot=35)
    k.camera((0.05, -1.95, 0.45), (-0.05, 0.6, 1.25), lens=18, dof_target=(0.4, 0, 1.0), fstop=8)
    k.post(mist=(6, 25, (0.08, 0.02, 0.01), 0.3), bloom=0.6, bloom_threshold=1.0, vignette=0.4, contrast=12, saturation=1.15)
