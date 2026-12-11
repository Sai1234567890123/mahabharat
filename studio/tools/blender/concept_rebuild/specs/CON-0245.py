"""CON-0245 Lighting & scale reference: glowworm Patala cave, tiny silhouette in a warm torch alcove above a silky stream."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Patala Cave: Glowworm Vault and the Lone Torchlit Figure"
CHECKLIST = [
    dict(item="Soaring cavern vault of wet dark rock fills the frame", src="description / camera", tags=["cave"], min=0.4),
    dict(item="Dense cyan glowworm pinpoints overhead", src="lighting", tags=["glowworms"], min=0.05, where="top"),
    dict(item="Tiny silhouetted figure centred on a rocky ledge", src="description", tags=["arjuna"], min=0.0003, where="center"),
    dict(item="Warm amber torchlight alcove behind the figure", src="lighting", tags=["alcove"], min=0.005),
    dict(item="Silky long-exposure stream in the foreground", src="camera / vfx", tags=["stream"], min=0.04, where="bottom"),
    dict(item="Low river-level wide lens looking up the stream", src="camera", cam=dict(lens_max=28, z_max=1.5, pitch_min=0)),
    dict(item="Abyssal black, electric cyan, misty teal, pinpoint amber palette", src="lighting palette", visual=True),
    dict(item="Hushed, otherworldly scale (figure tiny against the vault)", src="story / vfx", visual=True),
]
TARGET_CELL = (7, 4)
VISUAL = {6: "pass: abyssal black rock, electric-cyan glowworm vault, teal misty water, amber alcove core (alcove glow larger than a pinpoint)",
          7: "pass: tiny silhouette in a torchlit alcove under a vast glowworm vault; vault reads closer than colossal"}


def glow_rock(name, rock=(0.01, 0.014, 0.02), glow=(0.1, 0.85, 1.0), strength=40.0, scale=40.0, size=0.12):
    """wet dark rock speckled with emissive glowworm dots (voronoi F1)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rock, 1)
    bs.inputs["Roughness"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = size; mr.inputs["From Max"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    cl = nt.nodes.new("ShaderNodeMapRange"); cl.inputs["From Min"].default_value = 0.35; cl.inputs["From Max"].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], cl.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0]); nt.links.new(cl.outputs["Result"], mul.inputs[1])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], st.inputs[0])
    bs.inputs["Emission Color"].default_value = (*glow, 1)
    nt.links.new(st.outputs[0], bs.inputs["Emission Strength"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def build(k):
    rnd = random.Random(245)
    k.render_setup(samples=20, style="photoreal", exposure=0.5)
    k.world_sky(zenith=(0.0, 0.005, 0.01), horizon=(0.0, 0.01, 0.015), strength=0.1)
    vault_m = glow_rock("glowworm_rock")
    dark = k.mat_noise("wet_rock", (0.004, 0.006, 0.009), (0.03, 0.04, 0.05), scale=2, rough=0.2, bump=1.0)
    # cavern shell (seen from inside) and hanging rock masses
    shell = k.sphere("vault", 1.0, (0, 6, 2), vault_m, seg=64, scale=(16, 30, 11))
    k.displace(shell, strength=0.12, size=0.12, seed=1)   # local units: shell is scaled ~16-30x
    k.tag(shell, "glowworms")
    gw = []
    for i in range(14):
        a = rnd.uniform(-1, 1)
        o = k.sphere(f"mass{i}", rnd.uniform(1.5, 3.5), (a * 9, rnd.uniform(-2, 14), rnd.uniform(9, 12)), vault_m, seg=24,
                     scale=(rnd.uniform(1, 1.8), rnd.uniform(0.8, 1.4), rnd.uniform(0.6, 1.2)))
        k.displace(o, strength=0.8, size=0.8, seed=i)
        gw.append(o)
    # side walls + ledge
    for sx in (-1, 1):
        for j in range(5):
            o = k.sphere(f"wall{sx}{j}", rnd.uniform(2.5, 4), (sx * rnd.uniform(6.5, 9), -4 + j * 4, rnd.uniform(1, 4)), vault_m, seg=24,
                         scale=(1, 1.3, 1.4))
            k.displace(o, strength=0.9, size=1.0, seed=10 + j)
            k.tag(o, "cave")
    ledge = k.box("ledge", (5, 3, 1.4), (0.6, 6.5, 0.4), dark)
    k.displace(ledge, strength=0.4, size=0.6, seed=3)
    k.tag(ledge, "cave")
    # warm torch alcove: recess glow + amber light, tiny silhouette in front
    al = k.sphere("alcove", 1.0, (0.6, 7.6, 2.3), k.glow_falloff("alcove_m", (1.0, 0.55, 0.2), 10.0, 1.2), seg=32, scale=(1.8, 0.3, 2.2))
    al.visible_shadow = False
    k.tag(al, "alcove")
    k.light("POINT", (0.6, 7.1, 1.6), color=(1.0, 0.55, 0.2), energy=250, size=0.15)
    k.tag(k.sphere("torch", 0.06, (0.95, 7.0, 1.95), k.emission("torch_m", (1.0, 0.6, 0.2), 60)), "alcove")
    k.hero("arjuna", (0.45, 6.6, 1.1), face=0, pose_name="stand", scale=1.0, silhouette=k.silhouette_mat())
    # silky stream: glossy teal sheet with soft cyan emission, threading down past rocks toward the camera
    water = k.mat_noise("silky_water", (0.02, 0.08, 0.1), (0.3, 0.55, 0.65), scale=3, rough=0.08, bump=0.05)
    st = k.plane("stream", 7, 20, (0, -3, -0.15), water)
    k.tag(st, "stream")
    for i in range(9):
        r = k.sphere(f"boulder{i}", rnd.uniform(0.4, 1.1), (rnd.choice((-1, 1)) * rnd.uniform(2.2, 3.5), rnd.uniform(-10, 4), 0.0), dark,
                     seg=20, scale=(1.3, 1, 0.6))
        k.displace(r, strength=0.3, size=0.4, seed=20 + i)
        k.tag(r, "cave")
    gw.append(k.motes((0, 6, 9), (10, 10, 1.0), n=700, r=(0.03, 0.07), color=(0.15, 0.9, 1.0), strength=30, seed=5, name="motes"))
    for o in gw:
        k.tag(o, "glowworms")
    k.light("AREA", (0, 4, 9), color=(0.2, 0.7, 1.0), energy=600, size=14, target=(0, 4, 0))
    k.camera((0.3, -8, 1.1), (0.4, 6, 3.2), lens=24)
    k.post(mist=(5, 25, (0.05, 0.25, 0.32), 0.25), bloom=0.7, vignette=0.35, contrast=10, saturation=1.15)


