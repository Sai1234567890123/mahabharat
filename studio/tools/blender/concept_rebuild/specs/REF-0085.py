"""REF-0085 as a Mahabharata Vanaparva night frame (9:16): the reel's wide campfire beat restaged as the exiled
companions seated round a forest-camp fire beneath a colossal full moon; Krishna stands behind the fire pointing up at
the dark mark on the moon (the moon 'keeps his dark figure in its heart'). Distant valley settlements glow in the
haze below the hills. One rigged hero (Krishna); the seated companions are primitive figures."""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vanaparva campfire beneath the giant moon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal full moon filling the night sky behind the group", src="start_beats / blender_tasks", tags=["moon"], min=0.05),
    dict(item="Flickering campfire at the centre of the group", src="vfx_elements / start_beats", tags=["fire"], min=0.004),
    dict(item="Campfire group: standing hero pointing at the moon and seated companions", src="start_beats / end_beats", tags=["group"], min=0.03),
    dict(item="Distant hills and glowing valley settlements under night haze", src="atmosphere / vfx_elements", tags=["valley"], min=0.03),
    dict(item="Eye-level wide establishing camera", src="camera_angle / shot_scale", cam=dict(z_max=2.0, lens_max=35)),
    dict(item="Warm orange firelight from below against cool slate-blue moonlight rim", src="lighting", visual=True),
    dict(item="Midnight blue, campfire amber and silver-white moon palette", src="palette", visual=True),
    dict(item="Stylized animated-feature look: soft shapes, clean readable silhouettes", src="art_style", visual=True),
]
VISUAL = {
    5: "partial: warm firelight from below on the seated figures reads well against the cool night, but the slate-blue moon rim on the figures is weak",
    6: "pass: midnight-blue sky, amber campfire and a big silver-white textured moon",
    7: "partial: soft clean shapes and a strong moon silhouette, but the companions are plain primitive pawns and the near seated figure hides most of the pointing Krishna (only his raised arm reads); valley lights barely show",
}


def _p_point_up(h):
    """standing, right arm raised pointing up-forward at the sky, left hand relaxed"""
    from moves import arm
    arm(h, "R", (0.3, -0.35, 0.88), (0.2, -0.4, 0.9), (0.2, -0.4, 0.9))
    h.fingers("R", 40)
    h.turn("head", "X", 14)


def _moon_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.5
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (0.5, 0.55, 0.66, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.97, 0.97, 1.0, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import _agent2 as a2
    import _agent5 as a5
    k.POSES["point_up"] = _p_point_up
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.015, 0.05), horizon=(0.05, 0.08, 0.16), ground=(0.01, 0.012, 0.02), strength=1.0,
                stars=0.6)
    k.sun(azimuth=180, elevation=14, color=(0.55, 0.68, 1.0), strength=0.6)
    k.ground(size=600, c1=(0.04, 0.04, 0.05), c2=(0.08, 0.07, 0.07), scale=0.3, bump=0.3, loc=(0, 0, 0))
    # moon
    moon = k.sphere("moon", 58.0, (-6, 262, 66), _moon_mat("moon_m"), seg=48)
    k.tag(moon, "moon")
    # hills + valley lights + haze
    hills = k.mountains((0, 150), 420, 24, depth=20, m=k.mat("hill_m", (0.02, 0.03, 0.06), rough=1), seed=4, name="hills", peaks=9)
    near = k.mountains((0, 60), 200, 6, depth=8, m=k.mat("near_m", (0.02, 0.025, 0.045), rough=1), seed=8, name="near_hills", peaks=8)
    lights = a2.embers((0, 95, 1.2), (70, 25, 0.6), n=260, color=(1.0, 0.6, 0.25), strength=40, seed=6, name="settle")
    haze = a2.haze_card("haze", (0, 80, 4), (400, 14), color=(0.3, 0.4, 0.6), alpha=0.25, rot=(90, 0, 0), strength=0.6)
    k.tag([hills, near, lights, haze], "valley")
    # campfire
    logs_m = k.mat("logs_m", (0.12, 0.06, 0.03), rough=0.9)
    logs = []
    for i in range(5):
        lg = k.cyl(f"log{i}", 0.07, 0.8, (0, 0, 0), logs_m, seg=8)
        lg.location = (0, 0.5, 0.05)
        lg.rotation_euler = (math.radians(70), 0, math.radians(i * 72))
        logs.append(lg)
    stones = [k.sphere(f"stone{i}", 0.12, (0.55 * math.cos(i * 0.7), 0.5 + 0.55 * math.sin(i * 0.7), 0.05),
                       k.mat("stone_m", (0.15, 0.14, 0.13), rough=1), seg=8) for i in range(9)]
    mats = (k.emission("f_out", (1.0, 0.25, 0.04), 6.0), k.emission("f_mid", (1.0, 0.55, 0.1), 8.0),
            k.emission("f_core", (1.0, 0.88, 0.55), 10.0))
    fire = a5.fire(k, "fire", (0, 0.5, 0.05), 0.6, 0.6, mats, seed=2)
    emb = a2.embers((0, 0.5, 1.3), (0.4, 0.3, 0.6), n=25, color=(1.0, 0.55, 0.15), strength=20, seed=3, name="sparks")
    k.tag([fire, emb], "fire")
    k.tag(logs + stones, "fire_pit")
    fl = k.light("POINT", (0, 0.4, 0.6), (1.0, 0.5, 0.18), 350, 0.3)
    fl.visible_camera = False
    fl.visible_glossy = False
    # group
    h = k.hero("krishna", (-0.85, 2.5, 0.0), face=-5, pose_name="point_up", tag_name="group")
    a2.tint_hero(h, (0.12, 0.25, 0.65), fac=0.35, blend="COLOR")
    rnd = random.Random(3)
    ochre = k.mat("fur_m", (0.25, 0.14, 0.05), rough=0.9)
    blue = k.mat("sash_m", (0.04, 0.07, 0.25), rough=0.8)
    bronze = k.mat("bronze_m", (0.2, 0.1, 0.05), rough=0.7)
    figs = [a5.prim_figure(k, "comp_l", (-1.7, 0.5, 0.0), ochre, h=1.85, kneel=True, face_deg=-60),
            a5.prim_figure(k, "comp_r", (1.6, 1.0, 0.0), blue, h=1.8, kneel=True, face_deg=70),
            a5.prim_figure(k, "comp_n", (-0.6, -0.8, 0.0), bronze, h=1.8, kneel=True, face_deg=170)]
    k.tag(figs, "group")
    rim = k.light("SPOT", (-4, 14, 6), (0.5, 0.65, 1.0), 2500, 1.0, target=(0, 1, 1), spot=40)
    k.camera((0.2, -4.2, 1.2), (0.2, 6.0, 3.0), lens=28)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=6, saturation=1.1)
