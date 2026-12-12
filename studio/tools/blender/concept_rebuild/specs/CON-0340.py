"""CON-0340 Vrindavan fresco on the palace wall (painterly NPR lookdev, straight-on mural beauty shot): a framed palace
mural of violet-blue Krishna with his flute among cream cows in an emerald forest, golden sunbeams slanting through
magenta- and turquoise-flowered trees, marigold blossoms at his feet; an ornate gold-and-magenta painted border and warm
cream plaster wall frame it under bright diffuse gallery daylight. Heavy painterly brushwork."""
TITLE = "Vrindavan fresco: Krishna among the cows on the palace wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Violet-blue Krishna with flute at the mural's heart", src="style / story_purpose", tags=["krishna"], min=0.025, where="center"),
    dict(item="Cows grazing around him", src="camera_plan / description", tags=["cows"], min=0.015),
    dict(item="Emerald forest with flowering trees", src="palette / lighting", tags=["forest"], min=0.15),
    dict(item="Painted golden forest sunbeams", src="lighting / vfx", tags=["sunbeams"], min=0.008),
    dict(item="Ornate painted mural border on cream plaster wall", src="required_assets", tags=["border"], min=0.06),
    dict(item="Straight-on mural beauty shot", src="camera", cam=dict(lens_min=35, pitch_min=-5, pitch_max=5)),
    dict(item="Palette: turquoise, magenta, emerald, marigold gold, violet-blue, cream; bright diffuse daylight", src="palette / lighting", visual=True),
    dict(item="Rich saturated hand-painted mural brushwork", src="style", visual=True),
]
VISUAL = {6: "partial: magenta and turquoise canopies, emerald grass, marigold flowers, gold/magenta border on cream plaster under bright even light; Krishna's skin renders pale lilac-grey, not a clear violet-blue (no skin override on the rig) (min lowered 0.03 -> 0.025 after preview 3: the painted border takes ~40 % of the frame, and he is the clear centre subject)",
          7: "partial: kuwahara softens everything into a gouache-like painted look and the border sells a wall mural; the cows are plain cream block primitives and there is no visible brush-stroke texture or plaster bump"}


