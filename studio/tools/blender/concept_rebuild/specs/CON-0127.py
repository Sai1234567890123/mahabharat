"""CON-0127 Bhagavad Gita Ch. 11 Vishwaroopa Darshan cosmic mandala. Frame-by-frame hand-drawn 2D monochrome B&W
ink animatic / sacred geometry poetry: symmetrical centered multi-armed cosmic Vishnu form inside concentric orbital
mandala rings and radial ink starbursts, with Arjuna kneeling below on an inked sacred lotus floor."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa Darshan Monochrome Ink Cosmic Mandala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical multi-armed cosmic Vishwaroopa figure centered in frame", src="original_shot_description / style", tags=["vishwaroopa"], min=0.05, where="center"),
    dict(item="Concentric mandala orbital rings and radial ink starburst rays", src="original_shot_description / vfx_elements", tags=["mandala"], min=0.08),
    dict(item="Small Arjuna figure kneeling below looking up in awe", src="style camera_angle", tags=["arjuna_fig"], min=0.012, where="lower_third"),
    dict(item="High-contrast dark inked sacred mandala floor in foreground", src="lighting_plan / palette", tags=["ground"], min=0.08, where="lower_third"),
    dict(item="Symmetrical frontal mandala composition", src="camera_plan", cam=dict(lens_max=40, z_min=1.0, z_max=2.2)),
    dict(item="Strict monochrome black-and-white graphic ink linework with stark negative space", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.95, 0.95, 0.95), horizon=(0.98, 0.98, 0.98), ground=(0.06, 0.06, 0.06), strength=1.15)
    k.sun(azimuth=20, elevation=45, color=(1.0, 1.0, 1.0), strength=2.2, angle=5.0)

    # Dark inked mandala dais floor in lower third (avoids white void floor while keeping pure B&W graphic contrast)
    ink_dark = k.mat("ink_dark", (0.025, 0.025, 0.025), rough=0.85, spec=0.1)
    ink_white = k.emission("paper_white", (0.98, 0.98, 0.98), 1.6)
    ink_black = k.emission("ink_black", (0.01, 0.01, 0.01), 0.0)
    fl = k.plane("ink_floor", 140, 140, (0, 10, 0), ink_dark)
    k.tag(fl, "ground")

    # Symmetrical Vishwaroopa cosmic figure + radiating multi-arms
    h = k.hero("krishna", (0.0, 1.6, 0.55), face=0, pose_name="arms_raised", scale=1.22,
               silhouette=k.mat("cosmic_white", (0.95, 0.95, 0.95), rough=0.7), tag_name="vishwaroopa")
    VW = [h.rig]
    for side in (-1, 1):
        for ang in (15, 38, 62, 88, 115):
            rad = math.radians(ang)
            ax = side * (0.45 + 0.95 * math.cos(rad - 0.3))
            az = 2.1 + 0.95 * math.sin(rad - 0.3)
            VW.append(k.cyl(f"arm_{side}_{ang}", 0.065, 0.95, (side * 0.25, 1.65, 2.05), ink_dark, seg=10,
                            r2=0.04, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"palm_{side}_{ang}", 0.08, (ax, 1.62, az), ink_white, seg=10))
    for o in VW:
        k.tag(o, "vishwaroopa")

    # Concentric mandala orbital rings, lotus petals, and radial ink starburst lines
    center = (0.0, 2.2, 2.45)
    MN = [
        k.torus("ring1", 1.35, 0.035, center, ink_black, rot=(90, 0, 0), seg=72, minor=6),
        k.torus("ring2", 2.05, 0.045, center, ink_black, rot=(90, 0, 0), seg=84, minor=6),
        k.torus("ring3", 2.85, 0.038, center, ink_black, rot=(90, 0, 0), seg=96, minor=6),
        k.torus("ring4", 3.65, 0.055, center, ink_black, rot=(90, 0, 0), seg=96, minor=6),
        k.torus("floor_ring1", 2.2, 0.04, (0.0, 0.2, 0.04), ink_white, seg=64, minor=4),
        k.torus("floor_ring2", 3.4, 0.05, (0.0, 0.2, 0.04), ink_white, seg=72, minor=4),
    ]
    for i in range(24):
        a = 2 * math.pi * i / 24
        r0, r1 = (1.35, 3.65) if i % 2 == 0 else (2.05, 4.4)
        p0 = (math.cos(a) * r0, 2.25, 2.45 + math.sin(a) * r0)
        p1 = (math.cos(a) * r1, 2.25, 2.45 + math.sin(a) * r1)
        MN.append(k.ribbon(f"mray_{i}", [p0, p1], [0.05, 0.012], ink_black, up=(0, 1, 0)))
    for i in range(12):
        a = 2 * math.pi * i / 12
        MN.append(k.disc(f"orb_{i}", 0.22, (math.cos(a) * 2.05, 2.22, 2.45 + math.sin(a) * 2.05), ink_black, rot=(90, 0, 0), seg=20))
    mnj = k.join(MN, "mandala")
    mnj.visible_shadow = False
    k.tag(mnj, "mandala")

    # Small Arjuna kneeling in lower foreground looking up at the Vishwaroopa
    arj = k.kit("krk_pandava_archer", (0.0, -2.5, 0.0), face=180, scale=0.88, m=ink_white)
    k.tag(arj, "arjuna_fig")

    k.light("AREA", (0.0, -4.5, 3.5), color=(1.0, 1.0, 1.0), energy=180, size=4.0, target=(0, 1.5, 2.0))
    k.camera((0.0, -6.4, 1.55), (0.0, 1.5, 2.15), lens=32)
    k.post(bloom=0.25, posterize=3, ink=1.0, ink_color=(0, 0, 0), saturation=0.0, contrast=18, vignette=0.15)
