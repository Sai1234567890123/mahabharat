"""CON-0190 LOOK: nocturnal palace intrigue in Hastinapura (Vidura in the tiled corridor). Over-the-shoulder medium
close-up: a soft, out-of-focus dark shoulder plane in the left foreground frames a lone figure (Arjuna rig standing in
for Vidura) in a narrow emerald-tiled palace corridor. Night grade: deep midnight cyan-teal wash, slate indigo shadows,
diagonal window-slat gobo stripes across wall and figure, shallow rack-focus blur and a vignette. 2D anime / 2.5D
motion-comic look (anime style + posterize + ink)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Corridor Intrigue: Over Shakuni's Shoulder"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone figure standing in the corridor, medium close-up", src="description", tags=["hero"], min=0.06),
    dict(item="Blurred dark foreground shoulder plane framing the left side", src="description / vfx", tags=["shoulder"],
         min=0.06, where="left"),
    dict(item="Narrow corridor with emerald / mint tiled walls and floor", src="description / palette", tags=["tiles"], min=0.15),
    dict(item="Diagonal window-slat gobo light (slatted window)", src="lighting", tags=["slats"], min=0.004),
    dict(item="Over-the-shoulder medium close-up with shallow depth of field", src="camera / vfx",
         cam=dict(lens_min=45, dof=True)),
    dict(item="Moody nocturnal teal/cyan shadow wash with diagonal slat shadows; midnight teal, slate indigo, shadowed "
              "emerald tiles, desaturated skin", src="lighting palette", visual=True),
    dict(item="Noir 2.5D motion-comic look: flat cel figure, rack-focus foreground blur, vignette", src="style vfx", visual=True),
]
VISUAL = {5: "pass: deep midnight teal wash, diagonal slat stripes raking the emerald-tiled wall and floor, cool cyan key on the figure, slate-indigo darkness; skin reads a little warm",
          6: "partial: lit cel figure in the tiled corridor with a vignette and a soft far doorway, but in the last render the blurred foreground shoulder sat below frame and read black (moved up into the lower-left after it, unrendered)"}


def build(k):
    import bpy
    import _agent3 as G
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.03, 0.05), horizon=(0.02, 0.06, 0.08), ground=(0.01, 0.02, 0.03), strength=0.4)
    tile = G.checker_mat("emerald_tiles", (0.06, 0.32, 0.26), (0.18, 0.5, 0.42), scale=24.0, rough=0.3)
    floor_t = G.checker_mat("floor_tiles", (0.05, 0.12, 0.14), (0.25, 0.42, 0.4), scale=30.0, rough=0.25)
    plaster = k.mat("indigo_plaster", (0.08, 0.1, 0.18), 0.8)
    W = 3.0
    T = [k.box("wall_L", (0.3, 22, 4.0), (-W / 2 - 0.15, 8, 2.0), tile),
         k.box("wall_R_lo", (0.3, 22, 1.4), (W / 2 + 0.15, 8, 0.7), tile),
         k.box("floor", (W, 22, 0.1), (0, 8, -0.05), floor_t)]
    for o in T:
        k.tag(o, "tiles")
    # right wall above the dado: slat window openings between indigo piers
    for i, y in enumerate((-1, 2.5, 6, 9.5, 13, 16.5)):
        k.box(f"pier{i}", (0.3, 1.6, 2.6), (W / 2 + 0.15, y, 2.7), plaster)
    S = []
    for i, y0 in enumerate((0.75, 4.25, 7.75, 11.25)):
        for j in range(6):
            s = k.box(f"slat{i}_{j}", (0.06, 0.08, 2.4), (W / 2 + 0.15, y0 + j * 0.32, 2.7), k.mat("slat_wood", (0.03, 0.03, 0.04), 0.8))
            s.rotation_euler = (math.radians(30), 0, 0)
            S.append(s)
    slats = k.join(S, "slats")
    k.tag(slats, "slats")
    k.box("ceiling", (W + 1, 22, 0.3), (0, 8, 4.1), plaster)
    # moonlight through the slats, raking down-left across the far wall and the figure
    k.light("SPOT", (W / 2 + 5.0, 1.0, 6.0), color=(0.55, 0.85, 1.0), energy=9000, size=0.05, target=(0.0, 3.7, 1.3), spot=35,
            blend=0.05)
    k.light("SPOT", (W / 2 + 5.0, 8.0, 6.0), color=(0.5, 0.8, 1.0), energy=6000, size=0.05, target=(-1.2, 10.0, 0.8), spot=30,
            blend=0.05)
    k.light("POINT", (0, 15, 3), color=(0.2, 0.6, 0.7), energy=150, size=2.0)
    k.light("POINT", (0, -1.0, 2.6), color=(0.25, 0.4, 0.7), energy=60, size=1.5)
    k.light("SPOT", (1.1, 1.2, 2.6), color=(0.45, 0.85, 0.95), energy=900, size=0.3, target=(0.25, 3.6, 1.5), spot=30)
    # far end glow of a doorway
    k.plane("far_door", 2.0, 3.2, (0, 18.9, 1.6), k.emission("door_glow", (0.15, 0.5, 0.6), 0.5), rot=(90, 0, 0))
    # the figure in the corridor
    h = k.hero("arjuna", (0.25, 3.6, 0), face=15, pose_name="stand")
    k.tag(h.rig, "hero")
    # foreground shoulder (out of focus): robe mass + head back, of the watcher at camera left
    dark = k.mat("watcher_robe", (0.12, 0.16, 0.24), 0.6)
    sh = [k.sphere("fg_shoulder", 0.34, (-0.52, -0.6, 1.42), dark, seg=20, scale=(1.0, 0.55, 0.6)),
          k.sphere("fg_head", 0.13, (-0.75, -0.8, 1.72), k.mat("watcher_hair", (0.02, 0.03, 0.04), 0.6), seg=16, scale=(1, 1, 1.15)),
          k.cyl("fg_arm", 0.13, 0.9, (-0.2, -0.7, 0.5), dark, seg=12)]
    k.light("POINT", (-1.0, -0.2, 1.9), color=(0.3, 0.7, 0.8), energy=45, size=0.3)
    k.tag(k.join(sh, "shoulder"), "shoulder")
    k.camera((-0.25, -1.45, 1.6), (0.3, 3.6, 1.45), lens=50, dof_target=(0.25, 3.6, 1.5), fstop=1.4)
    k.post(mist=(4, 20, (0.03, 0.12, 0.15), 0.35), bloom=0.3, bloom_threshold=1.2, posterize=8, ink=0.7, vignette=0.5,
           tint=(0.6, 0.9, 1.0, 0.25), saturation=0.95, contrast=12)
