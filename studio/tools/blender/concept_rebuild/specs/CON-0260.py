"""CON-0260 Bhima vaulting skyward over the dust-choked Kurukshetra arrow-field: ground-hugging low angle tilting up
into a blinding silver-grey misty sky, backlit from above, fallen warriors and planted arrows in the foreground,
prism flares and shimmering dust motes. Stylized-realistic 3D, silhouette readability."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Bhima Vaults the Misty Arrow-Field"
CHECKLIST = [
    dict(item="Bhima (warrior with gada) vaulting skyward, silhouette in the upper frame", src="description / animation", tags=["bhima"], min=0.01, where="upper_half"),
    dict(item="Fallen warriors on the battlefield floor", src="description", tags=["fallen"], min=0.02),
    dict(item="Arrows planted in the ground", src="description / assets", tags=["arrows"], min=0.004),
    dict(item="Dust-choked ground plane and dust motes", src="story / assets", tags=["ground"], min=0.15),
    dict(item="Shimmering dust motes in the air", src="lighting / assets", tags=["dust"], min=0.002),
    dict(item="Backlit-from-above mist shafts with prism flare", src="lighting", tags=["rays"], min=0.01),
    dict(item="Ground-hugging low angle tilting up into the sky", src="camera", cam=dict(z_max=0.8, pitch_min=10)),
    dict(item="Silver-grey volumetric fog backlit from above, prism flares, shimmering motes", src="lighting", visual=True),
    dict(item="Smoky slate-grey, warm earth dust, charcoal silhouettes, pale silver-gold haze", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "partial: silver-grey misty sky backlit from above with a prism halo ring and shimmering motes; the fake shafts read as murky smudges, not clean prism light, and the ground is washed pale by the mist",
          8: "partial: slate-grey sky, charcoal silhouettes (Karna rig stands in for Bhima, gada in hand) and pale haze read; warm earth dust is too cream, little silver-gold"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(26)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.17, 0.19), horizon=(0.5, 0.47, 0.42), ground=(0.2, 0.17, 0.14), strength=1.0,
                sun_dir=Vector((0.15, 0.5, 0.85)).normalized(), sun_color=(1.0, 0.93, 0.8), sun_glow=8.0, glow_size=0.08)
    k.sun(azimuth=170, elevation=62, color=(1.0, 0.92, 0.78), strength=3.0, angle=3.0)
    g = k.ground(c1=(0.12, 0.09, 0.065), c2=(0.26, 0.2, 0.14), scale=0.8, rough=0.95, bump=0.5)
    k.tag(g, "ground")
    sil = k.silhouette_mat("charcoal", (0.03, 0.028, 0.03))
    # Bhima vaulting high over the field (no Bhima rig: Karna rig as a broad-shouldered stand-in, charcoal silhouette)
    O = Vector((0.4, 7.0, 3.4))
    h = k.hero("karna", tuple(O), face=200, pose_name="arms_raised", tag_name="bhima", silhouette=sil)
    h.rig.rotation_euler = (math.radians(-55), math.radians(35), math.radians(200))
    bpy.context.view_layer.update()
    gada = k.kit("krk_gada", tuple(O + Vector((0.5, 0.2, 2.2))), 0, m=sil)
    gada.rotation_euler = (math.radians(30), math.radians(-50), 0)
    k.tag(gada, "bhima")
    # rim glow behind him (backlight from above)
    k.light("AREA", tuple(O + Vector((0, 6, 6))), color=(1.0, 0.9, 0.7), energy=6000, size=6, target=tuple(O + Vector((0, 0, 1))))
    # fallen warriors lying among the arrows
    src = k.kit("krk_kaurava_soldier", (0, 0, 0), 0, m=sil)
    F = [src]
    for i in range(7):
        F.append(k.instance(src, (0, 0, 0)))
    for i, r in enumerate(F):
        r.location = (rnd.uniform(-5, 5), 3.0 + i * 1.6 + rnd.uniform(-0.4, 0.4), 0.25)
        r.rotation_euler = (math.radians(rnd.choice((88, -88))), 0, math.radians(rnd.uniform(0, 360)))
        k.tag(r, "fallen")
    # planted arrows, thick in the foreground
    sh = k.mat("shaft", (0.18, 0.13, 0.08), 0.7)
    hd = k.mat("arrowhead", (0.5, 0.5, 0.52), 0.3, metal=1.0)
    for i in range(70):
        base = Vector((rnd.uniform(-7, 7), rnd.uniform(1.2, 22), 0))
        d = Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.6, 0.3), 1)).normalized()
        a = k.arrow(tuple(base + d * 1.0), tuple(base - d * 0.1), r=0.014, m=sh, head_m=hd, name=f"arrow{i}")
        k.tag(a, "arrows")
    # dust motes and prism-tinted light shafts falling from above
    for c, col in (((0, 8, 2.5), (1.0, 0.85, 0.6)), ((0, 14, 6), (0.85, 0.9, 1.0))):
        k.tag(k.motes(c, (7, 6, 3), n=260, r=(0.01, 0.035), color=col, strength=5, seed=int(c[1])), "dust")
    for j, col in enumerate(((1.0, 0.88, 0.65), (0.85, 0.88, 0.95), (1.0, 0.82, 0.75))):
        for o in k.light_rays((2 + j * 2, 40, 45), (0, 10, 0), n=4, length=55, spread=6, width=(0.6, 2.2), color=col,
                              strength=0.18, seed=3 + j, name=f"rays{j}"):
            k.tag(o, "rays")
    k.halo((3, 60, 40), 6, color=(1.0, 0.95, 0.85), strength=4, face_to=(0, 0, 0.35), rings=3, name="prism")
    # distant battle smoke silhouettes on the horizon
    k.soldier_line(-40, 40, 70, 40, kind="krk_pandava_archer", m=k.silhouette_mat("far", (0.25, 0.24, 0.25)), seed=2)
    k.camera((0.0, 0.0, 0.35), tuple(O + Vector((0, 0, -1.5))), lens=20)
    k.post(mist=(8, 70, (0.45, 0.43, 0.4), 0.45), bloom=0.7, bloom_threshold=0.9, vignette=0.25, contrast=8, saturation=0.85)
