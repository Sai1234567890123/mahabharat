"""CON-0173 Hanuman before the storm (cinematography ref): extreme close-up of Hanuman's upturned, tilted face, eyes closed
in meditative calm, a vermilion tilak flanked by ash-white vibhuti lines, breath vapour drifting from the nostrils,
rudraksha beads soft in the foreground; warm ember-amber side/rim light against a dusty plum-smoke void; 90-degree
canted framing, shallow depth of field. Hanuman is built from primitives here (no kit head)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hanuman Before the Storm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hanuman's upturned face filling the frame (ECU)", src="description", tags=["hanuman"], min=0.2),
    dict(item="Eyes closed in meditative calm", src="description", tags=["eyes"], min=0.002),
    dict(item="Vermilion tilak stripe flanked by ash-white vibhuti lines", src="description / palette", tags=["tilak"], min=0.002),
    dict(item="Rudraksha beads in the foreground", src="description", tags=["beads"], min=0.005),
    dict(item="Fine exhaled breath vapour from the nostrils", src="vfx_requirements", tags=["breath"], min=0.0005),
    dict(item="Intimate canted close-up with shallow DOF", src="camera_plan / vfx", cam=dict(lens_min=60, dof=True)),
    dict(item="Warm ember-amber side/rim light grazing brow and fur against a dusty plum-smoke void", src="lighting_plan", visual=True),
    dict(item="Bronze/terracotta skin, charcoal-umber fur, vermilion tilak, ash-white lines, muted plum background; hyper-real micro-detail", src="palette / style", visual=True),
]
VISUAL = {6: "partial: warm ember-amber key grazing the face and fur ruff against a muted plum void; the rim is more of a frontal glow than a grazing side rim",
          7: "fail: palette is right (bronze skin, charcoal fur, vermilion tilak with ash lines, plum ground) but the primitive head reads as a round orange mask with a spiky ruff, not a hyper-real Hanuman face; needs a sculpted head asset"}
HEAD = (0.0, 0.0, 1.6)
CAM = (0.08, -0.78, 1.52)


def build(k):
    rnd = random.Random(5)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.03, 0.05), horizon=(0.12, 0.07, 0.1), ground=(0.04, 0.03, 0.04), strength=1.0)
    fur = k.mat_noise("fur", (0.04, 0.025, 0.018), (0.14, 0.08, 0.05), scale=90, rough=0.8, bump=1.0, detail=10)
    skin = k.mat_noise("bronze_skin", (0.2, 0.09, 0.05), (0.34, 0.17, 0.09), scale=60, rough=0.45, bump=0.25, detail=8)
    dark = k.mat("crease", (0.02, 0.01, 0.01), 0.6)
    P = [k.sphere("skull", 0.12, (0, 0, 0), fur, seg=32, scale=(1, 1, 1.05)),
         k.sphere("face_mask", 0.1, (0, -0.045, -0.005), skin, seg=32, scale=(0.95, 0.7, 1.0)),
         k.sphere("muzzle", 0.07, (0, -0.11, -0.06), skin, seg=24, scale=(1.05, 1.0, 0.85)),
         k.sphere("brow", 0.1, (0, -0.088, 0.032), skin, seg=24, scale=(0.85, 0.2, 0.13))]
    for sx in (-1, 1):
        P.append(k.sphere(f"nostril{sx}", 0.008, (sx * 0.013, -0.152, -0.042), dark, seg=8))
    P.append(k.cyl("mouth", 0.003, 0.06, (-0.03, -0.142, -0.088), dark, seg=6, rot=(0, 90, 0)))
    for i in range(130):                                 # fur ruff framing the face
        a = 2 * math.pi * i / 130 + rnd.uniform(-0.03, 0.03)
        L = rnd.uniform(0.02, 0.045)
        t = k.cyl(f"tuft{i}", 0.005, L, (0, 0, 0), fur, seg=6, r2=0.001)
        d = (math.cos(a), -0.25, math.sin(a))
        from mathutils import Vector
        dv = Vector(d).normalized()
        t.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
        t.location = (math.cos(a) * rnd.uniform(0.09, 0.105), -0.04, math.sin(a) * rnd.uniform(0.1, 0.115) - 0.01)
        P.append(t)
    head = k.join(P, "hanuman_head")
    E = []
    for sx in (-1, 1):
        E.append(k.sphere(f"lid{sx}", 0.022, (sx * 0.036, -0.116, 0.008), skin, seg=16, scale=(1.2, 0.5, 0.6)))
        E.append(k.box(f"lash{sx}", (0.036, 0.004, 0.003), (sx * 0.036, -0.127, 0.002), dark))
    eyes = k.join(E, "closed_eyes")
    T = [k.box("tilak", (0.011, 0.012, 0.06), (0, -0.103, 0.078), k.mat("vermilion", (0.85, 0.05, 0.02), 0.4), rot=(-28, 0, 0))]
    ash = k.mat("vibhuti", (0.85, 0.83, 0.78), 0.9)
    for sx in (-1, 1):
        T.append(k.box(f"vibhuti{sx}", (0.004, 0.012, 0.055), (sx * 0.015, -0.1, 0.076), ash, rot=(-28, 0, 0)))
    tilak = k.join(T, "tilak")
    for o in (head, eyes, tilak):
        o.location = HEAD
        o.rotation_euler = (math.radians(-25), math.radians(12), 0)
    k.tag(head, "hanuman")
    k.tag(eyes, "eyes")
    k.tag(tilak, "tilak")
    # rudraksha beads strung across the foreground (soft in DOF)
    bead = k.mat_noise("rudraksha", (0.12, 0.05, 0.02), (0.28, 0.12, 0.05), scale=200, rough=0.6, bump=1.0)
    B = []
    for i in range(14):
        t = i / 13
        B.append(k.sphere(f"bead{i}", 0.006, (-0.035 + 0.07 * t, -0.56, 1.512 + 0.01 * math.sin(math.pi * t)),
                          bead, seg=12))
    for o in B:
        k.tag(o, "beads")
    # breath vapour drifting from the nostrils
    k.tag(k.motes((0.0, -0.21, 1.6), (0.025, 0.05, 0.025), n=120, r=(0.0007, 0.0018), color=(0.8, 0.75, 0.75), strength=0.4,
                  seed=3, name="breath"), "breath")
    # ember-amber side/rim key and a dim plum fill
    k.light("AREA", (0.45, 0.15, 1.75), color=(1.0, 0.45, 0.12), energy=14, size=0.25, target=HEAD)
    k.light("AREA", (0.3, -0.35, 1.55), color=(1.0, 0.6, 0.3), energy=4, size=0.2, target=HEAD)
    k.light("AREA", (-0.5, -0.3, 1.6), color=(0.35, 0.22, 0.35), energy=3, size=0.6, target=HEAD)
    k.camera(CAM, (0.0, -0.07, 1.63), lens=70, roll=90, dof_target=(0.0, -0.13, 1.63), fstop=2.8)
    k.post(mist=(0.5, 2.0, (0.16, 0.1, 0.14), 0.3), bloom=0.4, bloom_threshold=0.9, vignette=0.4, contrast=10, grain=0.04)