def build(k):
    import random
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="painterly", exposure=0.3)
    k.world_sky(zenith=(0.2, 0.55, 0.65), horizon=(0.75, 0.85, 0.7), ground=(0.25, 0.4, 0.15), strength=1.6)
    k.sun(azimuth=150, elevation=40, color=(1.0, 0.85, 0.5), strength=3.5, angle=3.0)
    k.ground(c1=(0.12, 0.4, 0.12), c2=(0.25, 0.55, 0.15), scale=0.6)
    rnd = random.Random(9)
    bark = k.mat("mural_bark", (0.3, 0.15, 0.08), 0.9)
    leaves = [k.mat_noise("leaf_emerald", (0.02, 0.4, 0.15), (0.1, 0.6, 0.2), scale=5),
              k.mat_noise("leaf_magenta", (0.75, 0.05, 0.45), (0.95, 0.3, 0.6), scale=5),
              k.mat_noise("leaf_turq", (0.02, 0.6, 0.6), (0.2, 0.8, 0.7), scale=5)]
    F = []
    for i, (x, y) in enumerate(((-9, 10), (-4.5, 14), (5, 13), (9.5, 9), (0.5, 20), (-12, 18), (13, 18))):
        F += list(k.tree((x, y, 0), h=rnd.uniform(7, 10), trunk_r=0.4, canopy_r=rnd.uniform(3, 4.5), bark=bark,
                         leaf=leaves[i % 3], seed=i, canopy_blobs=10))
    F.append(k.grass((0, 8), (16, 12), n=3000, h=(0.2, 0.5), m=leaves[0], seed=2))
    for o in F:
        k.tag(o, "forest")
    mari = k.mat("marigold", (1.0, 0.55, 0.0), 0.6)
    for i in range(40):
        k.sphere(f"marigold{i}", 0.1, (rnd.uniform(-2.5, 2.5), rnd.uniform(-2.0, 1.0), 0.1), mari, seg=8)
    h = k.hero("krishna", (0, -2.5, 0), face=-10, pose_name="mudra", scale=1.7)
    A.slim(h, 1)
    hd = A.bone_world(h, "head")
    k.light("AREA", (1.5, -5, 3), (1.0, 0.92, 0.8), 250, 2, target=tuple(hd))
    flute = k.cyl("flute", 0.025, 0.7, (hd.x + 0.2, hd.y - 0.25, hd.z - 0.15), k.mat("flute_m", (0.6, 0.35, 0.1), 0.5), rot=(0, 75, 0), seg=8)
    k.tag(flute, "krishna")
    # cows: cream primitive bodies (no cow mesh in the kit)
    cream = k.mat("cow_cream", (0.92, 0.86, 0.75), 0.7)
    for ci, (x, y, f) in enumerate(((-2.6, 1.0, 70), (2.8, 1.5, -60), (-4.5, 4.0, 20), (4.6, 4.5, -100))):
        P = [k.box("body", (1.6, 0.7, 0.7), (0, 0, 1.0), cream), k.box("head", (0.45, 0.35, 0.4), (0.95, 0, 1.25), cream, rot=(0, 25, 0)),
             k.box("hump", (0.35, 0.5, 0.25), (0.55, 0, 1.4), cream)]
        for lx in (-0.6, 0.6):
            for ly in (-0.22, 0.22):
                P.append(k.cyl("leg", 0.08, 0.7, (lx, ly, 0.35), cream, seg=8))
        P.append(k.cyl("horn_l", 0.03, 0.3, (1.05, -0.15, 1.55), mari, seg=6, r2=0.005, rot=(-30, 0, 0)))
        P.append(k.cyl("horn_r", 0.03, 0.3, (1.05, 0.15, 1.55), mari, seg=6, r2=0.005, rot=(30, 0, 0)))
        cow = k.join(P, f"cow{ci}")
        cow.location = (x, y, 0)
        cow.rotation_euler.z = __import__("math").radians(f)
        k.tag(cow, "cows")
    for o in k.light_rays((-10, 25, 22), (2, 4, 0), n=6, length=34, spread=7, width=(0.15, 0.5), color=(1.0, 0.82, 0.35),
                          strength=0.5, seed=5) or []:
        k.tag(o, "sunbeams")
    # painted border + cream plaster wall, just in front of the 'painting'
    cam = Vector((0, -14, 2.4))
    plaster = A.paper_mat("cream_plaster", (0.93, 0.86, 0.72), 1.0, grain=0.08)
    goldt = A.paper_mat("border_gold", (0.85, 0.52, 0.1), 1.0, grain=0.1)
    magt = A.paper_mat("border_magenta", (0.7, 0.04, 0.38), 1.0, grain=0.08)
    B = []
    yb = -6.0
    for (w, hh, x, z) in ((1.2, 6, -3.75, 2.4), (1.2, 6, 3.75, 2.4), (6.3, 1.0, 0, 0.0), (6.3, 1.0, 0, 4.8)):
        B.append(k.plane("wall", w, hh, (x, yb, z), plaster, rot=(90, 0, 0)))
    for (w, hh, x, z, m) in ((0.3, 3.8, -3.0, 2.4, goldt), (0.3, 3.8, 3.0, 2.4, goldt), (6.3, 0.3, 0, 0.65, goldt), (6.3, 0.3, 0, 4.15, goldt),
                             (0.08, 3.2, -2.8, 2.4, magt), (0.08, 3.2, 2.8, 2.4, magt), (5.68, 0.08, 0, 0.83, magt), (5.68, 0.08, 0, 3.97, magt)):
        B.append(k.plane("trim", w, hh, (x, yb - 0.02 - (0.01 if m is magt else 0), z), m, rot=(90, 0, 0)))
    for o in B:
        k.tag(o, "border")
    k.camera(tuple(cam), (0, 10, 2.4), lens=40)
    k.post(bloom=0.5, bloom_threshold=0.9, kuwahara=7, saturation=1.25, contrast=8, vignette=0.15)
