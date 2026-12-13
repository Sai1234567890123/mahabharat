"""CON-0156 Hoysala soapstone Krishna sculpture, makara-torana archways, and palace/temple relief detailing.
Real-world photorealistic Hoysala chloritic schist temple architecture: polished dark charcoal soapstone Venugopala
(flute-playing Krishna) idol framed inside an ornate makara-torana arch & lathe-turned pillars with sandstone surround."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hoysala Soapstone Venugopala Krishna and Makara-Torana"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Polished charcoal soapstone Venugopala Krishna idol with flute", src="original_shot_description / lighting_plan", tags=["idol"], min=0.04, where="center"),
    dict(item="Intricately carved makara-torana archway and lathe-turned soapstone pillars", src="original_shot_description / camera_plan", tags=["torana"], min=0.12),
    dict(item="Warm sandstone temple frieze walls and carved ceiling surround", src="lighting_plan / style", tags=["temple"], min=0.14),
    dict(item="Polished temple stone floor with warm bounced highlights", src="style palette", tags=["ground"], min=0.06, where="lower_third"),
    dict(item="Eye-level full frontal medium architectural sculpture framing", src="original_shot_description / camera_plan", cam=dict(lens_min=36, z_min=1.2, z_max=1.9, pitch_min=-5, pitch_max=6)),
    dict(item="Soft specular sheen on polished black soapstone vs warm golden-ochre sandstone surround", src="lighting_plan / style", visual=True),
]
VISUAL = {
    5: "partial: the idol now reads near-black soapstone with a soft sheen in a dark recess, but the lathe pillars and pedestal render pale grey, the sandstone walls are flat pale cream with no frieze carving, and the makara-torana crown sits above the frame",
}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.42, 0.72), horizon=(0.76, 0.74, 0.68), ground=(0.2, 0.16, 0.12), strength=0.95)
    k.sun(azimuth=30, elevation=48, color=(1.0, 0.92, 0.78), strength=1.6, angle=5.0)

    # Temple floor
    fl_m = k.mat_noise("temple_floor", (0.18, 0.15, 0.12), (0.3, 0.25, 0.2), scale=0.8, rough=0.35, bump=0.2)
    fl = k.plane("temple_floor", 60, 60, (0, 6, 0.35), fl_m)  # raised plinth floor so it reads from the eye-level camera
    k.tag(fl, "ground")

    # Warm sandstone temple surround & carved ceiling frieze
    sand = k.mat_noise("hoysala_sandstone", (0.36, 0.24, 0.13), (0.5, 0.35, 0.19), scale=1.0, rough=0.72, bump=0.45)
    dark_recess = k.mat("velvet_recess", (0.025, 0.022, 0.022), rough=0.85)
    TM = [
        k.box("wall_back", (12.0, 0.5, 6.0), (0.0, 2.2, 3.0), dark_recess),
        k.box("wall_l", (3.5, 1.2, 5.5), (-3.2, 1.4, 2.75), sand),
        k.box("wall_r", (3.5, 1.2, 5.5), (3.2, 1.4, 2.75), sand),
        k.box("frieze_top", (10.0, 1.6, 1.2), (0.0, 1.3, 4.1), sand),
    ]
    for o in TM:
        k.tag(o, "temple")

    # Polished dark charcoal Hoysala soapstone material (chloritic schist)
    soapstone = k.mat_noise("soapstone_schist", (0.055, 0.058, 0.062), (0.11, 0.115, 0.12), scale=2.0, rough=0.22, bump=0.28)
    soap_hi = k.mat("soapstone_polished", (0.012, 0.012, 0.014), rough=0.42, spec=0.35)  # darker, less mirror: read black, not silver

    # Lathe-turned soapstone pillars, carved pedestal & makara-torana archway
    TR = [
        k.box("idol_pedestal", (1.6, 1.0, 0.65), (0.0, 1.2, 0.325), soapstone),
        k.pillar((-1.15, 1.05, 0.0), h=2.65, r=0.24, m=soapstone, bands=9, name="lathe_pL"),
        k.pillar((1.15, 1.05, 0.0), h=2.65, r=0.24, m=soapstone, bands=9, name="lathe_pR"),
        k.arch((-1.15, 1.05, 2.75), (1.15, 1.05, 2.75), rise=0.85, thick=0.34, m=soapstone, name="makara_arch", pointed=0.8),
        k.sphere("kirtimukha", 0.24, (0.0, 0.95, 3.55), soap_hi, seg=14, scale=(1.2, 0.7, 1.0)),
    ]
    for i in range(9):
        a = math.pi * i / 8.0
        TR.append(k.sphere(f"torana_boss{i}", 0.11, (-math.cos(a) * 1.15, 0.96, 2.75 + math.sin(a) * 0.85), soap_hi, seg=10))
    for o in TR:
        k.tag(o, "torana")

    # Intricately carved polished dark soapstone Venugopala (flute-playing Krishna) idol
    h = k.hero("krishna", (0.0, 1.2, 0.65), face=0, pose_name="mudra", scale=1.0, silhouette=soap_hi, tag_name="idol")
    flute = k.cyl("venu_flute", 0.016, 0.55, (-0.23, 0.97, 2.09), soap_hi, seg=14, rot=(0, 82, 10))
    k.tag(flute, "idol")

    # Cool diffused interior fill + golden-ochre bounced rim on polished soapstone
    k.light("AREA", (0.0, -2.5, 2.6), color=(0.82, 0.88, 1.0), energy=150, size=3.0, target=(0, 1.2, 1.65)).visible_camera = False
    k.light("AREA", (2.2, -1.8, 1.2), color=(1.0, 0.78, 0.42), energy=110, size=2.0, target=(0, 1.2, 1.65)).visible_camera = False
    k.light("AREA", (-2.2, -1.8, 1.2), color=(1.0, 0.78, 0.42), energy=110, size=2.0, target=(0, 1.2, 1.65)).visible_camera = False

    k.camera((0.0, -3.6, 1.25), (0.0, 1.2, 1.2), lens=36)
    k.post(mist=(10, 50, (0.28, 0.25, 0.22), 0.22), bloom=0.35, contrast=9, saturation=1.02, vignette=0.22)
