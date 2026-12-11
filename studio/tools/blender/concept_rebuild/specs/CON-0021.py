"""CON-0021 Carved Sandstone Backdrop Depth (Hastinapur sabha): 50 mm medium portrait of a royal speaker (Krishna) in
front of deep layered rows of carved lotus sandstone columns catching warm rim highlights, falling into creamy
architectural bokeh. 3D lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Carved Sandstone Backdrop Depth"
CHECKLIST = [
    dict(item="Royal speaker in medium portrait, centre", src="description / camera", tags=["speaker"], min=0.08, where="center"),
    dict(item="Deep layered carved lotus sandstone columns behind", src="description / assets", tags=["columns"], min=0.2),
    dict(item="50 mm portrait lens with creamy architectural bokeh", src="camera", cam=dict(lens_min=45, lens_max=60, dof=True)),
    dict(item="Warm molten-gold rim on columns and speaker vs indigo shadow", src="lighting", visual=True),
    dict(item="Regal splendour, devotional grandeur", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {3: "partial: warm molten-gold light on the sandstone columns and on Krishna reads strongly; the indigo shadow side is too weak (frame is almost all warm) and the background blur is mild rather than creamy bokeh", 4: "pass: regal Krishna in a mudra framed medium by layered carved columns reads as a royal-court portrait (lotus carving reads as plain ring bands)"}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.04), horizon=(0.05, 0.04, 0.08), ground=(0.02, 0.02, 0.04), strength=1.0)
    k.ground(c1=(0.2, 0.13, 0.08), c2=(0.3, 0.2, 0.12), scale=0.5)
    sand = k.mat_noise("sandstone", (0.45, 0.27, 0.14), (0.62, 0.4, 0.22), scale=4, rough=0.75, bump=0.6)
    lotus = k.mat("lotus_band", (0.7, 0.45, 0.2), 0.5)
    for row, y in enumerate((3.0, 6.5, 10.5, 15.0)):
        for x in (-4.5, -1.6, 1.6, 4.5):
            xx = x + (0.8 if row % 2 else 0.0)
            k.tag(k.pillar((xx, y, 0), h=6.0, r=0.42, m=sand, bands=6, name=f"col{row}_{x}"), "columns")
            for zz in (1.6, 3.4):
                k.tag(k.torus(f"lotus{row}_{x}_{zz}", 0.5, 0.09, (xx, y, zz), lotus, scale=(1, 1, 1.6)), "columns")
    k.tag(k.box("back_wall", (30, 0.5, 8), (0, 19, 4), sand), "columns")
    k.hero("krishna", (0, 0, 0), face=8, pose_name="mudra", tag_name="speaker")
    k.sun(azimuth=200, elevation=20, color=(1.0, 0.62, 0.25), strength=3.0)          # warm molten rim from behind
    k.light("AREA", (2.5, 8, 4), color=(1.0, 0.6, 0.25), energy=2500, size=3, target=(0, 6, 2))   # pillar bounce
    k.light("AREA", (2.0, 1.5, 2.2), color=(1.0, 0.7, 0.35), energy=400, size=1.5, target=(0, 0, 1.6))   # rim on the speaker
    k.light("AREA", (-2.5, -4, 2.0), color=(0.35, 0.4, 0.9), energy=250, size=3, target=(0, 0, 1.5))    # indigo fill
    k.camera((0.3, -3.6, 1.55), (0.0, 0.0, 1.35), lens=50, dof_target=(0, 0, 1.5), fstop=1.8)
    k.post(bloom=0.6, bloom_threshold=0.85, vignette=0.4, contrast=10, saturation=1.1)
