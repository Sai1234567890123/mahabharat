"""REF-0046 Lone hero vs army: a misty dark stone gateway opens onto rose-red haze where a lone mace-bearer
(Bhima's wrathful vow; built from the Arjuna rig as a silhouette, no Bhima rig) faces a horde under a blood-red moon.
The reel was recorded sideways (frames rotated 90 deg); TARGET_CELL (5, 5) is the gateway/rose-haze frame, whose dark
bands land top and bottom either way. Score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Lone Mace-Bearer in the Rose-Haze Gateway"
TARGET_CELL = (5, 5)
CHECKLIST = [
    dict(item="Misty dark stone gateway framing the shot", src="middle_beats", tags=["gateway"], min=0.25),
    dict(item="Lone hero silhouette with a heavy gada", src="middle_beats / mahabharata_application", tags=["hero"], min=0.003),
    dict(item="Demon horde / army in the haze", src="end_beats / shot_scale", tags=["army"], min=0.01),
    dict(item="Blood-red moon", src="end_beats / palette", tags=["moon"], min=0.003),
    dict(item="Swirling dark ash / embers", src="atmosphere / vfx", tags=["ash"], min=0.001),
    dict(item="Low camera looking out through the gate", src="camera_angle", cam=dict(z_max=1.6)),
    dict(item="Cold slate stone vs blood-crimson rose haze, apocalyptic mood", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: cold slate gateway frames a rose-crimson haze with red moon and horde; golden energy fist (end beat) not in this frame"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((0, -13, 1.1))
    k.world_sky(zenith=(0.25, 0.08, 0.1), horizon=(0.85, 0.42, 0.45), ground=(0.2, 0.08, 0.08), strength=1.0)
    k.sun(azimuth=180, elevation=12, color=(1.0, 0.5, 0.45), strength=1.5)
    k.ground(c1=(0.08, 0.07, 0.07), c2=(0.16, 0.13, 0.13), scale=0.4)
    stone = k.mat_noise("slate", (0.05, 0.06, 0.07), (0.13, 0.14, 0.15), scale=2.5, rough=0.85, bump=0.6)
    G = [k.box("gate_L", (3.5, 3, 16), (-3.7, -4, 8), stone), k.box("gate_R", (3.5, 3, 16), (3.7, -4, 8), stone),
         k.box("lintel", (13, 3.4, 5), (0, -4, 9.5), stone), k.box("lintel2", (14, 3.8, 1.0), (0, -4, 6.8), stone),
         k.box("threshold", (13, 6, 0.4), (0, -5, 0.2), stone)]
    for i, z in enumerate((2, 4.5, 7)):
        G.append(k.box(f"bandL{i}", (3.8, 3.3, 0.35), (-3.7, -4, z), stone))
        G.append(k.box(f"bandR{i}", (3.8, 3.3, 0.35), (3.7, -4, z), stone))
    _s5.tag_all(k, G, "gateway")
    sil = k.silhouette_mat("sil", (0.03, 0.015, 0.015))
    h = k.hero("arjuna", (0.3, -0.5, 0), face=180, pose_name="braced", silhouette=sil)
    g = k.kit("krk_gada", (0.9, -0.9, 0), face=20, m=sil)
    g.rotation_euler = (0.2, -0.3, 0.3)
    k.tag(h.rig, "hero"); k.tag(g, "hero")
    army = k.silhouette_mat("army", (0.25, 0.08, 0.09))
    A = [_s5.crowd(k, -18, 18, 22, 34, 160, army, h=(1.7, 2.3), arms_up=0.6, seed=3, name="horde")]
    A.append(_s5.spear_row(k, -18, 18, 28, 50, h=(3, 4.5), m=army, seed=4, name="horde_spears"))
    _s5.tag_all(k, A, "army")
    moon, glow = _s5.sun_disc(k, (-6, 160, 30), 7, cam, color=(1.0, 0.12, 0.06), strength=12, glow=3.0, name="moon")
    k.tag(moon, "moon")
    k.tag(k.motes((0, 4, 3), (3, 6, 3), n=260, r=(0.03, 0.07), color=(1.0, 0.35, 0.15), strength=6, seed=5, name="ash"), "ash")
    k.light("AREA", (0, -16, 6), color=(0.45, 0.65, 0.8), energy=1500, size=8, target=(0, -4, 4))
    k.camera(tuple(cam), (0, 10, 2.8), lens=26)
    k.post(mist=(8, 70, (0.8, 0.38, 0.4), 0.6), bloom=0.6, bloom_threshold=1.0, vignette=0.4, contrast=8)
