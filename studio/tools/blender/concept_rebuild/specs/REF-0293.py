"""REF-0293 Gandhamadana forest (Bhima meets Hanuman): low heroic angle up at a colossal mossy granite Hanuman
statue (primitive build: no Hanuman rig) holding a gada, a carved halo behind its head, waterfalls cascading off its
shoulders and the cliff beside it, humid silver jungle mist, golden sun-shafts through the canopy; tiny Bhima
(primitive figure) at its feet for scale. Photoreal mythological environment."""
TITLE = "Colossal mossy Hanuman statue with waterfalls; tiny Bhima at its feet"
TARGET_CELL = (1, 1)
CHECKLIST = [
    dict(item="Colossal mossy stone Hanuman statue with gada", src="start_beats / middle_beats", tags=["statue"], min=0.15),
    dict(item="Waterfalls cascading off the statue and cliffs", src="middle_beats / vfx_elements", tags=["waterfalls"], min=0.015),
    dict(item="Tiny Bhima for colossal scale", src="mahabharata_application", tags=["bhima"], min=0.0008),
    dict(item="Dense jungle foliage, ferns and trees", src="art_style / palette", tags=["jungle"], min=0.1),
    dict(item="Golden sun-shafts through the canopy", src="lighting / vfx_elements", tags=["shafts"], min=0.03),
    dict(item="Low heroic angle staring up at colossal limbs", src="camera_angle", cam=dict(z_max=2.0, pitch_min=8)),
    dict(item="Diffused misty forest light with intense golden sun-shafts", src="lighting", visual=True),
    dict(item="Deep moss green, weathered granite grey, humid mist silver, warm temple gold", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.4, 0.45, 0.45), horizon=(0.75, 0.78, 0.72), ground=(0.12, 0.15, 0.08), strength=1.0)
    k.ground(c1=(0.04, 0.08, 0.02), c2=(0.14, 0.2, 0.07), scale=0.8)
    cam = (2.0, -14, 1.2)
    rnd = random.Random(3)
    moss = k.mat_noise("mossstone", (0.12, 0.14, 0.1), (0.25, 0.33, 0.12), scale=1.5, rough=0.9, bump=0.9)
    gran = k.mat_noise("granite", (0.18, 0.19, 0.18), (0.38, 0.4, 0.36), scale=2, rough=0.9, bump=0.7)
    st, gd = S.brute(k, (0, 8, 0), h=22, m=moss, dark=gran, face=-10, horns=False, weapon="mace", wm=gran)
    k.tag(st, "statue"); k.tag(gd, "statue")
    hc = Vector((0, 9.5, 22 * 0.85 + 0.6))
    k.tag(S.ornate_halo(k, hc, 4.2, cam, moss, teeth=20, name="stonehalo"), "statue")
    k.tag(k.box("plinth", (12, 10, 2.2), (0, 8, 1.1), gran), "statue")
    # cliff + waterfalls
    cliff = k.box("cliff", (14, 10, 40), (-16, 16, 12), gran, rot=(0, 0, 15))
    k.tag(cliff, "jungle")
    wm = k.emission("water", (0.85, 0.9, 0.9), 2.2)
    W = []
    for i, (x, y, top, w) in enumerate(((-9.5, 12, 30, 2.6), (3.6, 6.0, 15.5, 0.9), (-3.4, 6.2, 15.5, 0.8), (-12, 14, 22, 1.8))):
        W.append(k.ribbon(f"fall{i}", [(x, y, top), (x + 0.1, y - 0.3, top * 0.5), (x + 0.2, y - 0.6, 0)], [w, w * 1.2, w * 1.6], wm,
                          up=(0, 1, 0)))
        W.append(S.haze(k, f"spray{i}", (x, y - 1.2, 1.5), w * 4, 3, cam, (0.9, 0.95, 0.95), 1.0, 1.4))
    S.tag_all(k, W, "waterfalls")
    # jungle: trees, ferns, hanging vines
    leaf = k.mat_noise("leaf", (0.02, 0.1, 0.02), (0.12, 0.3, 0.06), scale=3, rough=0.8)
    bark = k.mat_noise("bark", (0.05, 0.04, 0.03), (0.15, 0.12, 0.08), scale=4, rough=0.9)
    J = []
    for i, (x, y) in enumerate(((-9, -2), (10, 0), (13, 10), (-6, -6), (8, -7))):
        J.extend(k.tree((x, y, 0), h=rnd.uniform(14, 20), trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf, seed=i, name=f"tree{i}"))
    for i in range(12):
        J.append(k.fern_card((rnd.uniform(-8, 8), rnd.uniform(-9, -3), 0), size=rnd.uniform(1.5, 3), m=leaf, seed=i, name=f"fern{i}",
                             rot=(90, 0, rnd.uniform(-30, 30))))
    for i in range(10):
        x = rnd.uniform(-7, 7)
        J.append(k.ribbon(f"vine{i}", [(x, 4, 20), (x + 0.2, 4, 12), (x, 4, rnd.uniform(3, 8))], [0.12, 0.1, 0.05], leaf, up=(0, 1, 0)))
    S.tag_all(k, [j for j in J if j is not None], "jungle")
    # tiny Bhima at the plinth
    k.tag(S.figure(k, (1.5, 2.2, 2.2), k.mat("bhima", (0.25, 0.12, 0.06), rough=0.6), h=1.8, robe=False, arms="down", name="bhima"), "bhima")
    # sun shafts + mist
    R = k.light_rays((10, 20, 40), (-2, 2, 0), n=9, length=45, spread=10, width=(0.4, 1.6), color=(1.0, 0.8, 0.4), strength=0.9, seed=4)
    S.tag_all(k, R, "shafts")
    S.tag_all(k, [S.haze(k, f"mist{i}", (rnd.uniform(-6, 6), 6 + i * 4, 3 + i * 2), 30, 6, cam, (0.85, 0.88, 0.85), 0.6, 1.4)
                  for i in range(3)], "mist")
    k.sun(160, 45, color=(1.0, 0.82, 0.5), strength=3.0)
    k.light("AREA", (0, -10, 6), color=(0.8, 0.85, 0.8), energy=600, size=8, target=(0, 8, 10))
    k.camera(cam, (0, 8, 14), lens=24)
    k.post(mist=(10, 60, (0.7, 0.74, 0.7), 0.45), bloom=0.5, contrast=10, saturation=1.0, vignette=0.35)
