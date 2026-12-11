"""CON-0012 Fortress Parapet Cliffside Plunge (Kurukshetra, ChariotDuel). Anime cel look of REF-0004's sky-fall beat:
dark cliff/parapet mass on the left, a figure tumbling into a deep blue sky of white storm-cloud towers, sparks trailing.
REF-0004 is 16:9 but similarity.sheet_cells assumes 9:16 cells: TARGET_CELL (2, 6) is the tall grid column holding
the blue-sky fall (real 16:9 cell row 8, col 6)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Fortress Parapet Cliffside Plunge"
TARGET_CELL = (2, 6)
CHECKLIST = [
    dict(item="Dark sandstone parapet / battlement on the cliff edge", src="description / assets", tags=["parapet"],
         min=0.12, where="left"),
    dict(item="Defeated sentinel tumbling backward off it", src="description / animation", tags=["sentinel"], min=0.008),
    dict(item="Sweeping blue-grey storm clouds (storm sky dome)", src="description / assets", tags=["clouds"], min=0.12),
    dict(item="Falling sparks", src="lighting", tags=["sparks"], min=0.002),
    dict(item="Low upward cliff-edge tilt into negative sky space", src="camera", cam=dict(pitch_min=20, z_max=3)),
    dict(item="Deep blue sky vs near-black cliff, anime cel + bloom", src="style / palette", visual=True),
    dict(item="Dizzying vertical, tense plunge energy", src="story / vfx", visual=True),
]
VISUAL = {5: "pass: deep blue sky and pale cloud banks against a near-black cliff mass on the left, cel posterize + ink",
          6: "partial: steep upward tilt and the cliff give height, but the sentinel is small and low in frame, the "
             "parapet merlons are cut off by the top edge, sparks read as fat orange dashes, clouds are stacked "
             "pancakes rather than towering storm heads"}


def build(k):
    import math
    import _agent1 as A
    import _agent2 as B
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.16, 0.5), horizon=(0.3, 0.5, 0.85), ground=(0.1, 0.15, 0.3), strength=1.2)
    k.sun(azimuth=200, elevation=50, color=(0.9, 0.95, 1.0), strength=3.0)
    # storm-cloud towers, lit pale blue-white
    cl = []
    cl.append(B.solid_clouds((12, 38, 36), (10, 5, 10), n=12, r=(4, 8), c1=(0.45, 0.55, 0.8), c2=(0.85, 0.9, 1.0), seed=1,
                             name="cloudR", emit=0.5))
    cl.append(B.solid_clouds((-2, 48, 64), (18, 6, 8), n=12, r=(5, 9), c1=(0.35, 0.45, 0.75), c2=(0.75, 0.82, 0.95),
                             seed=2, name="cloudT", emit=0.4))
    cl.append(B.solid_clouds((16, 28, 18), (8, 4, 6), n=10, r=(3, 6), c1=(0.6, 0.7, 0.9), c2=(0.95, 0.97, 1.0), seed=3,
                             name="cloudB", emit=0.6))
    for o in cl:
        k.tag(o, "clouds")
    k.tag(B.speed_lines((4, 30, 20), n=30, spread=(14, 2, 18), length=(6, 16), dirn=(0.1, 0, 1), color=(0.7, 0.8, 1.0),
                        strength=1.5, seed=4, name="wind"), "clouds")
    # dark sandstone cliff + crenellated parapet on the left, rising out of frame
    sand = k.mat_noise("dark_sandstone", (0.06, 0.045, 0.04), (0.14, 0.1, 0.08), scale=1.5, rough=0.9, bump=0.6)
    par = [B.cliff_wall((-9, 8, -6), size=(8, 14, 50), m=sand, seed=5, name="cliff", strength=1.5)]
    par.append(k.box("wall_top", (2.5, 14, 2.0), (-4.6, 8, 19.5), sand))
    for i in range(7):
        par.append(k.box(f"merlon{i}", (1.4, 1.2, 1.4), (-4.4, 2.5 + 2.0 * i, 21.2), sand))
    for o in par:
        k.tag(o, "parapet")
    # the sentinel tumbling backward, head down, a little away from the wall
    h = k.hero("arjuna", (-0.2, 1.6, 6.6), face=20, pose_name="arms_raised", scale=1.15, tag_name="sentinel")
    h.rig.rotation_euler = (math.radians(150), math.radians(-25), math.radians(20))
    red = k.mat("tunic_red", (0.7, 0.05, 0.04), rough=0.5, emit=(0.8, 0.1, 0.05), emit_strength=0.5)
    k.tag(k.ribbon("sash", [(-0.2, 1.6, 6.2), (0.3, 1.8, 7.0), (0.2, 2.0, 7.9)], [0.18, 0.14, 0.02], red, up=(0, 1, 0)), "sentinel")
    sp = k.sword((1.0, 1.2, 5.2), 1.0, k.mat("steel", (0.9, 0.92, 1.0), 0.15, 1.0), rot=(30, 140, 0))
    k.tag(sp, "sentinel")
    k.light("AREA", (2, 2, 14), color=(0.8, 0.85, 1.0), energy=1500, size=3, target=(-0.2, 1.6, 6.0))
    # falling sparks streaking down past him
    sparks = A.embers(k, (0.0, 1.8, 5.0), (1.8, 0.8, 2.5), n=80, color=(1.0, 0.6, 0.2), strength=18, seed=6, name="sparks",
                      length=(0.3, 0.9), width=(0.03, 0.06), dir=(0.1, 0, -1), up=(0, 1, 0))
    k.tag(sparks, "sparks")
    k.camera((0.5, -4.0, 1.5), (-0.5, 9, 18), lens=24, roll=6)
    k.post(bloom=0.6, bloom_threshold=0.9, posterize=10, ink=0.8, vignette=0.25, saturation=1.15, contrast=8)
