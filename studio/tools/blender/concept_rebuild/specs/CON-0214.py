"""CON-0214 Dynamic 3/4 Tandava lunge: cobalt-filigree warrior clutching blazing crimson beam with concentric sacred halos."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Tandava Lunge, Crimson Beam & Sacred Geometry"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior in splayed Tandava lunge with cobalt-blue metallic filigree", src="description / lighting_plan", tags=["figure"], min=0.04, where="center"),
    dict(item="Blazing vertical scarlet-crimson plasma beam and trishula", src="camera_plan / lighting_plan", tags=["beam"], min=0.025),
    dict(item="Concentric glowing crimson and lime/cobalt sacred-geometry halos", src="description / lighting_plan", tags=["halos"], min=0.02),
    dict(item="Gold-white flying sparks and reflective obsidian void floor", src="lighting_plan", tags=["sparks"], min=0.002),
    dict(item="Dynamic canted 3/4 action framing", src="camera_plan", cam=dict(lens_max=38)),
    dict(item="Void isolation lit purely by blazing crimson beam and cobalt filigree speculars", src="lighting_plan", visual=True),
    dict(item="Dark-mythic folkloric grit with glowing sacred geometry", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: pitch-black void; the crimson beam, red floor fissures and thin ring lines are the only light, with cobalt filigree glowing on the figure and red speculars on his metal",
    6: "partial: cracked obsidian with molten fissures and rubble adds grit, and the hexagram, tick and ring geometry reads as sacred; the figure is the Karna rig (no Shiva rig), the beam stands beside his raised hands rather than in his grip, and the feet crop at the frame edge",
}


def _cobalt_filigree_mat():
    """dark cobalt metal with glowing filigree lines (distorted wave rings) and a faint fresnel rim"""
    import bpy
    m = bpy.data.materials.new("cobalt_filigree")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.15, 0.65, 1)
    b.inputs["Metallic"].default_value = 0.85
    b.inputs["Roughness"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.86; mr.inputs["From Max"].default_value = 0.97
    nt.links.new(wv.outputs["Fac"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2.8
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (0.1, 0.42, 1.0, 1)
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


def build(k):
    import bpy
    import moves
    import _agent3
    import _agent5
    k.render_setup(samples=20, style="anime", exposure=-0.2)
    k.world_sky(zenith=(0.004, 0.003, 0.006), horizon=(0.012, 0.004, 0.008), ground=(0.003, 0.003, 0.004), strength=0.2)

    # cracked obsidian ground with molten crimson fissures, broken stones around: folkloric cremation-ground grit
    floor_m = _agent5.vein_mat("obsidian_crack", base=(0.012, 0.01, 0.012), gold=(1.0, 0.08, 0.05), strength=2.2, scale=1.4,
                               width=0.02, rough=0.22, spec=0.6)
    k.tag(k.disc("void_floor", 7.0, (0, 1.0, 0.0), floor_m, seg=64), "sparks")
    stone_m = k.mat_noise("ash_stone", (0.05, 0.045, 0.045), (0.12, 0.1, 0.09), scale=8.0, rough=0.9)
    for o in _agent5.rocks(k, (0.0, 2.6, 0.0), (3.2, 1.6), 9, r=(0.18, 0.45), m=stone_m, seed=21, name="rubble"):
        k.tag(o, "sparks")

    # splayed Tandava lunge: left leg flung up and across, right hand on the beam
    fig = k.hero("karna", (0.0, 0.5, 0.0), face=-26, pose_name="sword_draw", tag_name="figure", silhouette=_cobalt_filigree_mat())
    fig.move("torso", (0, 0, -0.24))
    fig.move("foot_ik.L", (0.5, -0.25, 0.55))
    fig.move("foot_ik.R", (-0.32, 0.2, 0.0))
    moves.arm(fig, "R", (0.55, -0.1, 0.2), (0.6, -0.2, 0.6), (0.3, -0.2, 0.9))
    moves.arm(fig, "L", (0.9, -0.1, 0.15), (0.8, -0.2, 0.55), (0.6, -0.2, 0.8))
    fig.turn("head", "Z", -12)
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # blazing vertical crimson plasma beam with trishula head (kept below anime clip strength)
    crim_em = k.emission("crimson_beam", (1.0, 0.03, 0.06), 2.6)
    core_em = k.emission("beam_core", (1.0, 0.55, 0.45), 3.0)
    glow_m = k.glow_falloff("beam_glow", (1.0, 0.05, 0.08), strength=1.2)
    parts = [k.cyl("plasma_beam", 0.06, 9.0, (-0.6, 0.3, -0.2), crim_em, seg=14),
             k.cyl("plasma_core", 0.025, 9.0, (-0.6, 0.28, -0.2), core_em, seg=10),
             k.cyl("plasma_glow", 0.14, 9.0, (-0.6, 0.3, -0.2), glow_m, seg=20),
             k.cyl("trishul_L", 0.03, 0.6, (-0.8, 0.3, 2.3), crim_em, seg=8, r2=0.004, rot=(0, -20, 0)),
             k.cyl("trishul_R", 0.03, 0.6, (-0.4, 0.3, 2.3), crim_em, seg=8, r2=0.004, rot=(0, 20, 0)),
             k.box("trishul_bar", (0.5, 0.05, 0.05), (-0.6, 0.3, 2.3), crim_em)]
    for o in parts:
        o.visible_shadow = False
        k.tag(o, "beam")

    # concentric sacred-geometry rings: thin emissive lines only (no filled disc)
    cam_pos = (0.75, -3.8, 1.15)
    c = (0.0, 1.8, 1.5)
    ring_cols = [((1.0, 0.05, 0.08), 0.95, 0.02), ((0.35, 1.0, 0.25), 1.3, 0.016), ((0.15, 0.45, 1.0), 1.7, 0.022),
                 ((1.0, 0.05, 0.08), 2.15, 0.026), ((0.35, 1.0, 0.25), 2.25, 0.012)]
    for i, (col, R, w) in enumerate(ring_cols):
        o = k.torus(f"ring{i}", R, w, c, k.emission(f"ring_m{i}", col, 2.4), rot=(90, 0, 8), seg=96, minor=6)
        o.visible_shadow = False
        k.tag(o, "halos")
    # hexagram (two triangles) and radial ticks, in the ring plane
    from mathutils import Vector, Matrix
    rotm = Matrix.Rotation(math.radians(8), 3, "Z") @ Matrix.Rotation(math.radians(90), 3, "X")
    ctr = Vector(c)
    gold_m = k.emission("geo_gold", (1.0, 0.7, 0.2), 2.2)
    red_m = k.emission("geo_red", (1.0, 0.08, 0.1), 2.4)
    def seg_line(name, a, b, m, w):
        pa, pb = ctr + rotm @ Vector(a), ctr + rotm @ Vector(b)
        mid = (pa + pb) / 2; d = pb - pa
        o = k.box(name, (w, w, d.length), (0, 0, 0), m)
        o.location = mid
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.visible_shadow = False
        k.tag(o, "halos")
    for t, off in enumerate((90, 270)):
        pts = [(1.3 * math.cos(math.radians(off + 120 * j)), 1.3 * math.sin(math.radians(off + 120 * j)), 0) for j in range(3)]
        for j in range(3):
            seg_line(f"tri{t}_{j}", pts[j], pts[(j + 1) % 3], red_m, 0.022)
    for j in range(24):
        a = math.radians(j * 15)
        r0, r1 = (1.75, 2.1) if j % 2 else (1.75, 1.95)
        seg_line(f"tick{j}", (r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), 0), gold_m, 0.02)

    # gold-white flying sparks
    sp = k.motes((0.0, 0.6, 1.4), (2.2, 1.4, 1.6), n=200, r=(0.006, 0.016), color=(1.0, 0.8, 0.4), strength=3.0, seed=14, name="tandava_sparks")
    k.tag(sp, "sparks")

    k.light("POINT", (-0.55, 0.0, 1.5), color=(1.0, 0.06, 0.1), energy=500, size=0.3).visible_camera = False
    k.light("SPOT", (-2.2, 2.5, 2.8), color=(0.25, 0.58, 1.0), energy=1600, size=0.5, target=(0.0, 0.5, 1.3), spot=45)

    k.camera(cam_pos, (0.0, 0.5, 1.3), lens=34, roll=-10)
    k.post(bloom=0.5, bloom_threshold=0.85, posterize=12, ink=0.8, ink_color=(0.01, 0.005, 0.01), contrast=14, vignette=0.45)
