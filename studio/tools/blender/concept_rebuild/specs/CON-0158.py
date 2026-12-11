"""CON-0158 Bow-vs-blade close-quarters duel, Arjuna vs Karna (anime / cel-shaded sakuga, warm timber hall).
TARGET_CELL is in the true 10 x 10 grid of the landscape sheet (similarity.sheet_cells assumes 9:16 cells, so
build.py's vs_target_cell for this spec crops the wrong strip; specs/_agent3.py score gives the true-grid number)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Bow-vs-Blade Fraternal Duel in the Timber Hall"
TARGET_CELL = (3, 3)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Archer (Arjuna) at full bow draw", src="description / camera", tags=["arjuna"], min=0.03),
    dict(item="Swordsman (Karna) leaping in with a khanda blade", src="description / assets", tags=["karna", "sword"], min=0.0015),
    dict(item="Neon emerald/cyan blade smear trail across the frame", src="vfx", tags=["smear"], min=0.01),
    dict(item="Warm timber dojo-like hall interior behind the duel", src="style (lighting/palette)", tags=["hall"], min=0.25),
    dict(item="Dust motes in amber sunbeams", src="style vfx", tags=["motes", "beams"], min=0.001),
    dict(item="Low-angle tilted action framing", src="camera", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Key/rim contrast: amber key, cyan rim on dark slate armour", src="lighting", visual=True),
    dict(item="Cel-shaded painterly anime look", src="style", visual=True),
]
VISUAL = {6: "partial: amber window key + emerald smear/rim read; armour is not dark slate, frame darker than the reel's warm-bright dojo",
          7: "partial: posterize + ink gives cel bands, but 3D look, no hand-painted strokes; true-grid cell score 27.7 (light layout differs)"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=-0.15)
    # warm timber hall: floor boards, pillars, back wall with lattice windows
    wood = k.mat_noise("timber", (0.16, 0.08, 0.035), (0.3, 0.16, 0.07), scale=3.0, rough=0.6, bump=0.2)
    wall = k.mat_noise("plaster", (0.32, 0.2, 0.1), (0.45, 0.3, 0.16), scale=1.5, rough=0.9, bump=0.1)
    hall = k.hall(length=30, width=12, h=6, spacing=4, m=wood, wall_m=wall, arches=False, back_wall=True, roof=True, name="hall")
    for o in hall:
        k.tag(o, "hall")
    fl = k.plane("floor", 60, 60, (0, 0, 0), k.mat_noise("boards", (0.2, 0.11, 0.05), (0.34, 0.2, 0.09), scale=6, rough=0.35, bump=0.1))
    k.tag(fl, "hall")
    win = k.emission("window", (1.0, 0.78, 0.45), 6.0)
    for i, y in enumerate((5, 9, 13, 17)):
        w = k.plane(f"win{i}", 2.2, 3.0, (-8.69, y, 4.0), win, rot=(0, 90, 0))
        k.tag(w, "hall")
    # light: warm amber sun through the left windows, cool cyan rim from behind right
    k.world_sky(zenith=(0.25, 0.14, 0.07), horizon=(0.4, 0.24, 0.1), strength=0.3)
    k.sun(azimuth=-120, elevation=28, color=(1.0, 0.68, 0.35), strength=3.5)
    k.light("AREA", (-3, -6, 3), color=(1.0, 0.75, 0.5), energy=500, size=4, target=(0, 1, 1.2))
    k.light("SPOT", (3.5, 4.5, 3.0), color=(0.3, 1.0, 0.8), energy=900, size=0.5, target=(1.7, 1.0, 1.6), spot=22)
    beams = k.light_rays((-8.6, 13, 6), (2, 6, 0), n=7, length=9, spread=7, width=(0.15, 0.6), color=(1, 0.7, 0.4), strength=0.6, seed=2,
                         name="beam")
    for b in beams:
        k.tag(b, "beams")
    k.tag(k.motes((0, 1, 2.0), (3.5, 3, 1.6), n=220, r=(0.004, 0.011), color=(1, 0.8, 0.5), strength=8, seed=4), "motes")
    # heroes: Arjuna draws toward his left (+X) where Karna leaps in, blade raised
    arj = k.hero("arjuna", (-1.6, 0.6, 0), face=0, pose_name="stand")
    arj.reset(); moves.bow_draw(arj, 1.6); arj.key_all(bpy.context.scene.frame_current)
    bow = Bow.gandiva(); bow.attach(arj); bow.draw_to(moves.bow_string_point(arj), bpy.context.scene.frame_current)
    k.tag(bow.obj, "bow")
    kar = k.hero("karna", (1.7, 1.0, 0.55), face=-70, pose_name="sword_draw")
    kar.rig.rotation_euler.rotate_axis("X", math.radians(-12))
    bpy.context.view_layer.update()
    hand = kar.rig.matrix_world @ kar.pb["DEF-hand.R"].tail
    sw = k.sword(hand, length=1.25, m=k.mat("khanda", (0.75, 0.8, 0.85), 0.2, 1.0), rot=(0, -50, 0), name="khanda")
    k.tag(sw, "sword")
    # emerald/cyan sakuga smear sweeping from the blade across the frame, and a cobalt arrow trail
    s1 = k.smear((hand.x - 0.4, hand.y - 0.2, hand.z - 0.3), 1.0, 200, 20, width=0.2, color=(0.2, 1.0, 0.45), strength=9,
                 plane_rot=(80, 0, -15), name="smear1")
    s2 = k.smear((hand.x - 0.5, hand.y - 0.25, hand.z - 0.35), 0.85, 190, 40, width=0.09, color=(0.3, 0.85, 1.0), strength=12,
                 plane_rot=(80, 0, -15), name="smear2")
    trail = k.ribbon("arrow_trail", [(-1.0, 0.3, 1.45), (0.4, 0.5, 1.5), (1.2, 0.8, 1.55)], [0.0, 0.05, 0.02],
                     k.glow_falloff("trail_m", (0.25, 0.5, 1.0), 8, 0.8), up=(0, 1, 0))
    for o in (s1, s2, trail):
        k.tag(o, "smear")
    import _agent3; _agent3.no_hero_subsurf()
    k.camera((0.0, -3.4, 0.55), (0.1, 1.0, 1.45), lens=24, roll=-9)
    k.post(mist=(4, 22, (0.62, 0.4, 0.2), 0.55), bloom=0.7, bloom_threshold=0.8, posterize=14, ink=0.8, vignette=0.35,
           saturation=1.0, contrast=6)
