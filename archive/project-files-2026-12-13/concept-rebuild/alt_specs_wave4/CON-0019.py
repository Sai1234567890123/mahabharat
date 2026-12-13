"""CON-0019 Hastinapur Sabha Cosmic Reveal. Dim indigo pillared sabha whose far end and roof dissolve into a violet
starfield; Krishna levitates at the nave's end inside a blazing solar halo with Sudarshana and gada silhouettes.
REF-0007 cell (8,6): small blazing gold figure in an indigo-violet starfield (cell is padded top/bottom with warm gold
blur, which the polished gold-lit floor and halo glow echo)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hastinapur Sabha Cosmic Reveal"
TARGET_CELL = (8, 6)
CHECKLIST = [
    dict(item="Krishna stands/levitates centred at the end of the court", src="description", tags=["krishna"], min=0.008,
         where="center"),
    dict(item="Blazing solar halo behind Krishna", src="description / lighting", tags=["halo"], min=0.03),
    dict(item="Radiant Sudarshana chakra and gada silhouettes", src="description / assets", tags=["weapons"], min=0.003),
    dict(item="Dim indigo carved-pillar sabha court", src="description / assets", tags=["hall"], min=0.08),
    dict(item="Slow steady low push-in camera", src="camera", cam=dict(z_max=1.6, pitch_min=3)),
    dict(item="Court dissolving into a cosmic starfield", src="description", visual=True),
    dict(item="Cool hall blue shifting to blinding golden cosmic backlight", src="lighting", visual=True),
    dict(item="Burnished gold vs indigo/violet mythic palette", src="palette", visual=True),
]
VISUAL = {5: "partial: roof and far wall are gone so violet sky shows above the arches, but stars do not read at preview size; the dissolve is implied, not shown",
          6: "pass: dim indigo pillars with cool side fill, blazing gold halo and its reflection on the polished floor",
          7: "pass: burnished gold vs indigo/violet; Krishna reads small inside the halo (cell's figure is small too; 4/5 auto: krishna 0.004 < 0.008). vs_target_cell shape is 0 because the 9:16 cell is mostly gold blur padding"}


def build(k):
    import math
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.02, 0.09), horizon=(0.18, 0.08, 0.3), ground=(0.02, 0.02, 0.05), strength=1.0,
                stars=1.0, star_color=(0.85, 0.85, 1.0))
    floor = k.mat("sabha_floor", (0.05, 0.04, 0.08), rough=0.12, spec=0.8)
    k.ground(c1=(0.04, 0.035, 0.07), c2=(0.07, 0.05, 0.11), scale=0.6, rough=0.15)
    stone = k.mat_noise("indigo_stone", (0.05, 0.05, 0.12), (0.12, 0.1, 0.22), scale=5, rough=0.6, bump=0.5)
    H = k.hall(length=30, width=12, h=8, spacing=5, m=stone, arches=True, back_wall=False, roof=False, name="sabha")
    for o in H:
        k.tag(o, "hall")
    # Krishna levitating at the end of the nave
    cam = (0.0, -7.0, 0.9)
    kp = (0, 10, 1.0)
    h = k.hero("krishna", kp, face=0, pose_name="levitate", scale=1.35, tag_name="krishna")
    c = Vector((0, 10.5, 3.3))
    halo = k.halo(c, 2.4, color=(1.0, 0.68, 0.22), strength=12, face_to=cam, rings=3, rays=20)
    k.tag(halo, "halo")
    k.light("POINT", c + Vector((0, 1.0, 0)), color=(1.0, 0.7, 0.3), energy=2500, size=1.0)
    k.light("AREA", (0, 10, 3), color=(1.0, 0.75, 0.35), energy=1500, size=3, target=kp)   # gold key on Krishna
    # Sudarshana (right) + gada (left) as radiant silhouettes either side of him
    gold = k.emission("weapon_gold", (1.0, 0.8, 0.35), 18)
    W = []
    ch = Vector((2.0, 10.0, 3.8))
    W.append(k.torus("chakra_rim", 0.55, 0.06, ch, gold, rot=(90, 0, 0), seg=64, minor=8))
    for i in range(12):
        a = 2 * math.pi * i / 12
        W.append(k.ribbon(f"chakra_tooth{i}", [ch + Vector((math.cos(a) * 0.55, 0, math.sin(a) * 0.55)),
                                                ch + Vector((math.cos(a + 0.2) * 0.85, 0, math.sin(a + 0.2) * 0.85))],
                          [0.08, 0.0], gold, up=(0, 1, 0)))
    W.append(k.disc("chakra_hub", 0.15, ch, gold, rot=(90, 0, 0)))
    dark = k.mat("gada_dark", (0.03, 0.02, 0.02), rough=0.4, metal=0.6)
    gp = Vector((-2.1, 10.0, 1.6))
    W.append(k.cyl("gada_shaft", 0.06, 1.8, gp, dark, seg=10, rot=(0, -12, 0)))
    W.append(k.sphere("gada_head", 0.38, gp + Vector((-0.37, 0, 1.75)), dark, seg=16))
    for o in W:
        o.visible_shadow = False
        k.tag(o, "weapons")
    # cool indigo hall fill from the sides
    k.light("AREA", (-4, -2, 6), color=(0.3, 0.35, 1.0), energy=450, size=6, target=(0, 6, 2))
    k.light("AREA", (4, 4, 6), color=(0.45, 0.3, 1.0), energy=450, size=6, target=(0, 8, 2))
    m = k.motes((0, 8, 3), (6, 5, 3), n=220, color=(1.0, 0.8, 0.45), strength=10, seed=3)
    k.tag(m, "halo")
    k.camera(cam, (0, 10, 2.9), lens=28)
    k.post(mist=(8, 60, (0.12, 0.08, 0.3), 0.25), bloom=0.9, bloom_threshold=0.8, vignette=0.35, contrast=10,
           saturation=1.15)
