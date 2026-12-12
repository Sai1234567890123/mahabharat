"""REF-0390 Vishada Yoga resolved: Arjuna facing the Himalaya at night (reel rebuild, original scene, 9:16 2D anime).
The last beat of the despair-to-clarity arc: a locked-off, eye-level, centred rear view over Arjuna's shoulders as he
stands on a dark rock ledge facing a starry indigo night sky and a row of snow-capped peaks under a crisp full moon; a
soft white self-glow still clings to him from the lightning beat, and the last two black shadow doubts with white eyes
dissolve into the dark at the frame edges. Flat cel shading, ink outlines, icy cyan-white moonlight on deep indigo."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vishada Yoga resolved: Arjuna before moonlit snow peaks"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna seen from behind, centred, facing the horizon", src="end_beats / camera_angle", tags=["arjuna"], min=0.04),
    dict(item="Snow-capped mountain peaks on the horizon", src="end_beats / blender_tasks", tags=["peaks"], min=0.06),
    dict(item="Starry night sky with a crisp moon", src="end_beats / lighting", tags=["moon"], min=0.002),
    dict(item="White self-glow aura around the figure", src="vfx_elements", tags=["aura"], min=0.01),
    dict(item="Last black shadow figures with white eyes fading at the edges", src="blender_tasks / middle_beats",
         tags=["shadows"], min=0.01),
    dict(item="Eye-level, centred rear-view back shot, locked off", src="camera_angle",
         cam=dict(z_min=1.3, z_max=2.2, pitch_min=-8, pitch_max=10)),
    dict(item="Crisp moonlight and radiant white self-glow after the storm", src="lighting", visual=True),
    dict(item="Stormy indigo, pure black silhouettes, icy cyan-white; calm nocturnal awe", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: crisp full moon with a halo, cool moonlit snow faces on the peaks and a white self-glow behind Arjuna so his dark back cuts against it; the glow reads as an oval shell (posterize stipple at preview samples) rather than light coming off his body",
          7: "pass: deep stormy indigo sky and valley haze, pure black shadow doubts with white eyes at both edges, icy cyan-white snow and glow; calm, still, centred nocturnal mood (peaks are faceted crystal-like, not soft snow ridges)"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(390)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    cam = (0.0, -3.4, 1.75)
    k.world_sky(zenith=(0.01, 0.012, 0.05), horizon=(0.08, 0.1, 0.25), ground=(0.01, 0.01, 0.03), strength=0.8, stars=1.0,
                star_color=(0.85, 0.9, 1.0))
    k.sun(azimuth=200, elevation=28, color=(0.7, 0.82, 1.0), strength=1.2)      # moonlight from ahead-left: rims him
    # snow-capped peaks: slate rock below, white snow above ~55 % of the height (object Z ramp)
    snow = bpy.data.materials.new("snow_rock")
    nt = snow.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mad = nt.nodes.new("ShaderNodeMath"); mad.operation = "MULTIPLY_ADD"; mad.inputs[1].default_value = 10.0
    nt.links.new(nz.outputs["Fac"], mad.inputs[0]); nt.links.new(sep.outputs["Z"], mad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 22; mr.inputs["From Max"].default_value = 24
    nt.links.new(mad.outputs[0], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.12, 0.15, 0.32, 1); ramp.color_ramp.elements[1].color = (0.85, 0.9, 1.0, 1)
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.35  # snow reads under backlight
    pk = k.mountains((0, 140), 260, 60, depth=10, m=snow, seed=4, peaks=9)
    k.tag(pk, "peaks")
    far = k.mountains((0, 220), 420, 90, depth=10, m=snow, seed=9, peaks=11, name="far_peaks")
    k.tag(far, "peaks")
    # dark snowfield / valley floor and the rock ledge he stands on
    k.plane("valley", 600, 400, (0, 150, -12), k.mat("valley", (0.07, 0.09, 0.2), 0.8))
    rock = k.mat("ledge", (0.03, 0.03, 0.05), 0.9)
    led = k.sphere("ledge", 3.0, (0, 0.4, -2.55), rock, seg=20, scale=(1.5, 1.6, 0.9))
    k.tag(led, "ledge")
    # full moon upper left with a soft halo
    moon = k.sphere("moon", 9, (-60, 300, 120), k.emission("moon_m", (0.9, 0.95, 1.0), 6.0), seg=24)
    k.tag(moon, "moon")
    k.tag(k.halo((-60, 295, 120), 26, color=(0.6, 0.75, 1.0), strength=1.0, face_to=cam, rings=1, name="moon_glow"), "moon_glow")
    # Arjuna, back to the camera
    h = k.hero("arjuna", (0, 0, 0), face=180, pose_name="stand", tag_name="arjuna")
    A.no_hero_subsurf()
    k.light("AREA", (0, 3, 3), color=(0.75, 0.88, 1.0), energy=300, size=2, target=(0, 0, 1.2))   # rim from ahead
    aura = k.glow_falloff("aura_m", (0.85, 0.95, 1.0), 0.7, 4.5)
    a = k.sphere("aura", 1.0, (0, 0.55, 1.0), aura, seg=24, scale=(0.62, 0.25, 1.05))   # behind him: his back cuts dark against it
    a.visible_shadow = False
    k.tag(a, "aura")
    # last shadow doubts at the frame edges, half-dissolved into the dark
    black = k.emission("shadow_black", (0.004, 0.004, 0.008), 1.0)
    eye_m = k.emission("eye_white", (1.0, 1.0, 1.0), 6.0)
    for i, (x, y) in enumerate(((-1.7, 1.6), (1.8, 2.4))):
        o, eyes = A.shadow_figure(k, f"shade{i}", (x, y, -0.1), 1.9, black, eye_m, horns=(i == 1), face_to=cam[:2])
        k.tag(o, "shadows")
    k.motes((0, 30, 8), (40, 30, 10), n=120, r=(0.03, 0.08), color=(0.8, 0.9, 1.0), strength=3.0, seed=3, name="snowmotes")
    k.camera(cam, (0, 30, 3.5), lens=30)
    k.post(mist=(40, 200, (0.1, 0.13, 0.3), 0.55), bloom=0.4, bloom_threshold=1.0, posterize=10, ink=0.8, vignette=0.35,
           saturation=1.1, contrast=8)
