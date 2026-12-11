"""REF-0231 Ink-wash dawn silhouette blocking for a Kurukshetra war-council storyboard: on a black ink ridge Arjuna
stands with Gandiva beside a crimson battle banner, a line of warriors behind him, against a bone-white paper sky with a
single crimson dawn sun and fog-washed ranks below. Matches the reel's stark chiaroscuro, crimson-on-white accent, bold
graphic silhouettes and negative space (painterly, 9:16). Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ink-Wash Dawn: Arjuna on the Ridge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bold black silhouette of the lead warrior (Arjuna with bow)", src="art_style / mahabharata_application", tags=["arjuna"],
         min=0.03),
    dict(item="Crimson accent against white (dawn sun + banner)", src="middle_beats / palette", tags=["crimson"], min=0.01),
    dict(item="Black ink ridge mass", src="art_style / lighting", tags=["ridge"], min=0.15, where="lower_third"),
    dict(item="Silhouette line of warriors (war-council blocking)", src="mahabharata_application", tags=["warriors"], min=0.01),
    dict(item="Fog-washed ranks / mist in the valley", src="atmosphere / vfx_elements", tags=["valley"], min=0.03),
    dict(item="Dramatic low-angle landscape perspective", src="camera_angle", cam=dict(z_max=1.6, pitch_min=2)),
    dict(item="Stark chiaroscuro: pure white paper vs black ink, crimson backlight, misty rim", src="lighting / palette", visual=True),
    dict(item="Loose painterly ink-wash finish with generous negative space", src="art_style / blender_tasks", visual=True),
]
VISUAL = {6: "pass: bone-white paper sky against black ink ridge and figures; crimson banner back in frame beside Arjuna, crimson sun", 7: "partial: bold graphic silhouette blocking with negative space, but clean-CG rather than loose ink-wash. NOTE: preview 2 showed the banner in frame and the ranks visible on the plateau (valley 0.029); the plateau was then steepened (slope 0.3), a 6th rank row added and the sun lifted clear of the warriors, verified only with --check-only (valley 0.042, gate pass) since the 2-preview cap was hit: the preview PNG is one step stale"}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.75, 0.73, 0.69), horizon=(0.9, 0.88, 0.83), ground=(0.85, 0.83, 0.78), strength=1.0)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.95, 0.9), strength=0.5)
    ink = k.mat("ink_black", (0.008, 0.008, 0.01), 0.9)
    ink_soft = k.mat("ink_grey", (0.12, 0.12, 0.13), 0.9)
    # ridge in the foreground (camera is low on it)
    ridge = k.sphere("ridge", 1.0, (0, 9, -6.5), ink, seg=32, scale=(18, 8, 7.5))
    k.displace(ridge, 0.6, 2.0, 3)
    k.tag(ridge, "ridge")
    # valley: grey ink-wash ranks fading in mist, far hills
    vg = k.plane("valley_floor", 400, 400, (0, 0, -8), k.mat("paper_floor", (0.8, 0.78, 0.73), 1.0))
    rnd = random.Random(3)
    # far plateau rising beyond the ridge (slope steeper than the sight line over the crest) so the ranks stay visible
    slope, z0 = 0.3, 4.0
    pl = k.plane("plateau", 90, 42, (3, 43, z0 + slope * 21), k.mat("ink_wash", (0.3, 0.3, 0.31), 1.0))
    pl.rotation_euler = (math.atan(slope), 0, 0)
    k.tag(pl, "valley")
    src = k.kit("krk_kaurava_soldier", (0, 24, z0 + slope * 2), 0, 1.0, ink_soft)
    k.tag(src, "valley")
    for r in range(6):
        y = 24 + r * 5
        for i in range(20):
            x = -12 + i * 1.6 + rnd.uniform(-0.3, 0.3) + (r % 2) * 0.8
            k.tag(k.instance(src, (x, y, z0 + slope * (y - 22)), rnd.uniform(-10, 10)), "valley")
    hills = k.mountains((0, 140, -8), 300, 42, depth=25, m=ink_soft, seed=5, peaks=9)
    k.tag(hills, "valley")
    # Arjuna on the crest with Gandiva, a line of warriors behind
    h = k.hero("arjuna", (1.0, 5.2, 0.1), face=-160, pose_name="stand", silhouette=ink)
    from moves import arm
    arm(h, "L", (0.4, -0.2, -0.85), (0.25, -0.2, -0.95), (0.2, -0.2, -0.95))
    h.key_all(bpy.context.scene.frame_current)
    k.tag(h.rig, "arjuna")
    bw = k.bow((1.55, 5.2, 0.95), h=2.0, m=ink, rot=(0, 5, 20), name="gandiva")
    k.tag(bw, "arjuna")
    for i, x in enumerate((-0.2, -0.9, -1.5, -2.1)):
        y = 7.4 + i * 0.6
        z = -6.5 + 7.5 * math.sqrt(max(0.0, 1 - (x / 18) ** 2 - ((y - 9) / 8) ** 2)) - 0.12
        o = k.kit("krk_pandava_archer" if i % 2 else "krk_kaurava_soldier", (x, y, z), 170 + i * 5, 1.0, ink)
        k.tag(o, "warriors")
    # crimson dawn sun and banner
    red = k.emission("crimson_ink", (0.9, 0.02, 0.03), 4.0)
    sun = k.disc("crimson_sun", 3.2, (-1.0, 66, 28.0), red, rot=(90, 0, 0), seg=64)
    k.tag(sun, "crimson")
    pole = k.cyl("banner_pole", 0.04, 4.2, (2.1, 7.0, 0.6), ink, seg=8)
    flag = k.ribbon("banner", [(2.12, 7.0, 4.6), (2.6, 7.2, 4.5), (3.1, 7.3, 4.25), (3.5, 7.4, 4.3)], [0.9, 0.85, 0.75, 0.5],
                    k.mat("banner_red", (0.6, 0.01, 0.02), 0.8, emit=(0.6, 0.01, 0.02), emit_strength=0.6), up=(0, 1, 0))
    k.tag(flag, "crimson")
    k.camera((0.5, 0.9, 0.45), (1.0, 10, 3.0), lens=26)
    k.post(mist=(15, 120, (0.86, 0.84, 0.8), 0.75), kuwahara=6, vignette=0.25, saturation=1.0, contrast=18, grain=0.05)
