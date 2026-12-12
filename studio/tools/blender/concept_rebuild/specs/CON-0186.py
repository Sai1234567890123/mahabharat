"""CON-0186 OTS weapon-summon clash: low over-the-shoulder wide angle behind Karna (lower-right foreground, crimson
cape, charcoal armour) as he stretches his left arm up-left toward the hovering Vasavi Shakti, Indra's lightning-wreathed
spear, locked in a mid-air clash with an incoming golden astra in a blinding white-blue starburst. Storm-violet sky,
churning slate clouds, forked lightning, motion-blurred snow over slate ground. 2D anime / inked comic cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "OTS Clash: Karna Summons the Vasavi Shakti"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground warrior seen over the shoulder, lower-right (Karna)", src="description / camera", tags=["karna"], min=0.08,
         where="right"),
    dict(item="Crimson cape on the foreground warrior", src="lighting palette", tags=["cape"], min=0.02),
    dict(item="Hovering lightning-wreathed weapon in a mid-air clash, upper-left", src="description / animation", tags=["weapon"],
         min=0.004, where="left"),
    dict(item="Blinding white-blue impact flare / starburst at mid-left", src="lighting / vfx", tags=["flare"], min=0.01),
    dict(item="Crackling forked lightning veins", src="vfx", tags=["lightning"], min=0.008),
    dict(item="Churning storm clouds in a deep storm-violet sky", src="palette / style vfx", tags=["clouds"], min=0.1),
    dict(item="Motion-blurred ground snow over slate-grey ground", src="vfx / palette", tags=["snow"], min=0.004),
    dict(item="Low over-the-shoulder wide-angle perspective", src="camera", cam=dict(lens_max=24, z_max=1.6, pitch_min=8)),
    dict(item="High-contrast cel lighting: white-blue key flare, violet rims, deep shadow on the cape; storm-violet / crimson palette",
         src="lighting / palette", visual=True),
    dict(item="Bold inked comic/webtoon look: heavy lineweight, hard cel shadows, glow bloom on lightning", src="vfx style",
         visual=True),
]
VISUAL = {8: "pass: blinding white-blue starburst at mid-left as key, deep storm-violet sky and slate clouds, Karna a dark cel-shadowed mass with a violet rim on his helm; crimson cape reads only as dark red in the shadow", 9: "partial: posterized cel bands, ink edges and bloom on the forks give a webtoon look, but the hovering Vasavi Shakti is a thin line half-lost in the flare and there is no heavy black lineweight (no Freestyle)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent5 as F
    from moves import arm
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.02, 0.12), horizon=(0.22, 0.12, 0.32), ground=(0.08, 0.07, 0.1), strength=1.0)
    k.sun(azimuth=200, elevation=25, color=(0.6, 0.55, 1.0), strength=0.6)
    k.ground(c1=(0.1, 0.1, 0.13), c2=(0.2, 0.2, 0.25), scale=0.5, bump=0.3)
    # Karna, back to camera, left arm thrust up-left toward the summoned spear
    h = k.hero("karna", (0.45, -0.25, 0), face=180, pose_name="braced")
    arm(h, "L", (0.55, -0.6, 0.6), (0.55, -0.6, 0.62), (0.55, -0.6, 0.62))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "karna")
    W = h.rig.matrix_world
    sL = W @ h.pb["upper_arm_fk.L"].head
    sR = W @ h.pb["upper_arm_fk.R"].head
    # crimson cape: from the shoulders down his back (+Y side is away from camera, back is toward -Y), billowing right
    red = k.mat("cape_red", (0.55, 0.02, 0.03), 0.7)
    rnd = random.Random(2)
    P = []
    for j in range(7):
        t = j / 6
        top = sL.lerp(sR, t) + Vector((0, -0.12, -0.05))
        pts = [top, top + Vector((0.15 + 0.1 * t, -0.35, -0.5)), top + Vector((0.4 + 0.3 * t, -0.55, -1.0)),
               top + Vector((0.8 + 0.5 * t, -0.6, -1.35 + 0.15 * math.sin(j * 1.3)))]
        P.append(k.ribbon(f"cape{j}", pts, [0.12, 0.16, 0.2, 0.22], red, up=(0, 1, 0)))
    cape = k.join(P, "cape")
    k.tag(cape, "cape")
    # the clash, up-left: Vasavi Shakti spear (hovering) vs an incoming golden astra
    clash = Vector((-5.5, 8.0, 5.4))
    steel = k.mat("shakti_steel", (0.2, 0.2, 0.25), 0.3, metal=1.0, emit=(0.5, 0.7, 1.0), emit_strength=0.4)
    sp_dir = (clash - Vector((-0.5, 6.8, 4.4))).normalized()
    shaft = k.cyl("shakti_shaft", 0.1, 4.0, (0, 0, 0), steel, seg=10)
    shaft.location = clash - sp_dir * 5.0
    shaft.rotation_euler = sp_dir.to_track_quat("Z", "Y").to_euler()
    blade = k.cyl("shakti_blade", 0.3, 1.1, (0, 0, 0), k.emission("shakti_blade_m", (0.8, 0.9, 1.0), 10), seg=4, r2=0.0)
    blade.location = clash - sp_dir * 1.2
    blade.rotation_euler = shaft.rotation_euler
    gold = k.emission("astra_gold", (1.0, 0.75, 0.3), 8)
    in_dir = Vector((0.9, 0.1, 0.25)).normalized()      # coming from the upper-left, off-frame
    astra = k.cyl("astra_shaft", 0.09, 2.6, (0, 0, 0), gold, seg=8)
    astra.location = clash + in_dir * 2.8
    astra.rotation_euler = (-in_dir).to_track_quat("Z", "Y").to_euler()
    for o in (shaft, blade, astra):
        k.tag(o, "weapon")
    # lightning wreath around the spear + forked veins out of the clash
    core = k.emission("bolt_core", (0.85, 0.92, 1.0), 25)
    vio = k.emission("bolt_violet", (0.6, 0.45, 1.0), 10)
    L = []
    a0 = clash - sp_dir * 5.0
    for i in range(4):
        L.append(F.bolt(k, tuple(a0), tuple(clash), 14, 0.35, core if i < 2 else vio, 40 + i, f"wreath{i}", w=0.07, up=(0, 1, 0)))
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        e = clash + Vector((math.cos(a) * rnd.uniform(2.5, 6), rnd.uniform(-1, 2), math.sin(a) * rnd.uniform(2, 5)))
        L.append(F.bolt(k, tuple(clash), tuple(e), 10, 0.6, core if i % 2 else vio, 60 + i, f"fork{i}", w=0.12, up=(0, 1, 0)))
    sky_bolt = F.bolt(k, (-9, 22, 22), (-5, 16, 6), 16, 1.2, core, 90, "sky_bolt", w=0.18, up=(0, 1, 0))
    L.append(sky_bolt)
    for o in L:
        k.tag(o, "lightning")
    # starburst flare
    fl = k.sphere("flare_core", 0.3, tuple(clash), k.emission("flare_core_m", (1, 1, 1), 40), seg=16)
    k.tag(fl, "flare")
    hl = k.halo(tuple(clash), 1.0, color=(0.75, 0.85, 1.0), strength=10, face_to=(0.0, -1.7, 1.2), rings=2, rays=14, name="flare")
    for o in (hl if isinstance(hl, (list, tuple)) else [hl]):
        k.tag(o, "flare")
    gl = k.sphere("flare_glow", 1.3, tuple(clash), k.glow_falloff("flare_glow_m", (0.7, 0.8, 1.0), 4, 1.5), seg=16)
    gl.visible_shadow = False
    k.tag(gl, "flare")
    k.light("POINT", tuple(clash), color=(0.8, 0.88, 1.0), energy=2500, size=0.6)
    # violet rim from behind-right onto his cape and helm
    k.light("SPOT", (3.5, 5.0, 4.0), color=(0.6, 0.3, 1.0), energy=1500, size=0.3, target=(0.45, -0.25, 1.4), spot=40)
    # churning storm clouds
    cl = A.solid_clouds((0, 45, 18), (40, 10, 7), n=16, r=(6, 12), c1=(0.16, 0.1, 0.25), c2=(0.38, 0.33, 0.45), seed=3, emit=0.5)
    k.tag(cl, "clouds")
    # motion-blurred blowing snow
    sn = A.embers((-1, 6, 2.0), (7, 6, 2.0), n=320, color=(0.85, 0.88, 1.0), strength=2.5, seed=8, name="snow", streak=0.5,
                  dirn=(1, -0.2, -0.1))
    k.tag(sn, "snow")
    k.camera((0.0, -1.55, 1.2), (-1.6, 7.5, 3.6), lens=20, roll=4)
    k.post(mist=(10, 60, (0.25, 0.17, 0.35), 0.4), bloom=0.7, bloom_threshold=1.0, posterize=9, ink=0.6, vignette=0.35,
           saturation=1.15, contrast=12)
