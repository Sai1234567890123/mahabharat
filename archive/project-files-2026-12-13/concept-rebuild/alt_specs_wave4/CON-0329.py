"""CON-0329 Vanaparva night camp: Arjuna, Krishna and a fur-cloaked companion around a campfire beneath a colossal
full moon; Arjuna points up at the dark mark on the moon. Stylized 3D feature look."""
import math
TITLE = "Campfire beneath the colossal moon (Vanaparva night dialogue)"
CHECKLIST = [
    dict(item="Colossal bright silver-white full moon dominating the sky", src="description / palette", tags=["moon"], min=0.08),
    dict(item="Warm flickering campfire at the group's centre", src="description / vfx", tags=["fire"], min=0.004),
    dict(item="Group of companions seated around the fire (Arjuna pointing at the moon)", src="description", tags=["heroes"], min=0.04),
    dict(item="Distant hills with warm valley settlement lights under night haze", src="atmosphere / vfx", tags=["hills"], min=0.04),
    dict(item="Eye-level wide campfire establishing shot", src="camera", cam=dict(lens_max=40, z_max=1.8)),
    dict(item="Warm orange firelight from below vs cool slate-blue moon rim, deep midnight-blue sky", src="lighting / palette", visual=True),
    dict(item="Stylized animated-feature look with ochre fur cloak, royal blue sash, bronze skin", src="style / palette", visual=True),
]
TARGET_CELL = (0, 1)
VISUAL = {5: "pass: warm orange firelight on the kneeling heroes against a deep midnight-blue sky and a huge cool moon with soft halo", 6: "partial: stylized 3D look with Krishna's blue sash and bronze skin; the fur-cloaked companion is a crude primitive and Arjuna's pointing arm barely reads"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    import _agent2 as B
    rnd = random.Random(329)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.012, 0.02, 0.05), horizon=(0.05, 0.08, 0.14), ground=(0.02, 0.025, 0.04), strength=0.8)
    k.ground(c1=(0.06, 0.045, 0.035), c2=(0.1, 0.08, 0.06), scale=0.5)
    cam = Vector((0.3, -4.6, 1.0))

    # colossal moon (far, behind the group, left of centre)
    mm = k.mat_noise("moon_m", (0.55, 0.57, 0.62), (0.95, 0.96, 1.0), scale=3.0)
    import bpy
    nt = mm.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Emission Strength"].default_value = 4.0
    nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, bsdf.inputs["Emission Color"])
    moon = k.sphere("moon", 30, (-22, 160, 40), mm, seg=64)
    k.tag(moon, "moon")
    halo = k.sphere("moon_halo", 48, (-22, 175, 40), k.glow_falloff("moon_glow", (0.5, 0.6, 0.85), 0.8, 3.0), seg=48)
    halo.visible_shadow = False
    k.tag(halo, "moon")

    # distant hills + valley lights + haze
    hm = k.mat("hill_m", (0.02, 0.03, 0.05), 0.9)
    k.tag(k.mountains((0, 110, 0), 260, 16, depth=30, m=hm, seed=3), "hills")
    k.tag(k.mountains((0, 60, -2), 200, 7, depth=20, m=hm, seed=8, name="hills_near"), "hills")
    k.tag(k.motes((0, 45, 0.6), (60, 15, 0.4), n=500, r=(0.05, 0.12), color=(1.0, 0.6, 0.25), strength=12, seed=2, name="valley_lights"), "hills")
    # near ridge the camp sits on (rocks)
    rm = k.mat_noise("rock_m", (0.05, 0.04, 0.035), (0.12, 0.09, 0.07), scale=2.0)
    for i in range(10):
        x = rnd.uniform(-9, 9); y = rnd.uniform(2, 6)
        k.sphere(f"rock{i}", rnd.uniform(0.4, 1.0), (x, y, -0.2), rm, scale=(1.4, 1, 0.5))

    # campfire: logs + layered flame ribbons + embers + flickering key light
    fire = Vector((0.4, 0.2, 0.0))
    lm = k.mat("log_m", (0.06, 0.03, 0.015), 0.9)
    for i in range(6):
        a = i * 60
        k.tag(k.cyl(f"log{i}", 0.07, 0.9, tuple(fire), lm, rot=(70, 0, a)), "fire")
    for i in range(7):
        a = math.radians(i * 51); r = rnd.uniform(0.0, 0.18)
        base = fire + Vector((math.cos(a) * r, math.sin(a) * r, 0.05))
        hgt = rnd.uniform(0.6, 1.1)
        pts = [tuple(base + Vector((math.sin(t * 2.5 + i) * 0.07 * t, 0, hgt * t))) for t in [j / 8 for j in range(9)]]
        for o in B.flame_ribbon(pts, 0.32, name=f"flame{i}", up=(0, 1, 0)):
            k.tag(o, "fire")
    k.tag(B.embers(tuple(fire + Vector((0, 0, 1.4))), (0.8, 0.8, 1.2), n=40, strength=20, seed=5), "fire")
    k.light("POINT", tuple(fire + Vector((0, 0, 0.6))), (1.0, 0.5, 0.18), 900, 0.4)
    k.light("POINT", tuple(fire + Vector((0, -0.6, 0.3))), (1.0, 0.42, 0.12), 250, 0.3)

    # heroes: Arjuna kneeling left of the fire, pointing up at the moon; Krishna (blue sash) right; fur-cloaked friend
    A.register_poses(k)

    def kneel_point(h):
        from moves import arm
        k.POSES["kneel"](h)
        arm(h, "R", (0.1, -0.2, 0.97), (0.05, -0.15, 0.98), (0.0, -0.1, 1.0))
        h.fingers("R", 85, point=True)
        h.turn("head", "X", -22)
    k.POSES["kneel_point"] = kneel_point
    arj = k.hero("arjuna", (-1.3, 0.3, 0), face=-60, pose_name="kneel_point")
    kri = k.hero("krishna", (2.0, 0.6, 0), face=55, pose_name="kneel")
    for h in (arj, kri):
        A.slim(h, 0)
        k.tag(h.rig, "heroes")
    # royal blue sash on Krishna, ochre fur cloak on the companion
    hk = A.bone_world(kri, "chest")
    sash = k.torus("sash", 0.2, 0.035, tuple(hk + Vector((0, 0, -0.15))), k.mat("sash_m", (0.02, 0.08, 0.5), 0.5),
                   rot=(35, 0, 0))
    k.tag(sash, "heroes")
    hc = Vector((0.2, 1.9, 0.95))
    skin = k.mat("bronze_m", (0.35, 0.15, 0.07), 0.5)
    k.tag(k.sphere("fur_body", 0.32, (0.2, 1.9, 0.55), skin, scale=(1, 0.8, 1.3)), "heroes")
    k.tag(k.sphere("fur_head", 0.14, (0.2, 1.9, 1.3), skin), "heroes")
    k.tag(k.cyl("fur_crown", 0.1, 0.16, (0.2, 1.9, 1.4), k.mat("crown_m", (0.8, 0.55, 0.15), 0.3, 1.0), r2=0.03), "heroes")
    furm = k.mat_noise("fur_m", (0.45, 0.2, 0.05), (0.8, 0.45, 0.12), scale=40, bump=1.0)
    cloak = k.sphere("fur_cloak", 0.38, tuple(hc + Vector((0, 0, 0.12))), furm, scale=(1.3, 1.0, 0.8))
    k.tag(cloak, "heroes")
    # silhouetted companions at the edges
    sil = k.silhouette_mat()
    for x, y in ((-4.2, 1.5), (4.6, 2.2), (-2.8, 3.2)):
        b = k.sphere("comp_body", 0.42, (x, y, 0.45), sil, scale=(1, 0.8, 1.2))
        k.sphere("comp_head", 0.16, (x, y, 1.1), sil)
        k.tag(b, "heroes")

    # cool moon rim from behind-left
    k.light("AREA", (-6, 8, 6), (0.5, 0.62, 1.0), 900, 4.0, target=(0, 1, 0.8))
    k.light("AREA", (0, -8, 4), (0.4, 0.5, 0.8), 30, 6.0, target=(0, 1, 0.8))
    k.camera(tuple(cam), (0.0, 1.0, 1.75), lens=30)
    k.post(mist=(20, 120, (0.06, 0.08, 0.14), 0.5), bloom=0.7, bloom_threshold=1.0, vignette=0.3, saturation=1.1, contrast=8)
