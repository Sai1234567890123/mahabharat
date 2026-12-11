"""CON-0190 Nocturnal OTS medium close-up: blurred foreground shoulder framing standing figure in tiled corridor with gobo slats."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Nocturnal OTS Tiled Corridor Intrigue"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blurred foreground shoulder silhouette framing left OTS edge", src="description / camera", tags=["foreground_shoulder"], min=0.05, where="left"),
    dict(item="Standing courtier/investigator in the mid-corridor", src="description / animation", tags=["figure"], min=0.04),
    dict(item="Emerald-teal tiled corridor walls and floor", src="description / palette", tags=["corridor"], min=0.25),
    dict(item="Diagonal gobo window-slat light and shadow pattern", src="lighting / vfx", tags=["gobo"], min=0.002),
    dict(item="Shallow DOF rack-focus OTS portrait lens", src="camera", cam=dict(lens_min=40, dof=True)),
    dict(item="Moody nocturnal cyan-teal shadow wash with diagonal window-slat gobos", src="lighting", visual=True),
    dict(item="Noir-supernatural 2.5D composited look with desaturated skin and deep indigo-teal shadows", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.2)
    k.world_sky(zenith=(0.01, 0.03, 0.06), horizon=(0.03, 0.09, 0.12), ground=(0.01, 0.02, 0.03), strength=0.4)

    # Tiled emerald-teal corridor
    tile_floor = _agent3.checker_mat("emerald_floor", (0.025, 0.10, 0.09), (0.05, 0.18, 0.16), scale=8.0, rough=0.35, spec=0.6)
    tile_wall = _agent3.checker_mat("emerald_wall", (0.02, 0.08, 0.09), (0.045, 0.14, 0.14), scale=6.0, rough=0.6)
    pil_m = k.mat("corridor_slate", (0.03, 0.07, 0.10), rough=0.65)
    cor = k.hall(length=28, width=5.6, h=4.5, spacing=4, m=pil_m, wall_m=tile_wall, arches=True, back_wall=True, roof=True, name="corridor")
    for o in cor:
        k.tag(o, "corridor")
    k.tag(k.plane("cor_floor", 12, 36, (0, 10, 0), tile_floor), "corridor")

    # Blurred foreground OTS shoulder/head silhouette
    fg_m = k.silhouette_mat("fg_shoulder", (0.012, 0.02, 0.028))
    sh = k.sphere("fg_sh", 0.24, (-0.42, -1.62, 1.32), fg_m, seg=14, scale=(1.2, 0.7, 0.9))
    nk = k.cyl("fg_nk", 0.09, 0.35, (-0.46, -1.62, 1.38), fg_m, seg=10)
    k.tag(k.join([sh, nk], "foreground_shoulder"), "foreground_shoulder")

    # Investigator / courtier standing in mid-corridor
    fig = k.hero("krishna", (0.25, 2.2, 0.0), face=10, pose_name="stand", tag_name="figure")
    fig.turn("head", "Z", -12)
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Slatted jaali gobo screen off-left casting sharp diagonal cyan-teal stripes across corridor
    gobo_m = k.mat("gobo_frame", (0.015, 0.03, 0.04), rough=0.8)
    gobo = _agent3.lattice(k, (-2.6, 0.5, 0.0), (-2.6, 4.5, 0.0), 4.0, gobo_m, cell=0.35, bar=0.09, depth=0.1, base=0.6, name="gobo_jaali")
    k.tag(gobo, "gobo")

    # Diagonal gobo spotlight + subtle cool rim
    k.light("SPOT", (-4.8, 1.2, 3.6), color=(0.35, 0.92, 0.96), energy=2800, size=0.06, target=(0.3, 2.2, 1.1), spot=48, blend=0.15)
    k.light("AREA", (1.8, 4.5, 2.8), color=(0.15, 0.45, 0.58), energy=220, size=2.0, target=(0.25, 2.2, 1.45))

    k.camera((-0.22, -2.55, 1.52), (0.2, 2.2, 1.48), lens=50, dof_target=(0.25, 2.2, 1.48), fstop=1.8)
    k.post(mist=(3, 20, (0.02, 0.08, 0.11), 0.52), bloom=0.35, bloom_threshold=0.9, posterize=12, ink=0.85,
           ink_color=(0.01, 0.02, 0.03), contrast=10, vignette=0.45)
