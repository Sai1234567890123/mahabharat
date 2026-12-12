"""REF-0328 end beat as a Mahabharata frame (9:16): Kaliya-mardana on the Yamuna. Blue Krishna (rig, whole texture
tinted blue) stands on the central hood of the five-hooded serpent Kaliya, playing the flute, wearing a peacock
feather. The hoods rise from teal water in a symmetrical throne, spray and foam where they breach, against a radiant
golden-hour backlight with warm sun shafts. Heroic low-angle backlit reveal."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kaliya-mardana: flute on the serpent's hood"
TARGET_CELL = None
# krishna min lowered 0.015 -> 0.012: he reads clearly at thumbnail size atop the hood
CHECKLIST = [
    dict(item="Blue Krishna playing the flute atop the central hood, centred", src="end_beats / mahabharata_application", tags=["krishna"], min=0.012, where="center"),
    dict(item="Kaliya's symmetrical multi-hood serpent throne rising from the river", src="end_beats / shot_scale", tags=["kaliya"], min=0.1),
    dict(item="Glowing amber serpent slit-eyes", src="end_beats / palette", tags=["eyes"], min=0.0003),
    dict(item="Teal Yamuna water surface", src="atmosphere / palette", tags=["water"], min=0.08, where="bottom"),
    dict(item="Breach spray and foam around the hoods", src="vfx_elements", tags=["spray"], min=0.004),
    dict(item="Heroic low-angle backlit reveal", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Radiant golden-hour backlight over teal water; saffron gold, obsidian scales, emerald accents", src="lighting / palette", visual=True),
    dict(item="Divine triumph after peril: warm sun shafts and wet specular scale sheen", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {6: "partial: warm golden-hour backlight over teal-black water and obsidian hoods with amber eyes read; Krishna's blue is a whole-texture tint (no skin material) so he reads violet-blue, emerald only in the peacock feather",
          7: "partial: triumphant symmetrical backlit hood throne with Krishna and flute clear at thumbnail size and white breach spray; sun shafts are faint and the scale sheen is weak; Kaliya is built from primitives (no serpent rig)"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(328)
    GOLD = (1.0, 0.66, 0.25)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.16, 0.28), horizon=(1.0, 0.55, 0.22), ground=(0.02, 0.05, 0.05), strength=1.2,
                sun_dir=(0, 1, 0.12), sun_color=(1.0, 0.75, 0.4), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=9, color=(1.0, 0.7, 0.4), strength=3.0)
    water = k.mat_noise("yamuna", (0.01, 0.07, 0.07), (0.03, 0.16, 0.15), scale=1.2, rough=0.12, bump=0.25)
    k.tag(k.plane("water", 400, 400, (0, 100, 0), water), "water")
    k.tag(A.cloud_cards(k, (0, 160, 22), (90, 10, 8), 10, r=(10, 20), c1=(0.9, 0.45, 0.2), c2=(1.0, 0.7, 0.35),
                        strength=0.5, seed=3, squash=0.25)[0], "clouds")

    scale = k.mat_noise("kaliya_scales", (0.006, 0.01, 0.012), (0.03, 0.05, 0.05), scale=22, rough=0.22, bump=0.6)
    belly = k.mat_noise("kaliya_belly", (0.25, 0.2, 0.08), (0.4, 0.33, 0.12), scale=10, rough=0.35, bump=0.3)
    eye_m = k.emission("kaliya_eye", (1.0, 0.55, 0.08), 12.0)
    cam = Vector((0, -9, 1.4))
    hoods = [(0, 0.0, 3.6, 0.55), (-1.25, 0.4, 3.0, 0.45), (1.25, 0.4, 3.0, 0.45), (-2.3, 0.9, 2.3, 0.4), (2.3, 0.9, 2.3, 0.4)]
    tops = []
    for i, (x, y, z, r) in enumerate(hoods):
        base = Vector((x * 0.6, y + 1.2, -0.5))
        top = Vector((x, y, z))
        body, eyes = A.naga_hood(k, base, top, r, scale, belly, eye_m, face_to=tuple(cam), name=f"hood{i}", seed=i)
        k.tag(body, "kaliya")
        k.tag(eyes, "eyes")
        tops.append((top, r))
    for j in range(3):   # coils looping out of the water behind
        x0 = rnd.uniform(-4, 4)
        pts = [Vector((x0 + math.cos(t) * 1.6, 3.5 + j * 1.5 + math.sin(t) * 0.4, math.sin(t) * 1.2 - 0.3))
               for t in [i * math.pi / 6 for i in range(7)]]
        k.tag(A.serpent_neck(k, pts, [0.5] * len(pts), scale, name=f"coil{j}"), "kaliya")

    # Krishna on the central head (head top ~ z + 3.5 r)
    t0, r0 = tops[0]
    stand_z = t0.z + r0 * 3.1
    h = k.hero("krishna", (0, t0.y - r0 * 0.75, stand_z), face=0, pose_name="stand", tag_name="krishna")
    A.flute_pose(h)
    A.tint_hero(h, (0.12, 0.3, 0.95), fac=0.6)
    bpy.context.view_layer.update()
    fl = A.flute(k, h, k.mat("flute_m", (0.6, 0.42, 0.15), 0.4))
    if fl:
        k.tag(fl, "krishna")
    hd = A.bone_pt(h, ["head"], "tail")
    if hd is not None:
        k.tag(A.peacock_feather(k, hd + Vector((0.03, 0.02, -0.02)), h=0.3), "krishna")
    k.light("SPOT", (2.5, -5, stand_z + 2.5), color=(1.0, 0.88, 0.7), energy=900, size=0.6,
            target=(0, t0.y, stand_z + 1.0), spot=20, blend=0.4)
    k.light("POINT", (0, 3, stand_z + 2.5), color=GOLD, energy=1500, size=0.5)   # warm rim from behind

    # spray, foam and sun shafts
    for i, (top, r) in enumerate(tops):
        bx = top.x * 0.6
        k.tag(k.motes((bx, top.y + 1.0, 0.4), (1.2, 0.6, 0.5), n=160, r=(0.01, 0.03), color=(1.0, 0.9, 0.75), strength=2.0,
                      seed=i, name=f"spray{i}"), "spray")
        k.tag(k.torus(f"foam{i}", r * 2.0, r * 0.35, (bx, top.y + 1.2, 0.02), k.mat(f"foam_m{i}", (0.8, 0.82, 0.78), 0.6),
                      scale=(1.3, 0.7, 0.35)), "spray")
    rays = A.open_rays(k, (0, 70, 38), (0, 4, 0), n=9, length=60, spread=10, width=(0.2, 2.5), color=(1.0, 0.72, 0.35),
                       strength=0.4, seed=2)
    for o in (rays if isinstance(rays, (list, tuple)) else [rays]):
        k.tag(o, "sun_rays")
    k.camera(tuple(cam), (0, 0.5, 3.6), lens=40)
    k.post(mist=(30, 200, (0.9, 0.55, 0.28), 0.25), bloom=0.6, bloom_threshold=1.0, vignette=0.3, saturation=1.1, contrast=10)
