"""REF-0272 as a Ganga origin beat (9:16): bioluminescent night river at the edge of dusk; the glowing cyan river goddess
Ganga rises from the water seen from a low heroic angle, a cyan orb lifted in her hands, hand-drawn energy curls and a
stylized spray at her feet, while a lone fisherman's boat and a palm shore sit as black silhouettes against a magenta-
amber afterglow under a deep indigo sky. Cel/NPR look. (Goddess built from primitives: no female rig; no title card,
festival art or interview from the reel.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ganga rises: the cyan goddess over the night river"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Glowing cyan river goddess rising from the water", src="start_beats / mahabharata_application", tags=["goddess"], min=0.06),
    dict(item="Glowing cyan orb held aloft", src="vfx_elements", tags=["orb"], min=0.004),
    dict(item="Hand-drawn energy curls and stylized spray around her", src="vfx_elements", tags=["fx"], min=0.03),
    dict(item="Fisherman's boat silhouetted on the river", src="start_beats", tags=["boat"], min=0.006),
    dict(item="Palm shore silhouettes against the dusk", src="start_beats / atmosphere", tags=["palms"], min=0.02),
    dict(item="Bioluminescent night water", src="atmosphere / lighting", tags=["water"], min=0.15),
    dict(item="Low-angle heroic deity framing", src="camera_angle", cam=dict(z_max=1.0, pitch_min=5)),
    dict(item="Colour-scripted cyan bioluminescence and magenta-gold rim on deep indigo; bold graphic cel/watercolour look", src="lighting / palette / art_style", visual=True),
]
VISUAL = {
    7: "partial: cyan glow on a magenta-amber afterglow band under an indigo sky, posterized cel look; but the voronoi water reads as a neon grid and the primitive goddess is a stiff cone figure",
}

CAM = (0.0, -9.0, 0.5)


def water_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.02, 0.06, 1)
    b.inputs["Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 0.6
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 0.35, 1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.0, 0.9, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.06
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.2
    return m


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as a2
    import _agent3 as a3
    import _agent4 as a4
    import _agent5 as a5
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.09), horizon=(0.8, 0.25, 0.4), ground=(0.02, 0.02, 0.05), strength=1.0)
    k.sun(azimuth=170, elevation=2, color=(1.0, 0.45, 0.35), strength=1.0)
    # amber afterglow band on the horizon
    glow = k.plane("afterglow", 400, 18, (0, 180, 6), a5.gradient_emit("afterglow_m", (1.0, 0.45, 0.08), (0.6, 0.08, 0.35), 1.4, axis="Z"),
                   rot=(90, 0, 0))
    water = k.plane("water", 400, 400, (0, 150, 0), water_mat("biolum"))
    k.tag(water, "water")
    # the goddess: neon body (robe cone, torso, head, crown, raised arms, streaming hair)
    body = a5.rim_emit("goddess_m", base=(0.0, 0.45, 0.7), rim=(0.5, 1.0, 1.0), strength=1.4, rim_strength=2.6)
    deep = a5.rim_emit("goddess_deep", base=(0.0, 0.15, 0.45), rim=(0.3, 0.9, 1.0), strength=1.2, rim_strength=2.4)
    s = 1.7
    P = [k.cyl("g_robe", 0.75 * s, 1.5 * s, (0, 0, -0.2), deep, seg=24, r2=0.22 * s),
         k.cyl("g_torso", 0.22 * s, 0.55 * s, (0, 0, 1.3 * s - 0.2), body, seg=16, r2=0.18 * s),
         k.sphere("g_head", 0.13 * s, (0, -0.02, 2.02 * s - 0.2), body, seg=16, scale=(0.9, 1.0, 1.15)),
         k.cyl("g_crown", 0.1 * s, 0.22 * s, (0, -0.02, 2.12 * s - 0.2), body, seg=12, r2=0.03 * s)]
    sh = {sx: Vector((sx * 0.22 * s, 0, 1.8 * s - 0.2)) for sx in (-1, 1)}
    hands = []
    for sx in (-1, 1):
        el = sh[sx] + Vector((sx * 0.35 * s, -0.08, 0.15 * s))
        hd = Vector((sx * 0.14 * s, -0.15, 2.45 * s - 0.2))
        P += [a5.beam(k, f"g_up{sx}", tuple(sh[sx]), tuple(el), 0.06 * s, 0.05 * s, body),
              a5.beam(k, f"g_fo{sx}", tuple(el), tuple(hd), 0.05 * s, 0.035 * s, body)]
        hands.append(hd)
    hair = []
    for i in range(5):
        pts = [Vector((0.04 * (i - 2), 0.08, 2.0 * s - 0.2)), Vector((0.3 + 0.12 * i, 0.3, 1.8 * s - 0.2)),
               Vector((0.7 + 0.2 * i, 0.4, 1.3 * s - 0.2)), Vector((1.0 + 0.3 * i, 0.5, 0.9 * s - 0.2 + 0.1 * i))]
        hair.append(k.ribbon(f"g_hair{i}", pts, [0.08, 0.14, 0.12, 0.02], deep, up=(0, 1, 0)))
    k.tag(P + hair, "goddess")
    oc = (hands[0] + hands[1]) / 2 + Vector((0, 0, 0.3))
    orb = [k.sphere("orb", 0.22, tuple(oc), k.emission("orb_m", (0.6, 1.0, 1.0), 3.0), seg=24),
           k.sphere("orb_glow", 0.55, tuple(oc + Vector((0, 0.05, 0))), k.glow_falloff("orb_glow_m", (0.0, 0.85, 1.0), 1.3, 1.8), seg=24)]
    k.tag(orb, "orb")
    k.light("POINT", tuple(oc + Vector((0, -0.6, 0))), (0.3, 0.9, 1.0), 300, 0.3).visible_camera = False
    # energy curls and spray
    curl_m = k.emission("curl_m", (0.4, 1.0, 1.0), 2.2)
    fx = []
    for i in range(5):
        pts = a2.arc_points((0, -0.4 - 0.05 * i, 1.2 + 0.6 * i), 0.9 + 0.25 * i, -40 + 70 * i, 230 + 70 * i, n=36, plane="XZ",
                            wobble=0.05, seed=i, spiral=0.6)
        fx.append(k.ribbon(f"curl{i}", pts, [0.015 + 0.07 * math.sin(math.pi * t / (len(pts) - 1)) for t in range(len(pts))], curl_m,
                           up=(0, 1, 0)))
    spray_m = k.mat("spray_m", (0.7, 0.95, 1.0), rough=0.5, emit=(0.4, 0.9, 1.0), emit_strength=0.8)
    fx.append(a5.blobs(k, "spray", (0, -0.2, 0.15), (2.0, 0.6, 0.12), 22, (0.15, 0.4), spray_m, seed=3, squash=(1.4, 1.0, 0.7)))
    for i in range(10):
        a = math.radians(15 + 15 * i)
        p0 = Vector((math.cos(a) * 1.2, -0.3, 0.1))
        fx.append(k.ribbon(f"jet{i}", [p0, p0 + Vector((math.cos(a) * 0.6, 0, 0.7 + 0.3 * math.sin(a))),
                                       p0 + Vector((math.cos(a) * 1.4, 0, 0.9))], [0.12, 0.08, 0.01], spray_m, up=(0, 1, 0)))
    for o in fx:
        o.visible_shadow = False
    k.tag(fx, "fx")
    # silhouettes: fisherman's boat and palm shore
    sil = k.emission("sil_m", (0.01, 0.0, 0.02), 1.0)
    bt = a3.boat(k, (3.6, 9, 0), length=5.0, beam=1.3, face=-15, wood=sil, rim=sil, deck=sil, name="boat")
    fisher = a5.prim_figure(k, "fisher", (3.6, 9, 0.15), sil, h=1.8, kneel=False, face_deg=-15)
    pole = a5.beam(k, "oar", (3.3, 8.9, 1.4), (5.0, 8.6, -0.2), 0.05, 0.05, sil)
    k.tag([bt, fisher, pole], "boat")
    palms = []
    for i, (x, y, hh, ln) in enumerate([(-9, 40, 14, -12), (-12.5, 44, 17, 6), (-6, 46, 11, 15), (10, 42, 15, 10), (13, 46, 12, -8)]):
        palms.append(a4.palm(k, (x, y, 0), h=hh, m=sil, lean=ln, seed=i, name=f"palm{i}"))
    palms.append(k.box("shore", (80, 6, 1.4), (0, 46, 0.3), sil))
    k.tag(palms, "palms")
    k.camera(CAM, (0.0, 0.0, 2.8), lens=28)
    k.post(bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.8, vignette=0.3, contrast=10, saturation=1.2)
