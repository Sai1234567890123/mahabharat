"""Flat value-silhouette underlays from our layout cameras, for painting colour keys. Blender 5.x, headless.

Study 113 (Kenny Vo demo on Janos Gerasch's channel): the establishing shot is carried by silhouettes in 3-4 flat
values; detail is suggested by repeating one shape, then a colour key is painted over. Here the layout gives the
silhouettes for free: every object is drawn flat in a grey chosen by its distance from the camera (foreground dark,
far ground light, as aerial perspective), with mist, so Krita colour keys start from a correct read.

  blender -b world\\hermitage\\hermitage_set.blend -P value_silhouette_pass.py -- --cams CAM_S01_hermitage_dawn,CAM_S03_brahma_appears
          --out keys\\ [--bands 4] [--res 960x408]
"""
import os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

CAMS = opt("--cams").split(","); OUT = opt("--out", "keys"); BANDS = int(opt("--bands", 4))
RX, RY = (int(v) for v in opt("--res", "960x408").split("x"))      # 2.35:1 thumbnail, like the demo's wide canvas
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = RX, RY
sh = sc.display.shading
sh.light = "FLAT"; sh.color_type = "OBJECT"; sh.show_shadows = False; sh.show_cavity = False
if hasattr(sh, "background_type"): sh.background_type = "VIEWPORT"
sc.display.shading.show_object_outline = False
if hasattr(sc.render, "film_transparent"): sc.render.film_transparent = False
world_grey = 0.92                                                   # sky: lightest value
if sc.world: sc.world.color = (world_grey,) * 3

meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
for cname in CAMS:
    cam = bpy.data.objects[cname]; sc.camera = cam
    inv = cam.matrix_world.inverted()
    depth = {o: -(inv @ o.matrix_world.translation).z for o in meshes}
    vis = sorted(d for d in depth.values() if d > 0)
    if not vis: continue
    # band edges by depth quantiles: band 0 = foreground (darkest) ... last = far (lightest)
    edges = [vis[min(len(vis) - 1, int(len(vis) * (i + 1) / BANDS))] for i in range(BANDS)]
    greys = [0.12 + 0.62 * i / max(BANDS - 1, 1) for i in range(BANDS)]
    for o, d in depth.items():
        band = next((i for i, e in enumerate(edges) if d <= e), BANDS - 1)
        g = greys[band]; o.color = (g, g, g, 1)
    sc.render.filepath = os.path.join(OUT, f"{cname}_values.png")
    bpy.ops.render.render(write_still=True)
    print(f"{cname}: {BANDS} value bands, depth edges {[round(e, 1) for e in edges]} m -> {sc.render.filepath}")
