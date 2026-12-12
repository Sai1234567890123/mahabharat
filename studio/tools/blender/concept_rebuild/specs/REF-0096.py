"""REF-0096 Kapidhwaja chariot charge (reel rebuild, original Mahabharata scene): side-tracking profile of Krishna and
Arjuna's golden chariot charging across Kurukshetra, four white horses at the gallop in front, Krishna (primitive,
blue skin, yellow cloth) driving, Arjuna (rig) at full draw of Gandiva behind him, ape banner on the pole; warm fiery
under-glow beneath the wheels, stylised dust/cloud billows, horizontal manga speed lines, slate-grey storm sky;
cel-shaded (anime posterize + ink)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Kapidhwaja Charge: Horses, Krishna, Gandiva"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Four white horses galloping ahead of the chariot", src="start_beats / mahabharata_application", tags=["horses"], min=0.04),
    dict(item="Ornate golden chariot with wheels", src="blender_tasks / art_style", tags=["chariot"], min=0.08),
    dict(item="Krishna as charioteer (blue skin, at the reins)", src="mahabharata_application / palette", tags=["krishna"], min=0.004),
    dict(item="Arjuna drawing Gandiva", src="mahabharata_application", tags=["arjuna"], min=0.01),
    dict(item="Fiery under-glow and cloud billows beneath the wheels", src="lighting / vfx_elements", tags=["underglow"], min=0.01),
    dict(item="Radial / horizontal manga speed lines", src="vfx_elements / art_style", tags=["speed"], min=0.003),
    dict(item="Side-tracking profile at chariot-deck height", src="camera_angle", cam=dict(z_max=3.0, lens_max=35, pitch_max=0)),
    dict(item="Slate-grey storm sky, burnished gold, cyan-blue skin, crimson cloth, fiery orange; cel look", src="palette / lighting / art_style", visual=True),
]
VISUAL = {7: "partial: burnished gold chariot, blue-skinned Krishna in crimson/yellow, fiery orange billows and cel ink read; storm clouds read as slate-grey boulder shapes, Arjuna mostly hidden behind the deck panels, lead horses cropped at frame right"}
CAM = (1.7, -7.4, 2.4)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1, _agent2 as A2, _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.32, 0.36), horizon=(0.55, 0.55, 0.56), ground=(0.12, 0.1, 0.08), strength=1.0)
    k.sun(azimuth=25, elevation=30, color=(1.0, 0.85, 0.65), strength=3.0)
    k.ground(size=400, c1=(0.3, 0.22, 0.14), c2=(0.42, 0.32, 0.2), scale=0.4)
    # slate storm cloud wall behind
    cm = k.mat_noise("storm_m", (0.2, 0.21, 0.25), (0.36, 0.37, 0.42), scale=0.1, rough=1.0, bump=0.2)
    k.tag(A2.cloud_bank((0, 45, 14), (40, 6, 12), n=26, r=(6, 12), m=cm, seed=3, name="storm", disp=2.5), "sky")
    # chariot + team rolling toward +X
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), 90, 1.0)
    k.tag(ch, "chariot")
    team = k.kit("krk_horse_team", (0, 0, 0), 90, 1.0)
    k.tag(team, "horses")
    ban = k.kit("krk_ape_banner", (-1.3, 0.3, 0.9), 90, 0.55)
    k.tag(ban, "chariot")
    # Krishna driving (primitive: no second rig allowed)
    skin = k.mat("krishna_skin", (0.08, 0.32, 0.75), 0.5)
    cloth = k.mat("pitambara", (0.95, 0.7, 0.1), 0.6)
    crown = k.mat("crown_gold", (1.0, 0.7, 0.2), 0.3, metal=1.0)
    kr = _agent3.charioteer(k, (0.35, 0.0, 1.07), skin, cloth, armor=k.mat("kr_sash", (0.7, 0.06, 0.05), 0.6), crown=crown, s=1.0)
    k.tag(kr, "krishna")
    # Arjuna at full draw on the rear of the deck, firing ahead (+X)
    h = k.hero("arjuna", (-0.7, -0.55, 1.07), face=0, pose_name="bow_full_draw", scale=1.15, tag_name="arjuna")
    _agent3.no_hero_subsurf()
    grip, sp = _agent1.drawn_bow(k, h, tag_name="arjuna")
    tip = grip + (grip - sp).normalized() * 0.4
    k.tag(k.arrow(tuple(sp), tuple(tip), r=0.01, m=k.mat("shaft", (0.4, 0.28, 0.14)), head_m=k.emission("tip_m", (1, 0.7, 0.2), 20)), "arjuna")
    # fiery under-glow + dust/cloud billows under the wheels
    gm = k.mat_noise("billow_m", (0.7, 0.36, 0.16), (0.9, 0.55, 0.3), scale=0.3, rough=1.0, bump=0.2)
    k.tag(A2.cloud_bank((0.0, 0.6, 0.2), (3.2, 1.0, 0.25), n=12, r=(0.45, 0.9), m=gm, seed=7, name="billows", disp=0.15), "underglow")
    k.tag(A2.cloud_bank((-2.0, -1.5, 0.3), (2.5, 1.2, 0.5), n=10, r=(0.7, 1.4), m=gm, seed=8, name="billows_b", disp=0.2), "underglow")
    # cloud-sea carpet the team gallops over (fills the lower frame)
    sea = k.mat_noise("sea_m", (0.32, 0.2, 0.14), (0.55, 0.36, 0.22), scale=0.2, rough=1.0, bump=0.2)
    k.tag(A2.cloud_bank((2.0, -3.4, -0.5), (7.0, 2.0, 0.3), n=26, r=(0.8, 1.6), m=sea, seed=11, name="cloud_sea", disp=0.25), "sky")
    for x in (-0.6, 0.6):
        k.tag(k.sphere(f"underglow{x}", 0.9, (x, -1.2, 0.35), k.glow_falloff(f"ug_m{x}", (1.0, 0.45, 0.08), 1.5, 2), seg=24, scale=(1.6, 0.6, 0.5)), "underglow")
    k.light("POINT", (0, -1.6, 0.25), color=(1.0, 0.45, 0.1), energy=600, size=0.5)
    # horizontal speed lines
    k.tag(A2.speed_lines((-1, -3.0, 0.6), n=14, spread=(5, 0.3), length=(2, 5), dirn=(-1, 0, 0), color=(1.0, 0.95, 0.85), strength=2.0, seed=2), "speed")
    k.tag(A2.speed_lines((0, 3, 6.5), n=16, spread=(6, 0.5), length=(4, 9), dirn=(-1, 0, 0), color=(0.8, 0.85, 0.95), strength=1.5, seed=4, name="speed_b"), "speed")
    k.light("AREA", (4, -6, 4), color=(0.9, 0.9, 1.0), energy=1500, size=4, target=(0.5, 0, 1.8))
    k.camera(CAM, (1.7, 0, 1.6), lens=24)
    k.post(bloom=0.5, posterize=10, ink=0.9, saturation=1.2, contrast=12, vignette=0.3)
