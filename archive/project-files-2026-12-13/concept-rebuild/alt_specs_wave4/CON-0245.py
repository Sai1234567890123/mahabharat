"""CON-0245 Lighting & scale reference: glowworm Patala cave, tiny silhouette in a warm torch alcove above a silky stream."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Patala Cave: Glowworm Vault and the Lone Torchlit Figure"
TARGET_CELL = (7, 4)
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
VISUAL = {
    6: "pass: abyssal black rock, electric cyan glowworm field, teal stream, single amber alcove; alcove disc reads too round and clean",
    7: "partial: figure is tiny against the vault, but the vault is shallower than the reel and the stream reads as a flat white sheet rather than silky water over rocks",
}


def glow_rock(name, rock, glow, strength=40.0, scale=40.0, size=0.12):
    """wet dark rock speckled with emissive glowworm dots (voronoi F1)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rock, 1)
    bs.inputs["Roughness"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.5; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = size
    mr.inputs["From Max"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    cl = nt.nodes.new("ShaderNodeMapRange")       # clusters: dots only where the noise is high
    cl.inputs["From Min"].default_value = 0.45
    cl.inputs["From Max"].default_value = 0.6
    nt.links.new(nz.outputs["Fac"], cl.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    nt.links.new(cl.outputs["Result"], mul.inputs[1])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], st.inputs[0])
    bs.inputs["Emission Color"].default_value = (*glow, 1)
    nt.links.new(st.outputs[0], bs.inputs["Emission Strength"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.6
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def build(k):
    rnd = random.Random(245)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.0, 0.005, 0.01), horizon=(0.0, 0.01, 0.015), strength=0.5)
    gm = glow_rock("glowworm_rock", (0.01, 0.014, 0.02), (0.1, 0.85, 1.0), strength=60, scale=45, size=0.14)
    wet = k.mat_noise("wet_rock", (0.004, 0.006, 0.009), (0.04, 0.06, 0.075), scale=2, rough=0.25, bump=1.2)
    # vault: big displaced inverted dome overhead, side masses
    v = k.sphere("vault", 1.0, (0, 6, 2), gm, seg=64, scale=(16, 30, 11))
    k.displace(v, strength=2.5, size=2.0, seed=3)
    k.tag(v, "glowworms")
    for sx in (-1, 1):
        for j in range(4):
            w = k.sphere(f"wall{sx}_{j}", rnd.uniform(1.8, 3.0), (sx * rnd.uniform(4.2, 6.0), -1 + j * 3.2, rnd.uniform(0.5, 3)),
                         gm if j % 2 else wet, seg=32, scale=(1, 1.3, 1.4))
            k.displace(w, strength=0.8, size=0.8, seed=j + (sx + 1) * 10)
            k.tag(w, "cave")
    # ledge, alcove and the figure
    led = k.box("ledge", (5, 3, 1.4), (0.6, 6.5, 0.4), wet)
    k.displace(led, strength=0.3, size=0.6)
    k.tag(led, "cave")
    k.tag(k.sphere("alcove", 1.0, (0.6, 7.8, 2.0), k.glow_falloff("alcove_m", (1.0, 0.55, 0.2), 4.0, 2.5),
                   seg=32, scale=(1.3, 0.3, 1.5)), "alcove")
    k.light("POINT", (0.6, 7.1, 1.7), color=(1.0, 0.55, 0.2), energy=120, size=0.3)
    k.sphere("torch", 0.05, (0.95, 7.0, 1.95), k.emission("torch_m", (1.0, 0.6, 0.2), 60), seg=10)
    sil = k.silhouette_mat()
    F = [k.cyl("fig_legs", 0.07, 0.8, (0.45, 6.6, 1.1), sil, r2=0.1, seg=10),
         k.cyl("fig_body", 0.12, 0.6, (0.45, 6.6, 1.85), sil, r2=0.16, seg=10),
         k.sphere("fig_head", 0.1, (0.45, 6.6, 2.55), sil, seg=12)]
    k.tag(k.join(F, "arjuna"), "arjuna")
    # silky stream and boulders
    sm = k.mat("silky_water", (0.3, 0.55, 0.65), rough=0.5, emit=(0.15, 0.5, 0.6), emit_strength=0.6)
    st = k.plane("stream", 7.0, 16, (0, -1, -0.05), sm)
    k.displace(st, strength=0.15, size=1.0)
    k.tag(st, "stream")
    for j in range(9):
        b = k.sphere(f"boulder{j}", rnd.uniform(0.3, 0.8), (rnd.choice((-1, 1)) * rnd.uniform(2.4, 3.8), rnd.uniform(-3, 5), 0),
                     wet, seg=24, scale=(1.3, 1, 0.6))
        k.displace(b, strength=0.15, size=0.4, seed=j)
        k.tag(b, "cave")
    k.motes((0, 6, 9), (10, 10, 1.0), n=300, r=(0.03, 0.07), color=(0.15, 0.9, 1.0), strength=20, seed=1, name="motes")
    k.light("AREA", (0, 4, 9), color=(0.2, 0.7, 1.0), energy=1500, size=10, target=(0, 4, 0))
    k.camera((0.3, -8, 1.1), (0.4, 6, 3.2), lens=24)
    k.post(mist=(6, 30, (0.05, 0.25, 0.3), 0.25), bloom=0.7, vignette=0.4, contrast=10, saturation=1.1)
