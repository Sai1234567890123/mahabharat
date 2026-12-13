"""CON-0024 Circular Astra-Channeling Stance. Low 50 mm hero close-up: Arjuna's hands weave a circular mudra, a ring of
gold energy and glowing particles between his palms, cold dust mist and storm backlight around him.
REF-0008 cell (4,7): a hero, arms crossed in a channeling stance, in cold slate-blue mist (letterboxed, score rough)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Circular Astra-Channeling Stance"
TARGET_CELL = (4, 7)
CHECKLIST = [
    dict(item="Warrior in close-up, hands weaving the mudra", src="description", tags=["hero"], min=0.15, where="center"),
    dict(item="Circular glowing energy ring / mudra particles at the hands", src="description / assets", tags=["mudra"],
         min=0.006),
    dict(item="Cold dust mist around him", src="description / lighting", tags=["dust"], min=0.05),
    dict(item="Low 50 mm hero close-up", src="camera", cam=dict(lens_min=45, lens_max=55, pitch_min=3)),
    dict(item="Moody storm backlight + warm glowing palm rim", src="lighting", visual=True),
    dict(item="Desaturated slate-blue/teal vs bright amber-gold energy", src="style / palette", visual=True),
]
VISUAL = {4: "partial: cool storm rim on helmet/shoulders and warm palm glow from the gold ring; ring blooms large and hides the hands",
          5: "pass: desaturated slate mist vs amber-gold ring and motes, close to the cell's grey-blue palette. Framing sits too low (hands at the bottom edge, empty sky above; hero 0.096 < 0.15)"}


def build(k):
    import math
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.16, 0.2), horizon=(0.3, 0.36, 0.42), ground=(0.08, 0.09, 0.1), strength=0.35)
    k.ground(c1=(0.08, 0.09, 0.1), c2=(0.15, 0.16, 0.17), scale=0.5)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="mudra", scale=1.0, tag_name="hero")
    mw = h.rig.matrix_world
    hl, hr = mw @ h.pb["DEF-hand.L"].tail, mw @ h.pb["DEF-hand.R"].tail
    c = (hl + hr) / 2 + Vector((0, -0.12, 0.02))
    cam = Vector((0.2, -2.3, c.z - 0.12))
    gold = k.emission("mudra_gold", (1.0, 0.55, 0.15), 8)
    M = [k.torus("mudra_ring", 0.17, 0.006, tuple(c), gold, rot=(90, 0, 0), seg=64, minor=6),
         k.torus("mudra_ring2", 0.23, 0.004, tuple(c + Vector((0, 0.02, 0))), gold, rot=(90, 0, 0), seg=64, minor=6)]
    for i in range(3):   # spinning arcs of the forming astra
        a0 = i * 2.1
        pts = [c + Vector((math.cos(a0 + t * 0.12) * (0.2 + 0.02 * i), -0.02 * i, math.sin(a0 + t * 0.12) * (0.2 + 0.02 * i)))
               for t in range(14)]
        M.append(k.ribbon(f"mudra_arc{i}", pts, [0.004 + 0.002 * t for t in range(14)], gold, up=(0, 1, 0)))
    M.append(k.motes(tuple(c), (0.35, 0.2, 0.35), n=90, r=(0.003, 0.007), color=(1.0, 0.65, 0.25), strength=12, seed=2))
    for o in M:
        o.visible_shadow = False
        k.tag(o, "mudra")
    k.light("POINT", tuple(c), color=(1.0, 0.55, 0.2), energy=25, size=0.05)                     # palm glow
    k.light("AREA", (1.5, 3.0, 3.0), color=(0.6, 0.75, 0.95), energy=600, size=4, target=(0, 0, 1.5))   # storm back rim
    k.light("AREA", (-1.8, -2.5, 1.0), color=(0.45, 0.55, 0.7), energy=60, size=3, target=(0, 0, 1.4))  # cool fill
    d = k.dust_kick((0, 1.5, 1.0), (4, 2, 1.2), n=14, color=(0.5, 0.55, 0.6), density=0.4, seed=4)
    for o in d:
        k.tag(o, "dust")
    k.camera(tuple(cam), tuple(c + Vector((0, 0, 0.4))), lens=50, dof_target=tuple(c), fstop=2.8)
    k.post(mist=(3, 30, (0.17, 0.21, 0.26), 0.3), bloom=0.8, bloom_threshold=0.9, vignette=0.35, contrast=8,
           saturation=0.85)
