"""CON-0127 Vishwaroopa ink mandala (Gita ch. 11): a symmetrical frontal mandala of concentric rings of divine faces
with Krishna-as-Vishnu as a black ink figure at the centre, radial ink speedlines and orbital rings, Arjuna a small
kneeling black silhouette looking up from the lower left. Strict black ink on white paper."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa Ink Mandala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna / Vishnu figure at the mandala centre", src="original_shot_description", tags=["krishna"], min=0.03, where="center"),
    dict(item="Concentric rings of divine faces", src="original_shot_description", tags=["faces"], min=0.04),
    dict(item="Radial ink speedlines / starburst rays", src="vfx_elements", tags=["rays"], min=0.02),
    dict(item="Glowing orbital rings around the centre", src="vfx_elements", tags=["orbits"], min=0.005),
    dict(item="Arjuna in awe, small, looking up", src="camera_angle", tags=["arjuna"], min=0.005),
    dict(item="Centered frontal symmetrical framing", src="camera_plan", cam=dict(pitch_min=-5, pitch_max=5, lens_min=28)),
    dict(item="High-contrast B&W ink linework with stark white negative space", src="lighting_plan", visual=True),
    dict(item="Strict monochrome palette, hypnotic sacred-geometry mood", src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: 'pass: pure black ink shapes on near-white paper, ink ground band and rays give hard graphic contrast; paper renders light grey rather than crisp white under AgX',
    7: 'partial: strictly monochrome concentric face rings, starburst and orbits read as a hypnotic mandala; faces are simple icons, Arjuna is a blocky primitive silhouette (no Arjuna rig used: one rig per scene)',
}


def build(k):
    import bpy
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.9, 0.9, 0.9), horizon=(0.9, 0.9, 0.9), ground=(0.9, 0.9, 0.9), strength=0.2)
    W = k.emission("paper", (0.95, 0.94, 0.91), 1.7)
    B = k.emission("ink", (0.01, 0.01, 0.01), 1.0)
    cz, Y = 1.0, 1.0
    face_rot = (90, 0, 0)
    k.plane("paper_bg", 30, 30, (0, Y + 0.3, cz), W, rot=face_rot)

    def D(name, r, y, m, seg=96):
        return k.disc(name, r, (0, y, cz), m, rot=face_rot, seg=seg)

    def ring(name, R, w, y, m, seg=128):
        return k.torus(name, R, w, (0, y, cz), m, rot=face_rot, seg=seg, minor=4)

    # radial starburst speedlines on the paper, outside the mandala
    rays = []
    for i in range(72):
        a = 2 * math.pi * i / 72 + 0.02
        L = 6.0 if i % 2 == 0 else 4.6
        w0 = 0.06 if i % 2 == 0 else 0.035
        p0 = (math.cos(a) * 3.15, Y + 0.2, cz + math.sin(a) * 3.15)
        p1 = (math.cos(a) * L, Y + 0.2, cz + math.sin(a) * L)
        rays.append(k.ribbon(f"ray{i}", [p0, p1], [w0, 0.004], B, up=(0, 1, 0)))
    k.tag(k.join(rays, "rays"), "rays")
    # mandala bands (back to front)
    D("band_outer", 3.05, Y + 0.1, B)
    D("band_outer_w", 2.8, Y + 0.09, W)
    D("band_mid", 1.95, Y + 0.08, B)
    D("band_inner_w", 1.25, Y + 0.07, W)
    # white bubbles / stars in the outer black ring
    dots = [k.disc(f"dot{i}", 0.045 + 0.02 * (i % 3), (math.cos(2 * math.pi * i / 60) * 2.93, Y + 0.05,
                   cz + math.sin(2 * math.pi * i / 60) * 2.93), W, rot=face_rot, seg=12) for i in range(60)]
    k.join(dots, "bubbles")

    def face(name, x, z, r, fill, line, y):
        """a divine face: round head, crown point, two almond eyes and a tilak"""
        parts = [k.disc(name + "_h", r, (x, y, z), fill, rot=face_rot, seg=24),
                 k.torus(name + "_o", r, r * 0.08, (x, y - 0.005, z), line, rot=face_rot, seg=32, minor=3)]
        crown = k.ribbon(name + "_c", [(x, y - 0.004, z + r * 0.7), (x, y - 0.004, z + r * 1.55)], [r * 0.9, 0.01], fill, up=(0, 1, 0))
        parts.append(crown)
        for sx in (-1, 1):
            parts.append(k.ribbon(name + f"_e{sx}", [(x + sx * r * 0.62, y - 0.01, z + r * 0.12), (x + sx * r * 0.14, y - 0.01, z + r * 0.05)],
                                  [r * 0.05, r * 0.2], line, up=(0, 1, 0)))
        parts.append(k.ribbon(name + "_t", [(x, y - 0.01, z + r * 0.55), (x, y - 0.01, z + r * 0.25)], [r * 0.12, 0.005], line, up=(0, 1, 0)))
        parts.append(k.ribbon(name + "_m", [(x - r * 0.25, y - 0.01, z - r * 0.45), (x + r * 0.25, y - 0.01, z - r * 0.45)],
                              [r * 0.06, r * 0.06], line, up=(0, 1, 0)))
        return parts

    F = []
    for i in range(18):     # outer ring: white faces outlined in ink on the white band
        a = 2 * math.pi * i / 18 + math.pi / 2
        F += face(f"fa{i}", math.cos(a) * 2.38, cz + math.sin(a) * 2.38, 0.26, W, B, Y + 0.0)
    for i in range(12):     # middle ring: white faces glowing out of the black band
        a = 2 * math.pi * i / 12 + math.pi / 12
        F += face(f"fb{i}", math.cos(a) * 1.6, cz + math.sin(a) * 1.6, 0.22, W, B, Y + 0.0)
    k.tag(k.join(F, "faces"), "faces")
    # ink rings between the bands and thin orbital ellipses (glowing white on the black band)
    O = [ring("orb1", 2.05, 0.012, Y - 0.05, B), ring("orb2", 2.7, 0.012, Y - 0.05, B)]
    for j, rz in enumerate((30, -30, 90)):
        o = k.torus(f"orbE{j}", 1.85, 0.014, (0, Y - 0.3, cz), k.emission(f"orbw{j}", (1, 1, 1), 1.3), rot=(158, rz, 0), seg=128, minor=4)
        O.append(o)
    k.tag(k.join(O, "orbits"), "orbits")
    # inner halo rays behind the centre figure
    hr = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        hr.append(k.ribbon(f"hr{i}", [(math.cos(a) * 0.55, Y + 0.0, cz + 0.35 + math.sin(a) * 0.55),
                                      (math.cos(a) * 1.2, Y + 0.0, cz + 0.35 + math.sin(a) * 1.2)], [0.03, 0.002], B, up=(0, 1, 0)))
    k.join(hr, "inner_rays")
    # Krishna-as-Vishnu: black ink figure at dead centre, arms raised
    k.hero("krishna", (0, Y - 0.6, cz - 1.12), face=0, pose_name="arms_raised", scale=1.2, silhouette=B, tag_name="krishna")
    # ink ground pool along the bottom so the frame isn't a white void
    k.box("ink_ground", (12, 0.05, 1.2), (0, -1.8, -0.5), B)
    # Arjuna: small kneeling black silhouette, lower left, head tilted up (primitives; one rig per scene)
    ax, ay, az = -1.25, -2.3, 0.08
    A = [k.cyl("a_thigh", 0.09, 0.32, (ax, ay, az), B, r2=0.08, rot=(0, 70, 0)),
         k.cyl("a_torso", 0.13, 0.5, (ax + 0.05, ay, az + 0.05), B, r2=0.16, rot=(0, -12, 0)),
         k.sphere("a_head", 0.1, (ax + 0.12, ay, az + 0.66), B),
         k.cyl("a_crown", 0.06, 0.12, (ax + 0.14, ay, az + 0.74), B, r2=0.02),
         k.cyl("a_arm", 0.035, 0.42, (ax + 0.12, ay, az + 0.5), B, rot=(0, 40, 0)),
         k.cyl("a_arm2", 0.035, 0.3, (ax + 0.0, ay, az + 0.5), B, rot=(0, -150, 0)),
         k.cyl("a_bow", 0.012, 1.0, (ax - 0.25, ay, az - 0.1), B, rot=(0, -8, 0))]
    k.tag(k.join(A, "arjuna"), "arjuna")
    k.camera((0, -6.2, cz), (0, Y, cz), lens=33)
    k.post(ink=1.0, saturation=0.0, contrast=12, vignette=0.15)
