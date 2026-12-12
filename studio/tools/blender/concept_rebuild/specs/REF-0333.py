"""REF-0333 end beat as a Mahabharata frame (9:16): Bhagavad Gita, Episode 11 Vishvarupa reveal as a living painting.
Extreme low-angle wide tableau across the flat ochre plain of Kurukshetra: Arjuna's small chariot and four horses
stand in deep charcoal-brown silhouette at lower left, facing a colossal radial Vishvarupa (Krishna rig, bronze-gold,
many fanned arms) rising through parted rose-peach clouds in a slate-blue sky; a cyan-rose portal glows in his chest
and concentric golden-white shockwave rings spread across the clouds. Painterly (kuwahara) finish."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishvarupa over the chariot: painted tableau"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Small silhouetted chariot with four horses at lower left", src="start_beats / end_beats", tags=["chariot"], min=0.004, where="lower_third"),
    dict(item="Colossal bronze multi-armed Vishvarupa filling the sky", src="start_beats / middle_beats", tags=["vishvarupa", "vr_arms"], min=0.03),
    dict(item="Glowing cyan-rose chest portal", src="start_beats / end_beats / vfx_elements", tags=["portal"], min=0.002),
    dict(item="Concentric golden-white shockwave rings", src="end_beats / vfx_elements", tags=["rings"], min=0.004),
    dict(item="Parted rose-peach cloud banks", src="start_beats / vfx_elements", tags=["clouds"], min=0.08),
    dict(item="Flat dusty ochre battlefield ground", src="camera_angle / palette", tags=["ground"], min=0.06, where="bottom"),
    dict(item="Extreme low-angle wide looking up", src="camera_angle / shot_scale", cam=dict(z_max=1.5, pitch_min=8, lens_max=28)),
    dict(item="Silhouette foreground against brilliant celestial backlight: icy cyan core, rose-peach rims, slate-blue sky, bronze-gold arms", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: charcoal chariot-and-team silhouette at lower left against a brilliant cyan-white core, rose-peach parted clouds, slate-blue sky and bronze-gold fanned arms with golden-white rings; the deity's face is small and washed out behind the portal and the arms are plain tubes"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent5 as A5
    rnd = random.Random(333)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.16, 0.3), horizon=(0.55, 0.45, 0.45), ground=(0.2, 0.14, 0.08), strength=1.0)
    k.sun(azimuth=180, elevation=20, color=(1.0, 0.8, 0.6), strength=1.5)
    k.tag(k.ground(c1=(0.3, 0.2, 0.09), c2=(0.48, 0.34, 0.16), scale=0.15, bump=0.3), "ground")
    cam = Vector((0, -10, 1.0))
    # colossal Vishvarupa far behind
    bronze = A5.rim_emit("vr_bronze", base=(0.45, 0.25, 0.08), rim=(1.0, 0.8, 0.45), strength=0.9, rim_strength=2.2, blend=0.35)
    S = 70.0
    h, parts = A5.vishvarupa(k, (0, 125, -30), S, bronze, arms=6, ring_m=k.emission("vr_ring", (1.0, 0.9, 0.6), 2.5))
    for o in parts["arms"]:
        k.tag(o, "vr_arms")
    for o in parts["halo"]:
        o.visible_shadow = False
        k.tag(o, "rings")
    chest = A5.bone_world(h, "spine_fk.003") if "spine_fk.003" in h.rig.pose.bones else A5.bone_world(h, "head") - Vector((0, 0, 0.3 * S))
    chest = chest + Vector((0, -0.25 * S, 0))
    print("REF-0333 chest", tuple(round(c, 1) for c in chest))
    face = (cam - chest).to_track_quat("Z", "Y").to_euler()
    pc = k.sphere("portal_core", 0.045 * S, tuple(chest), k.emission("portal_core_m", (0.75, 1.0, 1.0), 8.0), seg=20)
    k.tag(pc, "portal")
    for j, (rr, col) in enumerate(((0.1, (0.4, 0.95, 1.0)), (0.14, (1.0, 0.5, 0.7)), (0.19, (0.5, 0.9, 1.0)))):
        t = k.torus(f"portal_ring{j}", rr * S, 0.008 * S, (0, 0, 0), k.emission(f"portal_ring_m{j}", col, 5.0), seg=96, minor=6)
        t.location = chest; t.rotation_euler = face; t.visible_shadow = False
        k.tag(t, "portal")
    for j, rr in enumerate((0.45, 0.7, 1.0, 1.35)):    # shockwave rings across the clouds
        t = k.torus(f"shock{j}", rr * S, 0.006 * S, (0, 0, 0), k.emission(f"shock_m{j}", (1.0, 0.92, 0.75), 2.5 - j * 0.4), seg=128, minor=6)
        t.location = chest + Vector((0, 3, 0)); t.rotation_euler = face; t.visible_shadow = False
        k.tag(t, "rings")
    gl = k.sphere("core_glow", 0.5 * S, tuple(chest + Vector((0, 25, 0))), k.glow_falloff("core_glow_m", (0.55, 0.9, 1.0), 1.0, 2.6), seg=24,
                  scale=(1, 0.2, 1))
    gl.visible_shadow = False
    k.tag(gl, "glow")
    rays = A.open_rays(k, tuple(chest + Vector((0, 8, 0))), tuple(chest + Vector((0, 8, -60))), n=10, length=90, spread=70,
                       width=(0.5, 6.0), color=(1.0, 0.85, 0.6), strength=0.35, seed=3)
    for o in rays:
        k.tag(o, "rays")
    # parted clouds: banks left/right and below the figure, leaving the centre open
    for side, cx in ((-1, -55), (1, 55)):
        for o in A.cloud_cards(k, (cx, 115, 45), (18, 10, 35), 9, r=(14, 26), c1=(0.75, 0.42, 0.42), c2=(1.0, 0.75, 0.55),
                               strength=0.7, seed=4 + side, squash=0.45, name=f"cloud{side}"):
            k.tag(o, "clouds")
    for o in A.cloud_cards(k, (0, 100, 8), (70, 10, 5), 12, r=(14, 24), c1=(0.55, 0.42, 0.5), c2=(0.95, 0.68, 0.55),
                           strength=0.6, seed=9, squash=0.3, name="cloudlow"):
        k.tag(o, "clouds")
    # Arjuna's chariot + team in silhouette, lower left, facing the deity
    sil = k.silhouette_mat("chariot_sil", (0.04, 0.025, 0.018))
    k.tag(k.kit("krk_arjuna_chariot", (-4.5, 18, 0), face=180, scale=1.0, m=sil), "chariot")
    k.tag(k.kit("krk_horse_team", (-4.5, 18, 0), face=180, scale=1.0, m=sil), "chariot")
    k.camera(tuple(cam), (0, 120, 58), lens=22)
    k.post(mist=(40, 260, (0.6, 0.48, 0.45), 0.3), bloom=0.5, bloom_threshold=1.0, kuwahara=6, vignette=0.3, saturation=1.1, contrast=10)
