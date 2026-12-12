"""CON-0206 LOOK: documentary walkthrough of a Hoysala-style mandapa as reference for the Hastinapura sabha. Low camera
tilted up between rows of dark lathe-turned soapstone pillars on star-shaped plinths, toward bracket capitals, beams
carved with a hamsa frieze and a coffered ceiling pierced by crisp white pinpoint apertures. Cool daylight from the
vents rakes specular rims down the dark ribs; a warm sandstone courtyard glows through the far doorway. A small green
laser-pointer dot sits on a pillar rib. Photoreal, 16:9."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Look: Lathe-Turned Pillars of the Sabha Mandapa"
TARGET_CELL = None
# laser dot min 0.0003: it is a pointer dot a few pixels wide by design; aperture min 0.0006 (pinpoints)
CHECKLIST = [
    dict(item="Dark lathe-turned soapstone pillars in a symmetric colonnade", src="description / style",
         tags=["pillars"], min=0.15),
    dict(item="Coffered stone ceiling and beams seen from below", src="camera_angle / style", tags=["ceiling"], min=0.1,
         where="upper_half"),
    dict(item="Crisp white pinpoint ceiling apertures", src="atmosphere / palette", tags=["apertures"], min=0.0006),
    dict(item="Dense mythological frieze relief on the beams", src="story_purpose", tags=["frieze"], min=0.008),
    dict(item="Small green laser-pointer dot on a pillar rib", src="vfx", tags=["laser_dot"], min=0.0003),
    dict(item="Low-angle upward tilt toward capitals and ceiling", src="camera_angle", cam=dict(pitch_min=12)),
    dict(item="Cool daylight from upper vents raking specular rims on dark stone, deep shadowed recesses",
         src="lighting", visual=True),
    dict(item="Charcoal-grey soapstone, warm sandstone courtyard highlights, white ceiling pinpoints", src="palette",
         visual=True),
]
VISUAL = {
    6: "partial: dim stone hall with deep shadowed recesses and bright vent bands; the cool raking rims on the dark pillar ribs are faint, the pillars read mostly as dark silhouettes",
    7: "pass: charcoal soapstone lathe-turned pillars, crisp white pinpoint apertures in the dark coffered ceiling, warm sandstone glow through the far doorway; side vent sky is a pale grey",
}


def build(k):
    import bpy
    import _agent3 as G
    import _agent4 as D
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    k.world_sky(zenith=(0.55, 0.68, 0.9), horizon=(0.85, 0.82, 0.75), ground=(0.6, 0.45, 0.3), strength=1.5)
    k.sun(azimuth=200, elevation=35, color=(1.0, 0.9, 0.78), strength=4.0)
    sch = D.schist_mat("soapstone", dark=(0.04, 0.038, 0.036), light=(0.13, 0.12, 0.11), patina=(0.25, 0.17, 0.08))
    sand = k.mat_noise("sandstone", (0.55, 0.38, 0.22), (0.7, 0.52, 0.32), scale=3, rough=0.9, bump=0.2)
    k.ground(c1=(0.5, 0.36, 0.22), c2=(0.62, 0.46, 0.3), scale=0.5, bump=0.1, loc=(0, 0, -0.05))
    k.box("floor", (14, 26, 0.2), (0, 8, 0.0), sch)
    # pillars: 2 rows either side of the nave, on 16-point star plinths
    prof = [(0, 0.42), (0.35, 0.42), (0.4, 0.28), (0.85, 0.26), (0.95, 0.38), (1.05, 0.44), (1.15, 0.38), (1.25, 0.25),
            (1.9, 0.24), (2.0, 0.34), (2.1, 0.4), (2.2, 0.34), (2.3, 0.24), (2.85, 0.22), (2.95, 0.33), (3.08, 0.38),
            (3.2, 0.3), (3.5, 0.24), (3.62, 0.44), (3.85, 0.5)]
    P = []
    for i in range(5):
        for x in (-4.2, -1.6, 1.6, 4.2):
            y = 1.5 + i * 3.4
            for j in range(2):
                pl = k.cyl(f"star{i}{x}{j}", 0.75, 0.35, (x, y, 0.1), sch, seg=8, smooth=False)
                pl.rotation_euler = (0, 0, math.radians(22.5 * j))
                P.append(pl)
            P.append(G.lathe(k, (x, y, 0.45), [(zz * 1.05, rr * 1.1) for zz, rr in prof], sch, seg=32, name=f"pil{i}{x}"))
            P.append(k.box(f"brk{i}{x}", (1.2, 1.2, 0.3), (x, y, 4.65), sch))
    k.tag(k.join(P, "pillars"), "pillars")
    # beams, coffered ceiling
    C = []
    for x in (-4.2, -1.6, 1.6, 4.2):
        C.append(k.box(f"beamY{x}", (0.7, 17.5, 0.5), (x, 8.3, 5.05), sch))
    for i in range(5):
        C.append(k.box(f"beamX{i}", (9.6, 0.6, 0.5), (0, 1.5 + i * 3.4, 5.05), sch))
    C.append(k.box("roof", (12, 18.5, 0.4), (0, 8.3, 6.15), sch))
    holes = []
    for i in range(4):
        for xi, (xa, xb) in enumerate(((-4.2, -1.6), (-1.6, 1.6), (1.6, 4.2))):
            cx, cy = (xa + xb) / 2, 1.5 + i * 3.4 + 1.7
            w, d = xb - xa - 0.7, 2.7
            for s, zz in ((1.0, 5.5), (0.72, 5.75)):
                for sy in (-1, 1):
                    C.append(k.box(f"cof{i}{xi}{zz}{sy}y", (w * s, 0.18, 0.25), (cx, cy + sy * d * s / 2, zz), sch))
                    C.append(k.box(f"cof{i}{xi}{zz}{sy}x", (0.18, d * s, 0.25), (cx + sy * w * s / 2, cy, zz), sch))
            C.append(k.sphere(f"rosette{i}{xi}", 0.28, (cx, cy, 5.9), sch, seg=16, scale=(1, 1, 0.5)))
            # on the far side of each bay, clear of the rosette, so the low camera sees them past the near beam
            holes.append((cx + 0.5, cy + 0.6, 5.93))
            if xi == 1:
                holes.append((cx - 0.5, cy + 0.6, 5.93))
    k.tag(k.join(C, "ceiling"), "ceiling")
    # pinpoint apertures: tiny white emissive discs in the roof + narrow cool spots shining down through them
    am = k.emission("aperture", (1.0, 1.0, 1.0), 12.0)
    A = [k.disc(f"ap{i}", 0.15, (p[0], p[1], 5.94), am, rot=(0, 0, 0), seg=16) for i, p in enumerate(holes)]
    k.tag(k.join(A, "apertures"), "apertures")
    for p in holes:
        k.light("SPOT", (p[0], p[1], p[2] - 0.05), color=(0.82, 0.9, 1.0), energy=260, size=0.05,
                target=(p[0] + 0.3, p[1] - 1.0, 0), spot=28)
    # frieze reliefs on the inner beam faces
    F = [D.hamsa_frieze(k, -4.0, 4.0, 1.5 + i * 3.4 - 0.32, 4.6, 0.6, sch, name=f"hamsa{i}") for i in range(1, 5)]
    F += [D.scroll_band(k, -1.3, 1.3, 1.5 + i * 3.4 - 0.32, 5.35, 0.45, sch, name=f"scroll{i}") for i in range(1, 5)]
    k.tag(k.join(F, "frieze"), "frieze")
    # far doorway onto a warm sunlit sandstone courtyard
    W = [k.box("backwall_l", (4.5, 0.5, 5.4), (-3.75, 18.3, 2.7), sch), k.box("backwall_r", (4.5, 0.5, 5.4), (3.75, 18.3, 2.7), sch),
         k.box("lintel", (3.2, 0.5, 1.6), (0, 18.3, 4.6), sch)]
    k.join(W, "backwall")
    # low side walls: the mandapa reads as a dim interior, with an open vent band under the roof
    for sx in (-1, 1):
        k.box(f"sidewall{sx}", (0.5, 17.5, 3.8), (sx * 6.2, 8.3, 1.9), sch)
    k.tag(k.box("courtyard", (30, 20, 0.2), (0, 29, -0.02), sand), "courtyard")
    k.box("court_wall", (30, 1, 8), (0, 36, 4), sand)
    # green laser dot on the nearest right pillar rib
    k.tag(k.sphere("laser_dot", 0.06, (1.6 - 0.075, 1.5 - 0.27, 2.03), k.emission("laser", (0.1, 1.0, 0.15), 40.0), seg=10), "laser_dot")
    k.light("POINT", (1.6 - 0.1, 1.5 - 0.4, 2.03), color=(0.1, 1.0, 0.2), energy=0.6, size=0.02)
    # cool side light from the vents grazing pillar rims; faint warm bounce from the courtyard
    k.light("AREA", (-7.5, 6, 5.0), color=(0.75, 0.85, 1.0), energy=700, size=3, target=(0, 6, 2))
    k.light("AREA", (0, 17, 1.0), color=(1.0, 0.7, 0.4), energy=300, size=3, target=(0, 4, 3))
    k.camera((0.3, -3.2, 1.0), (0.0, 6.0, 4.4), lens=22)
    k.post(bloom=0.3, bloom_threshold=1.3, vignette=0.3, saturation=1.0, contrast=10)
