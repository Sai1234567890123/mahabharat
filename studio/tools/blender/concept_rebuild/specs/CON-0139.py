"""CON-0139 Real-world reference for Agneyastra / burning Khandava forest / Day 14 night-battle torchlight.
Live-action nocturnal documentary firelight: warrior swinging a giant blazing torch in a sweeping circular fire arc
over ember-strewn pitch-black night ground, dense ballistic spark streaks, and dim crowd silhouettes."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Nocturnal Torch Arc and Ember Physics Reference"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior swinging a giant wooden torch in mid-action", src="original_shot_description", tags=["performer"], min=0.025),
    dict(item="Sweeping incandescent fire arc and turbulent torch flame plume", src="lighting_plan / vfx_elements", tags=["fire_arc"], min=0.03),
    dict(item="Dense ballistic sparks and bouncing ground embers across night ground", src="style vfx_elements", tags=["embers"], min=0.008),
    dict(item="Distant dim crowd silhouettes rim-lit by firelight", src="style lighting", tags=["crowd"], min=0.015),
    dict(item="Eye-level / slight low-angle wide shot capturing full spark arc", src="camera_plan", cam=dict(lens_max=36, z_max=1.5)),
    dict(item="Extreme single-source practical firelight crushing night shadows to deep black", src="lighting_plan / style", visual=True),
]
VISUAL = {
    5: "partial: torch and fire arc are the only light and the night crushes to black; the arc clips mostly white with thin orange edges, and the rim-lit crowd barely reads against the dark",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    import _agent4 as a4

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.002, 0.003), horizon=(0.008, 0.004, 0.003), ground=(0.002, 0.002, 0.002), strength=0.5)
    # trampled earth plaza with ash and stones, catching the torchlight
    k.ground(size=250, c1=(0.03, 0.022, 0.016), c2=(0.09, 0.06, 0.04), scale=1.4, rough=0.75, bump=0.8)

    # performer swinging the blazing torch overhead
    dark_cloth = k.mat("night_warrior", (0.05, 0.03, 0.022), rough=0.5)
    h = k.hero("arjuna", (0.0, 0.2, 0.0), face=25, pose_name="slash_up", scale=1.0, silhouette=dark_cloth, tag_name="performer")
    hp, _ = A.hand_pos(h, "R")
    torch_tip = hp + Vector((-0.65, -0.15, 0.75))
    staff = k.cyl("torch_staff", 0.035, (torch_tip - hp).length, tuple(hp), k.mat("wood_t", (0.14, 0.08, 0.04), rough=0.7), seg=8)
    staff.rotation_euler = (torch_tip - hp).to_track_quat("Z", "Y").to_euler()
    k.tag(staff, "performer")

    # the sweep: a fading trail of flame licks behind the torch + the live plume climbing off the torch head
    arc_pts = [Vector((0.0, 0.1, 1.5)) + Vector((math.cos(math.radians(a)) * 1.55, 0.0, math.sin(math.radians(a)) * 1.35))
               for a in range(10, 125, 4)]
    arc_pts.append(torch_tip)
    FA = a4.fire_trail(k, arc_pts, 0.42, seed=139, name="fire_sweep")
    plume = [torch_tip + Vector((-0.08 * j + 0.04 * math.sin(j * 1.7), 0.0, 0.11 * j)) for j in range(10)]
    FA += a4.fire_trail(k, plume[::-1], 0.5, seed=140, name="torch_plume", strength=(7.0, 4.0, 2.2))
    FA.append(k.sphere("torch_core", 0.09, tuple(torch_tip), k.emission("core_w", (1.0, 0.82, 0.45), 10.0), seg=12))
    for o in FA:
        k.tag(o, "fire_arc")

    # sparks thrown off the swing (thin streaks) and embers bouncing on the ground
    em1 = A.embers(tuple(torch_tip + Vector((-0.8, 0, -0.2))), (1.8, 1.0, 1.0), n=90, color=(1.0, 0.5, 0.1), strength=6,
                   seed=139, streak=0.3, dirn=(-0.6, 0.1, -0.45), name="ballistic_sparks")
    em2 = A.embers((0.0, 0.6, 0.03), (3.5, 2.2, 0.02), n=160, color=(1.0, 0.36, 0.05), strength=5, seed=2,
                   streak=0.0, name="ground_embers")
    for o in (em1, em2):
        k.tag(o, "embers")

    # ring of onlookers close enough to catch a warm rim from the torch
    sil = k.mat("crowd_sil", (0.03, 0.022, 0.018), rough=0.45)
    cr = k.soldier_line(-6.5, 6.5, 5.0, 11, kind="krk_kaurava_soldier", m=sil, seed=139)
    for o in cr:
        k.tag(o, "crowd")

    # smoke haze that the torch light blooms in
    k.volume_box((16.0, 12.0, 5.0), (0.0, 3.0, 2.5), density=0.025, color=(0.6, 0.45, 0.35), anisotropy=0.4)

    # the only light is the fire
    k.light("POINT", tuple(torch_tip + Vector((0, -0.2, 0))), color=(1.0, 0.5, 0.12), energy=1800, size=0.35)
    k.light("POINT", (-0.6, 0.1, 2.4), color=(1.0, 0.38, 0.06), energy=500, size=0.8)

    k.camera((0.0, -5.2, 1.15), (0.0, 0.5, 1.55), lens=30)
    k.post(mist=(10, 65, (0.02, 0.01, 0.008), 0.3), bloom=0.5, bloom_threshold=0.95, contrast=16, saturation=1.1, vignette=0.4)
