"""REF-0376 Krishna counsels Karna (vertical reel, live-action drama, monochrome dialogue half): an intimate eye-level
close-up of bearded Karna, anguished, listening, against a soft overcast cloudy sky, with Krishna's crowned head and
peacock-feather crown soft in the foreground edge, graded to silver-grey / charcoal B&W; a thin saturated gold
sun-outline glint on Karna's chest armour hints at the colour snap that follows."""
TITLE = "B&W close-up: Karna listening to Krishna under an overcast sky"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna close-up (CU/ECU dialogue portrait)", src="start_beats / shot_scale", tags=["karna"], min=0.18),
    dict(item="Krishna crowned, foreground over-the-shoulder", src="start_beats", tags=["krishna"], min=0.04),
    dict(item="Cloudy overcast sky behind", src="start_beats / lighting", tags=["sky"], min=0.1, where="upper_half"),
    dict(item="Glowing sun/kavach outline overlay on Karna's chest", src="vfx / blender_tasks", tags=["kavach_glow"], min=0.002),
    dict(item="Intimate eye-level close-up", src="camera_angle", cam=dict(lens_min=50, pitch_min=-8, pitch_max=8)),
    dict(item="Soft overcast diffused monochrome light", src="lighting", visual=True),
    dict(item="Silver-grey/charcoal palette, bittersweet spiritual mood", src="palette / atmosphere", visual=True),
]
VISUAL = {5: "pass: soft even overcast light on Karna's face and armour, gentle grey cloud bank behind, shallow depth of field",
          6: "partial: clean silver-grey/charcoal B&W; Karna reads stern rather than anguished, Krishna is only an out-of-focus shoulder/crown blur at the right (primitive, no second rig) and the kavach glint sits low on the belly"}


def build(k):
    import math, random
    import bpy
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.47, 0.5), horizon=(0.75, 0.76, 0.78), ground=(0.3, 0.3, 0.3), strength=1.2)
    k.ground(c1=(0.3, 0.28, 0.25), c2=(0.4, 0.38, 0.33), scale=1.0)
    ka = k.hero("karna", (0, 0, 0), face=-20, pose_name="tense_turn")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    ch = A.bone_world(ka, "chest")
    # overcast soft key from above-front, fill from the other side
    k.light("AREA", (1.5, -3, hd.z + 2.5), (1, 1, 1), 300, 4, target=tuple(hd))
    k.light("AREA", (-2.5, -2, hd.z), (1, 1, 1), 80, 4, target=tuple(hd))
    # cloud bank behind: soft grey blob layers on a backdrop plane
    cm = k.mat("cloud_grey", (0.7, 0.71, 0.73), 1.0)
    cl = [A.blobs(k, f"cloudbank{i}", (0, 60 + i * 15, 8 + i * 6), (60, 4, 4), 22, (4, 9), cm, seed=i, squash=(1.6, 1.0, 0.7))
          for i in range(3)]
    bk = A.gradient_emit("sky_card", (0.62, 0.63, 0.66), (0.32, 0.34, 0.37), strength=1.0, axis="Z", lo=-0.5, hi=0.5,
                         noise=0.25, noise_scale=2.0)
    sk = k.plane("sky_card", 300, 120, (0, 110, 40), bk, rot=(90, 0, 0))
    for o in cl + [sk]:
        k.tag(o, "sky")
    # Krishna: foreground shoulder + head + crown silhouette, soft (no second rig)
    skin = k.mat("krishna_skin", (0.18, 0.22, 0.3), 0.55)
    gold = k.mat("crown_gold", (0.85, 0.65, 0.3), 0.3, metal=1.0)
    cloth = k.mat("krishna_cloth", (0.8, 0.6, 0.2), 0.7)
    kx, ky = hd.x - 0.52, hd.y - 0.9
    K = [k.sphere("kr_head", 0.12, (kx, ky, hd.z - 0.02), skin, seg=20, scale=(0.9, 1.0, 1.2)),
         k.sphere("kr_shoulder", 0.25, (kx - 0.05, ky + 0.05, hd.z - 0.33), cloth, seg=20, scale=(1.4, 0.8, 0.6)),
         k.cyl("kr_crown", 0.11, 0.22, (kx, ky, hd.z + 0.1), gold, seg=20, r2=0.06),
         k.sphere("kr_finial", 0.04, (kx, ky, hd.z + 0.34), gold, seg=10)]
    feather = k.mat("feather", (0.1, 0.35, 0.3), 0.5)
    K.append(k.sphere("kr_feather", 0.06, (kx + 0.04, ky - 0.02, hd.z + 0.36), feather, seg=10, scale=(0.7, 0.3, 1.8)))
    kr = k.join(K, "krishna")
    kr.rotation_euler.z = math.radians(25)
    k.tag(kr, "krishna")
    # kavach glint: thin glowing sun-outline ring at Karna's chest (the hint of the colour half)
    cam = Vector((hd.x - 0.35, hd.y - 1.6, hd.z - 0.02))
    ring = k.halo(tuple(ch + Vector((0, -0.16, -0.02))), 0.09, color=(1.0, 0.75, 0.25), strength=6.0, face_to=tuple(cam), rings=2, rays=12,
                  name="kavach_sun")
    k.tag(ring, "kavach_glow")
    k.camera(tuple(cam), tuple(hd + Vector((0.05, 0, -0.08))), lens=60, dof_target=tuple(hd), fstop=2.0)
    k.post(saturation=0.0, contrast=14, vignette=0.3, grain=0.04, bloom=0.25, bloom_threshold=1.0)
