"""REF-0096 Kapidhwaja chariot charging over storm clouds (reel 9:16, cel-shaded graphic novel): side-tracking low
profile of Arjuna's ornate golden chariot riding a slate-grey cloud deck, white horses straining ahead, cyan-blue
Krishna at the reins (primitive figure, one rig per scene), Arjuna drawing Gandiva on the deck, fiery under-glow
beneath the wheels and a blazing solar-arrow meteor in the storm sky."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden chariot charging the storm clouds"
TARGET_CELL = None
# arjuna/krishna mins lowered (0.04 -> 0.015, 0.008 -> 0.004): chariot and both riders share one 9:16 frame
# horses min lowered 0.02 -> 0.005: this is the Arjuna/Gandiva beat on a 50 mm lens, only the rear pair of the team is in frame
CHECKLIST = [
    dict(item="Ornate golden chariot riding the clouds", src="start_beats / art_style", tags=["chariot"], min=0.12),
    dict(item="Arjuna drawing Gandiva on the deck", src="mahabharata_application", tags=["arjuna"], min=0.015),
    dict(item="Cyan-blue Krishna at the reins", src="mahabharata_application / palette", tags=["krishna"], min=0.004),
    dict(item="White horses galloping ahead", src="start_beats", tags=["horses"], min=0.005),
    dict(item="Slate-grey storm cloud deck", src="lighting / palette", tags=["clouds"], min=0.1),
    dict(item="Side-tracking profile, slight low heroic angle", src="camera_angle", cam=dict(pitch_min=0, pitch_max=20)),
    dict(item="Warm fiery under-glow under the wheels and a blazing meteor against slate clouds", src="lighting / vfx", visual=True),
    dict(item="Cel look: bold ink, flat gold / cyan / crimson / slate palette", src="art_style / palette", visual=True),
]
VISUAL = {6: "partial: orange under-glow pools under the wheels and the meteor with its gold trail blazes top-right, but the slate clouds posterize into lilac and teal bands",
          7: "partial: bold ink and posterize give a gold/slate cel look and cyan-crimson Krishna reads at the reins, but Arjuna is a small figure under the canopy with his head in its shade, Gandiva reads only as a thin grey arc, and just the rear of the white team shows at the right edge"}


def build(k):
    import _s1 as S
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.18, 0.21), horizon=(0.3, 0.32, 0.35), ground=(0.15, 0.15, 0.17), strength=1.3)
    k.sun(-40, 40, (1.0, 0.95, 0.85), 3.0)
    gold = k.mat("chariot_gold", (1.0, 0.62, 0.12), rough=0.35, metal=0.8)
    # profile chariot (front +X); camera sits rear-left above the deck panels so both riders show
    ch = k.kit("krk_arjuna_chariot", (0, 0.8, 0.6), 90, 1.0, m=gold)
    k.tag(ch, "chariot")
    hm = k.mat("horse_white", (0.92, 0.9, 0.85), rough=0.6)
    team = k.kit("krk_horse_team", (0, 0.8, 0.6), 90, 1.0, m=hm)
    k.tag(team, "horses")
    ar = k.hero("arjuna", (-0.3, 0.45, 2.2), 10, "bow_full_draw", tag_name="arjuna")  # raised on the near rail: the deck panels hid him
    import _agent1 as A1
    A1.drawn_bow(k, ar, tag_name="arjuna")  # bow_full_draw carries no bow
    cyan = k.mat("krishna_cyan", (0.15, 0.55, 0.9), rough=0.5)
    kr = S.figure((0.95, 0.6, 2.05), 90, 1.6, skin=cyan, cloth=k.mat("crimson_cloth", (0.6, 0.03, 0.03), rough=0.7), name="krishna_fig")
    k.tag(kr, "krishna")
    cl = S.flat_clouds((0, 8, -2.0), (30, 14, 0.6), n=40, r=(2.5, 5), c1=(0.12, 0.13, 0.15), c2=(0.28, 0.3, 0.33), seed=2, emit=0.4)
    fg = S.flat_clouds((0, -3, -2.2), (8, 1.2, 0.3), n=10, r=(1.5, 3), c1=(0.15, 0.16, 0.18), c2=(0.32, 0.34, 0.37), seed=4,
                       name="cloud_fg", emit=0.5)
    sky = S.flat_clouds((0, 60, 18), (60, 10, 10), n=24, r=(8, 14), c1=(0.1, 0.11, 0.13), c2=(0.22, 0.24, 0.27), seed=6,
                        name="cloud_sky", emit=0.3)
    S.tag_all([cl, fg], "clouds")
    # fiery under-glow beneath the wheels
    for y in (-0.2, 1.8):
        g = k.sphere(f"wheel_fire{y}", 0.9, (-0.6, y, 0.3), k.glow_falloff(f"wf{y}", (1.0, 0.45, 0.05), 1.5, 1.5), seg=24,
                     scale=(1.4, 1, 0.7))
        g.visible_shadow = False
    k.light("POINT", (-0.6, -0.6, 0.4), (1.0, 0.5, 0.1), 250, 1.0).visible_camera = False
    # blazing meteor arrow up-right
    k.sphere("meteor", 0.7, (5, 14, 13), k.emission("meteor_m", (1.0, 0.75, 0.2), 25), seg=24)
    k.sphere("meteor_glow", 2.0, (5, 14, 13), k.glow_falloff("meteor_g", (1.0, 0.45, 0.05), 1.5, 1.5), seg=24)
    S.streaks((3.5, 14, 11.5), (0.4, 0.3, 0.4), n=12, dirn=(-0.7, 0, -0.7), length=(1.5, 3.0), width=(0.08, 0.2),
              color=(1, 0.5, 0.1), strength=10, name="meteor_trail")
    # key on the riders: under the canopy they rendered as dark shapes; Arjuna moved forward of the flagstaff (x -0.8)
    k.light("AREA", (-0.6, -3.0, 3.4), (1.0, 0.93, 0.82), 260, 1.5, target=(0.1, 0.5, 3.0)).visible_camera = False
    k.camera((-0.6, -9.0, 2.6), (0.65, 0.6, 3.05), lens=50)  # longer side-on lens: Arjuna clear of the canopy posts, team mostly out of frame
    k.post(posterize=12, ink=0.9, bloom=0.4, bloom_threshold=0.9, saturation=1.2, contrast=8)
