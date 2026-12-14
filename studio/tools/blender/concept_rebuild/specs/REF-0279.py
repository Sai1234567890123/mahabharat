"""REF-0279 end beat as a Mahabharata frame (9:16): Arjuna's leap at Kurukshetra. Low heroic three-quarter view up at
his golden war chariot as the four white horses rear skyward out of a billowing ochre dust plume, while Arjuna vaults
high above the team drawing Gandiva, a crisp dark silhouette against a blazing golden sun burst and sculpted charcoal
storm clouds. Golden-hour CGI-painting look. (One rig: Arjuna; horses are kit meshes tipped up, not a rear-up rig.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna vaults over the rearing team"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Airborne archer drawing a glowing bow above the team", src="end_beats", tags=["arjuna"], min=0.02, where="upper_half"),
    dict(item="Four white warhorses rearing skyward", src="middle_beats", tags=["horses"], min=0.04),
    dict(item="Golden war chariot with bronze trim", src="start_beats / palette", tags=["chariot"], min=0.03),
    dict(item="Thick billowing hoof and wheel dust plume", src="vfx_elements", tags=["dust"], min=0.06),
    dict(item="Sculpted storm clouds with charcoal undersides", src="art_style / lighting", tags=["clouds"], min=0.08),
    dict(item="Low upward heroic three-quarter camera with leap headroom", src="camera_angle / shot_scale", cam=dict(z_max=1.2, pitch_min=8)),
    dict(item="Rim-lit golden sun burst behind the archer, warm gold edges on dust", src="lighting / end_beats", visual=True),
    dict(item="Palette: molten gold, toasted amber dust, ivory coats, charcoal clouds", src="palette", visual=True),
]
VISUAL = {
    6: "partial: big golden sun disc and gold-rimmed horses, dust and chariot; Arjuna hangs just above the disc rather than silhouetted inside it, the aura is a plain white ring, and there are no crepuscular rays",
    7: "pass: molten gold sky and ground, toasted amber dust billows, ivory horse coats, bronze-gold chariot trim, darker brown-charcoal cloud masses",
}


def build(k):
    import math
    import bpy
    import _agent1 as a1
    import _agent2 as a2
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.15, 0.08), horizon=(1.0, 0.62, 0.22), ground=(0.2, 0.12, 0.05), strength=1.0,
                sun_dir=(-0.36, 1, 0.6), sun_color=(1.0, 0.75, 0.3), sun_glow=4.0, glow_size=0.014)
    k.sun(azimuth=160, elevation=30, color=(1.0, 0.7, 0.32), strength=4.0)
    k.light("AREA", (5.0, -4.0, 2.0), (1.0, 0.7, 0.45), 700, 4, target=(0, 4, 2.5))
    g = k.ground(size=600, c1=(0.35, 0.22, 0.1), c2=(0.5, 0.33, 0.15), scale=0.4, bump=0.4)
    # chariot, tilted up a little as the team rears
    ch = k.kit("krk_arjuna_chariot", (0.0, 7.0, 0.3), face=-25)
    ch.rotation_euler.x = math.radians(-6)
    k.tag(ch, "chariot")
    team = bpy.data.objects.new("team", None)
    bpy.context.scene.collection.objects.link(team)
    team.location = (0.0, 7.0, 0.0)
    team.rotation_euler = (0, 0, math.radians(-25))
    hs = []
    first = None
    for i, x in enumerate((-1.05, -0.35, 0.35, 1.05)):
        hr = k.kit("krk_horse_white", (0, 0, 0)) if first is None else k.instance(first, (0, 0, 0))
        first = first or hr
        hr.parent = team
        hr.location = (x, -4.1 - 0.15 * (i % 2), 0.95)
        hr.rotation_euler = (math.radians(-42 + 4 * (i % 2)), 0, 0)
        hs.append(hr)
    k.tag(hs, "horses")
    # dust plume (solid painted billows, lit gold from behind)
    dm = k.mat("dust_m", (0.55, 0.36, 0.18), rough=1.0)
    du = a2.cloud_bank((0.2, 7.5, 0.3), (3.5, 2.0, 0.3), n=14, r=(0.5, 1.2), m=dm, seed=4, name="dust", squash=0.55, disp=0.3)
    k.tag(du, "dust")
    pl = a2.cloud_bank((-2.6, 5.0, 1.6), (1.0, 0.8, 1.2), n=6, r=(0.5, 1.0), m=dm, seed=8, name="dust_col", squash=1.0, disp=0.3)
    k.tag(pl, "dust")
    mo = a2.embers((-0.5, 5.0, 1.5), (4, 3, 1.5), n=150, color=(1.0, 0.7, 0.3), strength=6, seed=2, name="grit")
    k.tag(mo, "dust")
    # sculpted storm clouds
    cmat = k.mat("storm_m", (0.2, 0.14, 0.1), rough=1.0, emit=(0.5, 0.28, 0.1), emit_strength=0.35)
    cl = a2.cloud_bank((-50, 150, 125), (75, 10, 18), n=16, r=(12, 22), m=cmat, seed=3, name="clouds", squash=0.5, disp=3)
    cl2 = a2.cloud_bank((-45, 160, 35), (90, 10, 6), n=12, r=(10, 18), m=cmat, seed=5, name="clouds_lo", squash=0.4, disp=3)
    k.tag([cl, cl2], "clouds")
    # Arjuna airborne, Gandiva at full draw, glowing aura ring at the grip
    h = k.hero("arjuna", (1.2, 2.5, 3.2), face=-20, pose_name="bow_full_draw", tag_name="arjuna")
    bpy.context.view_layer.update()
    grip, sp = a1.drawn_bow(k, h, tag_name="arjuna")
    aura = k.torus("aura", 0.45, 0.025, grip, k.emission("aura_m", (1.0, 0.85, 0.45), 2.5), rot=(90, 0, -20))
    k.tag(aura, "arjuna")
    k.camera((2.8, -2.0, 0.5), (0.0, 4.8, 3.0), lens=24)
    k.post(bloom=0.7, vignette=0.3, saturation=1.15, contrast=12, tint=(1.0, 0.8, 0.55, 0.12))
