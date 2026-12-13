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

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.01, 0.014), horizon=(0.045, 0.02, 0.012), ground=(0.01, 0.008, 0.008), strength=0.7)

    k.ground(size=250, c1=(0.02, 0.015, 0.012), c2=(0.05, 0.03, 0.02), scale=0.45, rough=0.82, bump=0.4)

    # Central performer swinging blazing torch overhead
    dark_cloth = k.mat("night_warrior", (0.04, 0.028, 0.022), rough=0.55)
    h = k.hero("arjuna", (0.0, 0.2, 0.0), face=25, pose_name="slash_up", scale=1.0, silhouette=dark_cloth, tag_name="performer")
    hp, _ = A.hand_pos(h, "R")
    torch_tip = hp + Vector((-0.65, -0.15, 0.75))
    staff = k.cyl("torch_staff", 0.03, (torch_tip - hp).length, tuple(hp), k.mat("wood_t", (0.14, 0.08, 0.04), rough=0.7), seg=8)
    staff.rotation_euler = (torch_tip - hp).to_track_quat("Z", "Y").to_euler()
    k.tag(staff, "performer")

    # Sweeping circular fire arc + turbulent torch flame plume
    FA = A.flame_ribbon([tuple(torch_tip), tuple(torch_tip + Vector((-0.4, 0.0, 0.35))),
                         tuple(torch_tip + Vector((-0.75, 0.1, 0.75)))], 0.45, name="torch_plume", up=(0, 1, 0))
    arc_pts = [Vector((0.0, 0.1, 1.5)) + Vector((math.cos(math.radians(a)) * 1.55, 0.0, math.sin(math.radians(a)) * 1.35))
               for a in range(15, 195, 15)]
    FA += A.flame_ribbon(arc_pts, 0.34, name="fire_sweep", up=(0, 1, 0))
    FA.append(k.sphere("torch_core", 0.14, tuple(torch_tip), k.emission("core_w", (1.0, 0.94, 0.6), 28.0), seg=12))
    for o in FA:
        k.tag(o, "fire_arc")

    # Dense ballistic sparks & bouncing ground embers
    em1 = A.embers(tuple(torch_tip), (3.4, 1.8, 1.8), n=280, color=(1.0, 0.56, 0.1), strength=26, seed=139,
                   streak=0.22, dirn=(-0.6, 0.1, -0.45), name="ballistic_sparks")
    em2 = A.embers((0.0, 0.4, 0.12), (4.5, 2.8, 0.1), n=180, color=(1.0, 0.42, 0.06), strength=22, seed=2,
                   streak=0.0, name="ground_embers")
    for o in (em1, em2):
        k.tag(o, "embers")

    # Dim crowd silhouettes rim-lit by the firelight
    sil = k.silhouette_mat("crowd_sil", (0.02, 0.015, 0.015))
    cr = k.soldier_line(-9.0, 9.0, 8.5, 14, kind="krk_kaurava_soldier", m=sil, seed=139)
    for o in cr:
        k.tag(o, "crowd")

    # Practical firelight source
    k.light("POINT", tuple(torch_tip + Vector((0, -0.2, 0))), color=(1.0, 0.52, 0.12), energy=950, size=0.35)
    k.light("POINT", (0.0, -0.4, 1.2), color=(1.0, 0.42, 0.08), energy=280, size=0.6)

    k.camera((0.0, -5.2, 1.15), (0.0, 0.5, 1.55), lens=30)
    k.post(mist=(10, 65, (0.04, 0.02, 0.015), 0.35), bloom=0.85, contrast=16, saturation=1.18, vignette=0.35)
