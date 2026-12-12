"""CON-0114 lookdev showcase: medium close-up of Arjuna's sculpted torso at full draw, the sacred thread (yajnopavita)
draped from his left shoulder across the chest, warm bronze-amber chiaroscuro key and rim on a pure black background,
Gandiva glowing molten gold with star-flare sparkles running along the arrow shaft."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lookdev: Arjuna's Yajnopavita and the Golden Gandiva"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna's torso in close-up / medium close-up", src="original_shot_description / shot_scale", tags=["arjuna"], min=0.15),
    dict(item="Sacred thread draped across the chest", src="story_purpose", tags=["thread"], min=0.002),
    dict(item="Emissive golden bow arc and bowstring", src="vfx_elements", tags=["bow"], min=0.01),
    dict(item="Star-flare sparkles along the arrow shaft", src="vfx_elements", tags=["sparkles"], min=0.002),
    dict(item="Portrait / torso lens, slightly low hero angle", src="camera_angle", cam=dict(lens_min=50, pitch_min=0)),
    dict(item="Warm bronze-amber chiaroscuro key/rim on pure obsidian black", src="lighting / palette", visual=True),
    dict(item="Stylized-realistic sculpt detail with jewelry and gold accents (lookdev showcase)", src="art_style", visual=True),
]
VISUAL = {5: "pass: warm bronze key and amber rims carve the torso out of pure black; gold bow arc blazes", 6: "partial: stylized-realistic rig with crown, necklace and armour reads as lookdev, sacred thread visible across the chest; the dhoti is the rig's dark green, not saffron-terracotta, the star-flares are oversized, and no clay-to-final split is shown (single final pass)"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.004, 0.003, 0.002), ground=(0.0, 0.0, 0.0), strength=0.2)
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=-25, pose_name="bow_full_draw", scale=1.0)
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    bpy.context.view_layer.update()
    # sacred thread: ray-cast a diagonal from the left shoulder to the right hip onto the body surface
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    M = h.rig.matrix_world
    shL = M @ h.pb["upper_arm_fk.L"].head
    hipR = M @ h.pb["thigh_fk.R"].head if "thigh_fk.R" in h.pb else M @ h.pb["torso"].head
    fwd = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
    pts = []
    for i in range(17):
        t = i / 16
        p = shL.lerp(hipR + Vector((0, 0, 0.05)), t) + Vector((0, 0, 0.06 * (1 - t)))
        ok, loc, n, *_ = sc.ray_cast(dg, p + fwd * 1.5, -fwd)
        if ok:
            pts.append(loc + n * 0.012)
    if len(pts) >= 3:
        th = k.ribbon("yajnopavita", pts, [0.012] * len(pts), k.mat("thread_m", (0.95, 0.9, 0.75), 0.5), up=tuple(fwd))
        k.tag(th, "thread")
    # Gandiva glows molten gold
    k.set_mat(bow.obj, k.emission("gandiva_m", (1.0, 0.68, 0.2), 6))
    k.tag(bow.obj, "bow")
    grip = bow.grip_world(); sp = moves.bow_string_point(h)
    d = (grip - sp).normalized()
    tip = grip + d * 0.3
    k.tag(k.arrow(tuple(sp), tuple(tip), r=0.008, m=k.emission("arrow_m", (1.0, 0.75, 0.3), 3), head_m=k.emission("tip_m", (1, 0.85, 0.5), 20)), "sparkles")
    cam = (0.9, -2.4, 1.25)
    for i in range(6):
        p = sp.lerp(tip, (i + 0.5) / 6)
        k.tag(k.halo(tuple(p), 0.05 + 0.02 * (i % 2), color=(1.0, 0.9, 0.6), strength=25, face_to=cam, rays=8, rings=1, name=f"spark{i}"), "sparkles")
    k.tag(k.motes(tuple(sp.lerp(tip, 0.5)), (0.35, 0.1, 0.1), n=40, r=(0.004, 0.01), color=(1, 0.85, 0.5), strength=30, seed=2, name="sparkmotes"), "sparkles")
    # chiaroscuro: warm bronze key high front-left, strong amber rims from behind, faint cool-free black void
    k.light("AREA", (-1.6, -1.8, 2.6), color=(1.0, 0.72, 0.45), energy=220, size=0.8, target=(0, 0, 1.4))
    k.light("AREA", (1.4, 1.6, 2.0), color=(1.0, 0.55, 0.2), energy=420, size=0.6, target=(0, 0, 1.4))
    k.light("AREA", (-1.5, 1.5, 1.6), color=(1.0, 0.6, 0.25), energy=300, size=0.6, target=(0, 0, 1.4))
    k.light("POINT", tuple(grip), color=(1.0, 0.7, 0.25), energy=15, size=0.2)
    k.camera(cam, (0.1, 0, 1.3), lens=55, dof_target=(0, 0, 1.35), fstop=4.0)
    k.post(bloom=0.6, contrast=12, saturation=1.05, vignette=0.4)
