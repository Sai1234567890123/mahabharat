"""REF-0208 Day 17 climax, final beat: wide crimson-sunset silhouette of Krishna's chariot (kit Arjuna chariot +
white horse team) on the churned battlefield as Arjuna (rig) draws Gandiva at full stretch; Krishna sits at the reins
as a dark silhouette (primitive, one rig per scene); red-lit smoke plumes roll behind, ash drifts, fires glow on the
horizon under a blood-crimson sky. Low heroic angle, high-contrast live-action grade."""
TITLE = "Crimson sunset: Arjuna draws Gandiva on Krishna's chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna's chariot with ivory-white horses in silhouette", src="end_beats / palette", tags=["chariot"], min=0.06),
    dict(item="Arjuna drawing Gandiva on the chariot", src="end_beats", tags=["arjuna"], min=0.01),
    dict(item="Krishna at the reins", src="end_beats", tags=["krishna"], min=0.002),
    dict(item="Rolling red-lit smoke plumes and horizon fires", src="vfx_elements", tags=["smoke"], min=0.08),
    dict(item="Drifting battlefield ash / embers", src="vfx_elements", tags=["ash"], min=0.002),
    dict(item="Low-angle heroic chariot silhouette", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Crimson-orange sunset backlight, sharp warm rims, deep shadows", src="lighting", visual=True),
    dict(item="Scorched crimson, burnt amber, soot black, bronze highlights, ivory horses", src="palette", visual=True),
]
VISUAL = {6: 'partial: crimson-orange sunset backlight and deep shadows read, but there are no sharp warm rims on Arjuna or Krishna (lost in the dark chariot mass) and large bokeh embers clutter the frame', 7: 'partial: scorched crimson, burnt amber and soot black dominate with bronze wheel highlights, but the ivory horses show only as a pale strip at the left edge'}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.15, 0.02, 0.02), horizon=(0.95, 0.25, 0.12), ground=(0.08, 0.02, 0.01), strength=1.2)
    k.ground(c1=(0.05, 0.02, 0.012), c2=(0.3, 0.09, 0.05), scale=0.8, bump=0.8, rough=0.35)
    cam = (-1.5, -7.6, 1.15)
    k.sun(180, 5, color=(1.0, 0.35, 0.15), strength=4.0)
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), face=-90)
    hs = k.kit("krk_horse_team", (0, 0, 0), face=-90)
    for o in (ch, hs):
        k.tag(o, "chariot")
    a = k.hero("arjuna", (0.6, -0.6, 1.55), -100, "bow_full_draw")
    k.tag(a.rig, "arjuna")
    lh = S.hand_pos(a, "L")
    bow = k.bow(tuple(lh), h=1.9, m=k.mat("gandiva", (0.25, 0.12, 0.05), rough=0.4), rot=(0, 0, -10), draw=0.6)
    k.tag(bow, "arjuna")
    kr = S.figure(k, (-0.4, 0, 1.55), k.mat("krsil", (0.03, 0.015, 0.01), rough=0.8), h=1.6, arms="out", crown=True, name="krishna_sil")
    k.tag(kr, "krishna")
    rnd = random.Random(9)
    sm = k.mat_noise("smoke", (0.1, 0.02, 0.012), (0.65, 0.16, 0.07), scale=0.4, rough=1.0, bump=0.2)
    fire = k.emission("fire", (1.0, 0.35, 0.08), 15)
    S_ = []
    for i in range(11):
        x = rnd.uniform(-35, 35)
        y = rnd.uniform(35, 70)
        for j in range(4):
            S_.append(k.sphere(f"plume{i}_{j}", rnd.uniform(3, 5) + j * 1.2, (x + j * 2.0, y, 2 + j * 5), sm, seg=14,
                               scale=(1.3, 1, 0.9)))
        S_.append(S.haze(k, f"fire{i}", (x, y - 4, 1), 8, 3, cam, (1.0, 0.35, 0.08), 3.0, 1.3))
        S_.append(k.sphere(f"flame{i}", 0.8, (x, y - 5, 0.3), fire, seg=10, scale=(2, 1, 0.6)))
    S_.append(S.haze(k, "sunglow", (6, 80, 4), 40, 14, cam, (1.0, 0.45, 0.2), 1.6, 1.3))
    S.tag_all(k, S_, "smoke")
    k.tag(k.motes((0, -4, 2.5), (8, 4, 3), n=350, r=(0.02, 0.05), color=(1.0, 0.45, 0.15), strength=15, seed=3, name="ash"), "ash")
    # banner on the chariot (Hanuman pennant shape, plain)
    S.tag_all(k, S.flag(k, (-2.6, 0.2, 1.2), h=5.0, w=1.4, fh=0.9, m_pole=k.mat("pole", (0.05, 0.03, 0.02)),
                        m_cloth=k.mat("pennant", (0.6, 0.5, 0.35), rough=0.8), face=180, name="dhvaja"), "chariot")
    k.light("AREA", (6, 8, 3), color=(1.0, 0.3, 0.12), energy=2000, size=6, target=(0, 0, 2))
    k.light("AREA", (-4, -10, 2), color=(0.5, 0.15, 0.1), energy=150, size=6, target=(0, 0, 2))
    k.camera(cam, (-1.0, 0, 2.3), lens=28)
    k.post(mist=(25, 90, (0.7, 0.18, 0.08), 0.5), bloom=0.7, contrast=15, saturation=1.1, vignette=0.4, grain=0.02)
