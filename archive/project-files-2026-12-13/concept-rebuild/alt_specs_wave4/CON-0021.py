"""CON-0021 Carved Sandstone Backdrop Depth. 50 mm medium portrait of a royal speaker (Krishna rig) with deep layered
carved lotus columns behind, softened to creamy bokeh and catching warm rim highlights; low-key indigo/teal corridor
shadow beyond. REF-0007 cell (6,3): crowned speaker chest-up against a soft teal-blue palace backdrop."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Carved Sandstone Backdrop Depth"
TARGET_CELL = (6, 3)
CHECKLIST = [
    dict(item="Royal speaker framed as a medium portrait", src="description / camera", tags=["speaker"], min=0.15,
         where="center"),
    dict(item="Deep layered carved floral/lotus columns behind", src="description / assets", tags=["pillars"], min=0.12),
    dict(item="50 mm lens with shallow depth of field", src="camera", cam=dict(lens_min=45, lens_max=55, dof=True)),
    dict(item="Warm molten-gold rim and pillar bounce", src="lighting", visual=True),
    dict(item="Creamy architectural bokeh, low-key indigo corridor shadow", src="camera / lighting", visual=True),
    dict(item="Burnished gold / saffron against temple teal-indigo", src="palette", visual=True),
]
VISUAL = {3: "pass: warm gold rim on shoulders/crown and gold bounce on the sandstone columns",
          4: "partial: columns soften behind him and the corridor falls to teal-indigo shadow, but bokeh is mild at preview and lotus petal collars barely read",
          5: "pass: burnished gold/saffron speaker against teal-indigo backdrop, close to the cell's palette"}


def build(k):
    import math
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.08, 0.12), horizon=(0.06, 0.14, 0.18), strength=0.6)
    k.ground(c1=(0.12, 0.09, 0.07), c2=(0.2, 0.15, 0.1), scale=1.0)
    sand = k.mat_noise("carved_sandstone", (0.32, 0.2, 0.11), (0.6, 0.42, 0.24), scale=9, rough=0.65, bump=1.2)
    P = []
    # three layers of carved lotus columns receding behind the speaker
    for row, (y, xs) in enumerate(((3.0, (-2.2, 2.4)), (6.5, (-4.0, 0.3, 4.2)), (11.0, (-6, -2, 2, 6)))):
        for j, x in enumerate(xs):
            n = f"lotus_col{row}{j}"
            P.append(k.pillar((x, y, 0), h=5.5, r=0.42, m=sand, bands=7, name=n))
            for i in range(10):   # lotus petal collar under the capital
                a = 2 * math.pi * i / 10
                c = Vector((x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, 5.7))
                P.append(k.sphere(f"{n}_petal{i}", 0.2, c, sand, seg=8, scale=(0.6, 0.6, 1.4)))
            P.append(k.torus(f"{n}_lotus_mid", 0.5, 0.1, (x, y, 2.6), sand, seg=24, minor=6))
    P.append(k.box("back_wall", (20, 0.6, 9), (0, 14, 4.5), k.mat("indigo_wall", (0.05, 0.14, 0.18), rough=0.8)))
    k.light("AREA", (0, 9, 6), color=(0.3, 0.7, 0.85), energy=350, size=10, target=(0, 14, 3))
    for o in P:
        k.tag(o, "pillars")
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand", scale=1.0, tag_name="speaker")
    head = None
    for b in ("DEF-spine.006", "DEF-head", "head", "DEF-spine.005"):
        if b in h.pb:
            head = h.rig.matrix_world @ h.pb[b].head
            break
    head = head or Vector((0, 0, 1.6))
    chest = head - Vector((0, 0, 0.25))
    # warm molten-gold rim from behind both sides, soft cool front key, gold bounce on the columns
    k.light("AREA", (-1.4, 1.6, 2.0), color=(1.0, 0.62, 0.22), energy=180, size=1.0, target=chest)
    k.light("AREA", (1.5, 1.4, 1.9), color=(1.0, 0.55, 0.2), energy=160, size=1.0, target=chest)
    k.light("AREA", (0.6, -2.5, 1.9), color=(0.85, 0.9, 1.0), energy=90, size=2.0, target=head)
    for x, y in ((-1.2, 4.5), (2.0, 5.5), (-3.5, 8.5), (3.0, 9.5)):
        k.light("POINT", (x, y, 3.2), color=(1.0, 0.55, 0.2), energy=120, size=0.3)
    cam = Vector((0.15, -2.6, head.z + 0.05))
    k.camera(tuple(cam), tuple(head - Vector((0, 0, 0.05))), lens=50, dof_target=tuple(head), fstop=1.2)
    k.post(mist=(4, 20, (0.05, 0.12, 0.16), 0.25), bloom=0.5, bloom_threshold=0.9, vignette=0.3, contrast=8)
