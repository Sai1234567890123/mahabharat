"""CON-0187 David-vs-Goliath OTS weapon lock: low over-the-shoulder medium two-shot behind Karna (lower-right
foreground) as he grips the sword wrist of the towering rakshasa Ghatotkacha, whose dark-gold khanda cuts a diagonal
silhouette against an electric crimson-magenta night sky over an amethyst crag arena. Warm amber key on the giant's
left torso and blade edge, cool violet-magenta sky fill, cyan fill on Karna's back, rose-pink dust haze. Stylized
comic-action cel look. The giant is built from primitives (no rakshasa rig exists)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "OTS Weapon Lock: Karna Holds Ghatotkacha's Khanda"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Agile warrior in the lower-right foreground, over the shoulder (Karna)", src="description / camera", tags=["karna"],
         min=0.06, where="right"),
    dict(item="Towering giant opponent (Ghatotkacha, pale ash-painted skin)", src="description / story", tags=["giant"], min=0.12),
    dict(item="Dark-gold khanda sword in a diagonal silhouette against the sky", src="description / assets", tags=["sword"],
         min=0.008),
    dict(item="Amethyst-violet jagged crag arena", src="description / palette", tags=["crags"], min=0.08),
    dict(item="Glowing rose-pink dust haze", src="vfx / assets", tags=["dust"], min=0.01),
    dict(item="Slight low-angle OTS framing", src="camera", cam=dict(lens_max=28, z_max=1.6, pitch_min=8)),
    dict(item="Warm amber key/rim on the giant's left torso and sword edge vs cool violet-magenta sky fill and cyan fill on the "
              "hero's back", src="lighting / palette", visual=True),
    dict(item="Bold stylized shapes, crisp silhouette clarity, painterly rock shading", src="vfx style", visual=True),
]
VISUAL = {6: "partial: warm amber key on the giant's left torso and gold-edged khanda against an electric magenta sky with violet crags, rose-pink dust; the cyan fill on Karna's back barely shows and the amber key tints the ash-pale skin orange", 7: "partial: bold readable silhouettes and a clean diagonal blade, but the primitive giant reads toy/robot-like (no rakshasa rig) and rock shading is flat rather than painterly. NOTE: preview 3 had Karna cropped to his crown (0.043); the camera was then moved closer and wider (lens 16) and verified only with --check-only (karna 0.098, gate pass) after the 3-preview cap: the preview PNG is one step stale"}


def limb(k, name, p0, p1, r0, r1, m):
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    o = k.cyl(name, r0, (p1 - p0).length, (0, 0, 0), m, seg=12, r2=r1)
    o.location = p0
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as G
    from moves import arm
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.02, 0.18), horizon=(0.85, 0.12, 0.35), ground=(0.2, 0.05, 0.15), strength=1.0)
    k.sun(azimuth=120, elevation=20, color=(1.0, 0.55, 0.2), strength=2.0, angle=6)
    k.ground(c1=(0.22, 0.1, 0.2), c2=(0.35, 0.16, 0.3), scale=0.4, bump=0.5)
    # Karna, back to camera, left arm up and forward gripping the giant's wrist
    h = k.hero("karna", (0, 0, 0), face=180, pose_name="braced")
    arm(h, "L", (0.15, -0.75, 0.65), (0.05, -0.6, 0.8), (0.0, -0.5, 0.85))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "karna")
    W = h.rig.matrix_world
    hand = W @ h.pb["hand_fk.L"].tail
    # Ghatotkacha: 5.2 m giant from primitives, facing -Y, sword wrist locked in Karna's grip
    gx, gy = -0.6, 2.4
    skin = k.mat("ash_skin", (0.78, 0.74, 0.72), 0.6)
    dark = k.mat("obsidian", (0.03, 0.02, 0.03), 0.35, metal=0.6)
    goldm = k.mat("dark_gold", (0.6, 0.38, 0.1), 0.3, metal=1.0)
    P = []
    for s in (-1, 1):
        P.append(limb(k, f"g_leg{s}", (gx + s * 0.5, gy, 0), (gx + s * 0.48, gy - 0.1, 2.35), 0.3, 0.42, skin))
    P.append(k.sphere("g_hips", 0.75, (gx, gy, 2.45), dark, seg=16, scale=(1.05, 0.7, 0.55)))
    P.append(k.sphere("g_torso", 1.0, (gx, gy, 3.45), skin, seg=20, scale=(0.95, 0.6, 1.05)))
    P.append(k.torus("g_belt", 0.85, 0.09, (gx, gy, 2.75), goldm, seg=24, minor=6, scale=(1.0, 0.68, 1.0)))
    P.append(k.sphere("g_head", 0.38, (gx, gy - 0.05, 4.8), skin, seg=16, scale=(0.9, 0.95, 1.1)))
    P.append(k.sphere("g_hair", 0.42, (gx, gy + 0.08, 4.95), dark, seg=16, scale=(1.0, 1.0, 1.0)))
    P.append(k.cyl("g_crown", 0.3, 0.32, (gx, gy - 0.02, 5.12), goldm, seg=12, r2=0.18))
    for s in (-1, 1):
        P.append(k.cyl(f"g_horn{s}", 0.07, 0.45, (gx + s * 0.28, gy - 0.05, 5.05), dark, seg=6, r2=0.0, rot=(0, s * 35, 0)))
    shL, shR = Vector((gx + 1.0, gy, 4.15)), Vector((gx - 1.0, gy, 4.15))
    P.append(k.sphere("g_shL", 0.36, tuple(shL), goldm, seg=12))
    P.append(k.sphere("g_shR", 0.36, tuple(shR), goldm, seg=12))
    elL = Vector((gx + 1.55, gy - 0.2, 3.2))
    P += [limb(k, "g_uarmL", shL, elL, 0.27, 0.22, skin), limb(k, "g_farmL", elL, (gx + 1.75, gy - 0.6, 2.35), 0.22, 0.18, skin),
          k.sphere("g_fistL", 0.22, (gx + 1.75, gy - 0.65, 2.25), skin, seg=10)]
    wrist = Vector(hand) + Vector((0, 0.08, 0.05))
    elR = shR.lerp(wrist, 0.5) + Vector((-0.6, 0.2, 0.35))
    P += [limb(k, "g_uarmR", shR, elR, 0.27, 0.22, skin), limb(k, "g_farmR", elR, wrist, 0.22, 0.17, skin),
          k.sphere("g_fistR", 0.2, tuple(wrist + Vector((0, 0.02, 0.12))), skin, seg=10)]
    P.append(k.torus("g_bracelet", 0.19, 0.05, tuple(wrist.lerp(elR, 0.15)), goldm, seg=16, minor=6))
    giant = k.join(P, "ghatotkacha")
    k.tag(giant, "giant")
    # khanda: broad straight blade widening to the tip, diagonal up-left against the sky
    d = Vector((-0.62, 0.12, 0.78)).normalized()
    g0 = wrist + Vector((0, 0.02, 0.12))
    S = [limb(k, "khanda_hilt", g0 - d * 0.25, g0 + d * 0.3, 0.05, 0.05, goldm),
         k.box("khanda_guard", (0.5, 0.08, 0.08), tuple(g0 + d * 0.32), goldm)]
    blade = k.box("khanda_blade", (0.14, 0.03, 3.4), (0, 0, 1.7), dark)
    bm_v = blade.data.vertices
    for v in bm_v:
        if v.co.z > 1.0:
            v.co.x *= 1.9
    edge = k.box("khanda_edge", (0.05, 0.035, 3.3), (0.15, 0, 1.75), k.emission("khanda_edge_m", (1.0, 0.65, 0.2), 6))
    sb = k.join([blade, edge], "khanda_blade_j")
    sb.location = g0 + d * 0.36
    sb.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for o in S + [sb]:
        k.tag(o, "sword")
    # amethyst crags
    rock = k.mat_noise("amethyst", (0.18, 0.06, 0.25), (0.42, 0.18, 0.5), scale=0.5, rough=0.8, bump=0.6)
    rnd = random.Random(5)
    C = []
    for i in range(14):
        x = rnd.uniform(-30, 30)
        y = rnd.uniform(14, 45)
        hgt = rnd.uniform(6, 20)
        C.append(k.cyl(f"crag{i}", rnd.uniform(1.5, 3.5), hgt, (x, y, 0), rock, seg=6, r2=rnd.uniform(0.0, 0.5),
                       rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0)))
    C += G.rocks(k, (0, 9, 0), (12, 3), 8, r=(0.8, 2.0), m=rock, seed=4, name="crag_rock")
    for o in C:
        k.tag(o, "crags")
    # rose-pink dust haze: soft ribbons low across the arena + motes
    pink = k.glow_falloff("dust_pink", (1.0, 0.45, 0.6), 0.9, 1.6)
    for j in range(4):
        pts = [(-14 + t * 2.0, 6 + j * 2.5 + math.sin(t * 0.7 + j) * 0.6, 0.4 + j * 0.25 + 0.3 * math.sin(t * 0.5)) for t in range(15)]
        r = k.ribbon(f"dust{j}", pts, [0.9 + 0.5 * math.sin(t * 0.4) for t in range(15)], pink, up=(0, 0.3, 1))
        r.visible_shadow = False
        k.tag(r, "dust")
    k.tag(A.embers((-0.5, 4, 2.5), (6, 4, 2.5), n=260, color=(1.0, 0.4, 0.6), strength=2, seed=3, name="dust_motes"), "dust")
    # lights: warm amber key from the left onto giant torso + blade edge; cyan fill on Karna's back from the camera side
    k.light("SPOT", (-7, 0.5, 6), color=(1.0, 0.6, 0.25), energy=3000, size=0.5, target=(gx, gy, 3.6), spot=40)
    k.light("SPOT", (-1.5, -4.0, 2.2), color=(0.2, 0.85, 1.0), energy=600, size=0.5, target=(0, 0, 1.3), spot=35)
    k.light("SPOT", (3, 8, 6), color=(0.9, 0.2, 0.8), energy=2500, size=0.5, target=(gx, gy, 3.5), spot=45)
    k.camera((-0.1, -1.4, 1.1), (-1.3, 2.4, 3.0), lens=16, roll=-3)
    k.post(mist=(12, 60, (0.8, 0.3, 0.45), 0.45), bloom=0.5, bloom_threshold=1.0, posterize=12, ink=0.7, vignette=0.3,
           saturation=1.15, contrast=10)
