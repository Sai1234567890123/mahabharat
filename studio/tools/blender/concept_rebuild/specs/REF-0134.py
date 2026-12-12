"""REF-0134 clay-pass look-dev breakdown, as a Mahabharata shot: the night Ghatotkacha towers over the Kaurava camp,
roaring among the gate towers, seen from a low monumental angle. A diagonal before/after wipe splits the frame: top-left
is the final comp (soot-black forms with fiery orange rim and magma sparks from his breath), bottom-right is the matte
white-grey clay Detail Lighting pass under a cool blue-white key. Green motion-tracker gizmos sit on the figure."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ghatotkacha Clay Pass Breakdown"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental roaring giant (Ghatotkacha) filling the frame", src="camera_angle / shot_scale", tags=["giant"], min=0.08, where="center"),
    dict(item="City / camp towers around him", src="camera_angle", tags=["towers"], min=0.12),
    dict(item="Green motion-tracking gizmos", src="vfx_elements", tags=["trackers"], min=0.002),
    dict(item="Glowing magma / fire breath sparks", src="vfx_elements", tags=["sparks"], min=0.003),
    dict(item="Low-angle upward hero shot", src="camera_angle", cam=dict(z_max=2.5, pitch_min=10)),
    dict(item="Diagonal before/after wipe: fiery orange rim on soot black vs cool blue-white matte clay pass", src="start_beats / lighting / blender_tasks", visual=True),
    dict(item="Fiery orange, soot black, steel blue-grey, matte clay white; smoky night vs crisp misty clay mood", src="palette / atmosphere", visual=True),
]
VISUAL = {
    5: "pass: clean diagonal wipe through the giant: top-left soot-black forms with orange fire rim and sparks, bottom-right matte white-grey clay under a cool key",
    6: "partial: orange, soot black, clay white and blue-grey all read; the giant is the Karna rig scaled 10x (no rakshasa rig), so he reads as a huge man, and the roar does not show at this size",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(134)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.4, 0.48), horizon=(0.5, 0.55, 0.62), ground=(0.2, 0.2, 0.22), strength=0.6)
    k.sun(azimuth=25, elevation=40, color=(0.85, 0.92, 1.0), strength=3.0, angle=3.0)
    split = A.split_mat("split_m", clay=(0.8, 0.8, 0.82), lit=(0.035, 0.03, 0.03), rim=(1.0, 0.4, 0.08), rim_strength=4.0, rim_power=4.0)
    gnd = k.plane("floor", 400, 400, (0, 0, -0.02), split)
    k.tag(gnd, "ground")
    # the giant: Karna rig scaled ~10x as a clay shape stand-in (no rakshasa rig exists)
    h = k.hero("karna", (0, 16, 0), face=0, pose_name="arms_wide", scale=10.0, tag_name="giant")
    try:   # roar
        h.keys({"jaw_open": 1.0, "mouth_wide": 0.6})
    except Exception:
        pass
    A.reskin_hero(h, split)
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation.copy()
    # towers of the camp / city around him
    k.tag(k.city_blocks((0, 40), (55, 30), n=70, h=(8, 24), m=split, seed=4, avoid=[(0, 16, 11), (0, 2, 12)], name="towers"), "towers")
    # backdrop with the same wipe: smoky red-black night vs misty blue-grey
    k.plane("backdrop", 600, 300, (0, 160, 100), A.split_emission("bd_m", a=(0.5, 0.57, 0.66), b=(0.09, 0.03, 0.02), sa=1.0, sb=1.0), rot=(90, 0, 0))
    # magma breath sparks streaming from the mouth, toward the upper left
    k.tag(A.embers((head.x - 6.5, head.y - 1.0, head.z + 2.5), (3.0, 2.0, 2.5), n=260, color=(1.0, 0.45, 0.08), strength=30,
                   seed=3, name="sparks", streak=1.8, dirn=(-0.8, -0.2, 0.5)), "sparks")
    k.tag(k.sphere("breath_core", 1.3, (head.x - 2.6, head.y - 1.2, head.z + 0.9), k.glow_falloff("breath_m", (1.0, 0.5, 0.12), 1.5, 1.6), seg=16), "sparks_glow")
    # green tracker gizmos: square brackets with a cross, facing the camera
    gm = k.emission("trk_m", (0.15, 1.0, 0.25), 6)
    T = []
    W = lambda b: (h.rig.matrix_world @ h.pb[b].matrix).translation
    pts = [tuple(W(b) + Vector((0, -2.0, 0))) for b in ("head", "hand_fk.L", "hand_fk.R", "chest", "foot_ik.L", "foot_ik.R")] + [(-14, 30, 14), (16, 28, 12)]
    for i, (x, y, z) in enumerate(pts):
        s = 0.9
        for j, (dx, dz, sx, sz) in enumerate(((0, s, 2 * s, 0.08), (0, -s, 2 * s, 0.08), (s, 0, 0.08, 2 * s), (-s, 0, 0.08, 2 * s),
                                              (0, 0, 0.6 * s, 0.06), (0, 0, 0.06, 0.6 * s))):
            T.append(k.box(f"trk{i}_{j}", (sx, 0.05, sz), (x + dx, y, z + dz), gm))
    k.tag(k.motes((head.x - 6.5, head.y - 1.0, head.z + 2.5), (3.0, 2.0, 2.5), n=110, r=(0.1, 0.25), color=(1.0, 0.5, 0.1), strength=20, seed=5, name="sparks_big"), "sparks")
    trk = k.join(T, "trackers"); trk.visible_shadow = False
    k.tag(trk, "trackers")
    # cool fill from the camera side so the clay half reads sculptural
    k.light("AREA", (-10, -14, 8), color=(0.8, 0.88, 1.0), energy=6000, size=10, target=(0, 22, 10))
    k.camera((1.5, -9.0, 1.4), (0, 16, 10.5), lens=22)
    k.post(bloom=0.4, vignette=0.25, saturation=1.05, contrast=12)
