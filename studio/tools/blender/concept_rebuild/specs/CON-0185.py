"""CON-0185 LOOK: Arjuna raises Gandiva above the cloud sea at Kurukshetra sunset. Over-the-shoulder low angle: his
shoulder and the sculpted recurve bow are umber-black silhouettes left of centre, the molten-gold sun cresting a cloud
bank right behind the grip, a razor golden rim on the bow limbs and forearm, an endless glowing saffron cloud sea."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "LOOK: Gandiva Against the Sunset Cloud Sea"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted recurve bow in silhouette left of centre", src="description", tags=["bow"], min=0.01, where="left"),
    dict(item="Over-the-shoulder foreground silhouette of the archer", src="description / camera", tags=["arjuna"], min=0.08),
    dict(item="Endless glowing sunset sea of clouds", src="description / vfx", tags=["clouds"], min=0.2),
    dict(item="Sun cresting the cloud bank behind the bow grip", src="lighting", tags=["sun"], min=0.002),
    dict(item="Low-angle hero silhouette framing toward the horizon", src="camera", cam=dict(pitch_min=0, lens_max=50)),
    dict(item="Golden-hour backlight carving a razor-sharp golden rim on the bow limbs and forearm", src="lighting", visual=True),
    dict(item="Umber-black silhouette vs saffron-orange, amber and molten gold, smoky crimson-grey cloud shadow", src="palette",
         visual=True),
]
VISUAL = {5: "partial: sun disc sits right behind the bow grip and back-lights the bow, shoulder and quiver into silhouette with a warm edge; the rim is a soft glow, not a razor-sharp specular line on the limbs", 6: "pass: umber-black silhouette against saffron-orange sky, molten gold sun and crimson-rust cloud sea; the cloud sea reads a little like dunes (solid cloud masses, no volume)"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    # cloud sea: layered warm cloud masses below the peak, a bank on the horizon
    for i, (c, sp, r, c1, c2, e) in enumerate((((0, 120, -18), (200, 60, 3), (10, 22), (0.35, 0.12, 0.08), (0.75, 0.35, 0.15), 0.8),
                                               ((0, 260, -10), (300, 50, 4), (20, 40), (0.45, 0.16, 0.08), (0.95, 0.5, 0.2), 1.2),
                                               ((-60, 380, -2), (120, 30, 6), (20, 35), (0.35, 0.12, 0.08), (0.8, 0.4, 0.18), 1.0),
                                               ((0, 45, -12), (60, 20, 2), (6, 12), (0.2, 0.08, 0.07), (0.5, 0.25, 0.14), 0.5))):
        o = A.solid_clouds(c, sp, n=22, r=r, c1=c1, c2=c2, seed=i + 3, name=f"cloudsea{i}", emit=e)
        k.tag(o, "clouds")
    # rock peak he stands on
    rock = k.mat_noise("peak_rock", (0.03, 0.02, 0.015), (0.07, 0.045, 0.03), scale=2, rough=0.9)
    pk = k.sphere("peak", 3.0, (0.3, 1.5, -2.6), rock, seg=20, scale=(1.4, 1.0, 1.0))
    k.displace(pk, 0.5, 1.5, 2)
    # Arjuna seen from behind (facing +Y toward the sun), bow arm raised, string hand at the string
    sil = k.mat("umber_sil", (0.015, 0.01, 0.008), 0.55, spec=0.5)
    h = k.hero("arjuna", (0.25, 0.4, 0.0), face=180, pose_name="stand", silhouette=sil)
    arm(h, "L", (0.25, 0.9, 0.3), (0.15, 1.0, 0.35), (0.1, 1.0, 0.3))
    arm(h, "R", (-0.3, 0.6, 0.1), (-0.8, -0.2, 0.15), (-0.7, -0.3, 0.1))
    h.fingers("L", 85); h.fingers("R", 60)
    h.turn("head", "X", -6)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "arjuna")
    hl, _ = A.hand_pos(h, "L")
    cam = Vector((0.75, -1.4, 1.35))
    sun_dir = (hl - cam).normalized()
    sun_dir = Vector((sun_dir.x, sun_dir.y, 0.035)).normalized()
    k.world_sky(zenith=(0.22, 0.05, 0.03), horizon=(1.0, 0.38, 0.07), ground=(0.3, 0.08, 0.04), strength=0.9, sun_dir=sun_dir,
                sun_color=(1.0, 0.7, 0.3), sun_glow=6.0, glow_size=0.07)
    az = math.degrees(math.atan2(-sun_dir.x, sun_dir.y))
    k.sun(azimuth=180 + az, elevation=3, color=(1.0, 0.6, 0.25), strength=5.0, angle=1.0)
    sd = k.disc("sun_disc", 18, tuple(cam + sun_dir * 400), k.emission("sun_m", (1.0, 0.8, 0.45), 30), rot=(90, 0, 0))
    sd.rotation_euler = (-sun_dir).to_track_quat("Z", "Y").to_euler()
    k.tag(sd, "sun")
    bow_m = k.mat("bow_horn", (0.04, 0.025, 0.015), 0.2, metal=0.6, spec=1.0)
    ga = math.radians(25)
    b = k.bow(tuple(hl + Vector((0.18 * 2.15 * math.cos(ga), 0.18 * 2.15 * math.sin(ga), 0))), h=2.15, m=bow_m, rot=(0, -8, 25),
              string_m=k.emission("bowstring", (1.0, 0.7, 0.35), 0.6), name="gandiva")
    k.tag(b, "bow")
    # razor golden rim: strong small lights behind the bow and shoulder
    k.light("SPOT", (hl.x - 0.3, hl.y + 3.0, hl.z + 0.2), color=(1.0, 0.65, 0.25), energy=1500, size=0.15, target=tuple(hl), spot=25)
    k.light("SPOT", (1.4, 3.5, 1.6), color=(1.0, 0.6, 0.25), energy=1200, size=0.15, target=(0.3, 0.4, 1.4), spot=25)
    k.camera(tuple(cam), tuple(hl + Vector((0.45, 0, 0.1))), lens=35)
    k.post(bloom=0.9, bloom_threshold=0.9, vignette=0.35, saturation=1.3, contrast=10, grain=0.02)
