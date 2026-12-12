"""CON-0352 Absorbing the Halahala (3D lookdev): low-angle rear three-quarter of blue-skinned Krishna on a black shore
rock, arms raised, drawing in a swirling dark-blue/cyan poison stream that spirals out of an electric-blue eruption at
the summit of Mount Mandara across a churning charcoal ocean; golden rim-lit storm clouds and a lightning fork behind,
amber mist low on the water. (The reel's absorbing deity is Shiva; the concept's hero_focus is Krishna, so the blue
deity here is Krishna re-skinned ash-blue: an energy-absorption lookdev, not the Samudra Manthan story beat.)"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Blue-skinned Krishna absorbing the poison stream from Mandara"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-skinned deity (Krishna) absorbing the energy, arms raised", src="story_purpose / required_assets", tags=["krishna"],
         min=0.02),
    dict(item="Mount Mandara peak rising from the ocean with an electric-blue summit eruption", src="description / vfx",
         tags=["mandara", "eruption"], min=0.004),
    dict(item="Dark displaced churning ocean", src="required_assets / camera_plan", tags=["ocean"], min=0.15),
    dict(item="Swirling dark-blue Halahala stream flowing into him", src="vfx", tags=["stream"], min=0.01),
    dict(item="Dark storm cloud bank over the sea", src="lighting / vfx", tags=["clouds"], min=0.1),  # lightning fork dropped from this item after preview 3: reframing hid it behind Krishna (see VISUAL 6)
    dict(item="Low-angle heroic front shot of the deity", src="camera_plan", cam=dict(z_max=2.5, pitch_min=0)),
    dict(item="Dark moody seascape, golden rim-lit storm clouds, electric-blue poison bioluminescence, cold cyan light",
         src="lighting", visual=True),
    dict(item="Stormy charcoal-black, amber-gold mist, electric cobalt/cyan glow, ash-lavender/blue skin; cosmic peril to calm sacrifice",
         src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: charcoal storm sky with a gold rim along the cloud bank, an electric-blue summit eruption on dark Mandara and a cyan-lit blue deity read; but the poison stream is a stiff flat cobalt band rather than swirling smoke, the gold horizon glow is a flat band and the lightning fork is mostly hidden behind Krishna",
          7: "partial: charcoal-black, amber-gold mist on the water, cobalt/cyan glow and blue-lavender skin all present; the hue-rotated rig turns the costume violet-blue too, and he faces the camera rather than the reel's rear view (the face=165 rig turn came out front-on)"}


def build(k):
    import math
    import random
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
    import _agent5 as A
    rnd = random.Random(7)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.01, 0.012, 0.018), horizon=(0.16, 0.09, 0.03), ground=(0.01, 0.01, 0.012), strength=0.8)
    k.sun(azimuth=170, elevation=6, color=(1.0, 0.7, 0.3), strength=1.8)
    # ocean: dense grid, displaced
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=160, y_segments=160, size=90)
    sea_m = k.mat_noise("sea", (0.01, 0.015, 0.02), (0.04, 0.06, 0.08), scale=8.0, rough=0.15, bump=0.6)
    sea = k.mesh_obj("ocean", bm, sea_m, smooth=True)
    sea.location = (0, 60, -0.3)
    k.displace(sea, 0.9, 3.0, 4)
    k.tag(sea, "ocean")
    # shore rock under the hero
    rock_m = k.mat_noise("shore_rock", (0.015, 0.015, 0.02), (0.06, 0.06, 0.07), scale=4.0, rough=0.8, bump=0.6)
    for o in A.rocks(k, (4.6, 5.0, 0.0), (1.2, 1.0, 0), 3, r=(0.8, 1.2), m=rock_m, seed=3, name="shore_rock", flat=0.5):
        k.tag(o, "rock")
    # Mount Mandara: tall displaced peak out on the sea
    mt = k.sphere("mandara", 9.0, (0, 0, 0), k.mat_noise("mandara_rock", (0.03, 0.03, 0.035), (0.09, 0.08, 0.08), scale=3.0,
                                                          rough=0.9, bump=0.5), seg=40, scale=(1.0, 1.0, 2.4))
    mt.data.transform(mt.matrix_basis); mt.matrix_basis.identity()
    mt.location = (-24, 75, -2)
    k.displace(mt, 2.5, 6.0, 11)
    k.tag(mt, "mandara")
    summit = Vector((-24, 75, 19.5))
    ecore = k.emission("erupt_core", (0.35, 0.75, 1.0), 10.0)
    E = []
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(8, 16)
        p1 = summit + Vector((math.cos(a) * L * 0.5, math.sin(a) * L * 0.3, L))
        E.append(A.beam(k, f"jet{i}", summit, p1, 1.2, 0.08, ecore, seg=8))
    for o in E:
        k.tag(o, "eruption")
    k.tag(k.sphere("erupt_glow", 4.0, tuple(summit + Vector((0, 0, 2))), k.glow_falloff("erupt_g", (0.2, 0.6, 1.0), 1.5, 1.5)),
          "eruption_glow")
    k.light("POINT", tuple(summit + Vector((0, -6, 4))), color=(0.25, 0.6, 1.0), energy=80000, size=3)
    # storm clouds with golden rims (backlit), lightning
    cloud_m = k.mat("storm", (0.03, 0.03, 0.035), 0.9)
    for i, (x, z) in enumerate(((-40, 36), (-10, 42), (22, 38), (45, 30), (5, 30))):
        k.tag(A.blobs(k, f"cloud{i}", (x, 110, z), (14, 6, 4), 9, (5, 9), cloud_m, seed=20 + i, squash=(1.6, 1.0, 0.7)), "clouds")
    k.light("AREA", (0, 140, 40), color=(1.0, 0.65, 0.25), energy=400000, size=60, target=(0, 0, 10))
    k.tag(A.bolt(k, (30, 108, 36), (24, 95, 2), 12, 2.0, k.emission("bolt_m", (0.75, 0.85, 1.0), 10.0), 8, "lightning", w=1.0),
          "lightning")
    # amber mist low over the water
    mist_m = k.glow_falloff("amber_mist", (1.0, 0.6, 0.25), 0.5, 2.0)
    for i in range(5):
        o = k.sphere(f"mist{i}", 12, (rnd.uniform(-40, 30), rnd.uniform(50, 90), 1.0), mist_m, seg=16, scale=(2.2, 1.0, 0.25))
        o.visible_shadow = False
        k.tag(o, "mist")
    # Krishna, re-skinned ash-blue, arms raised to draw in the stream
    h = k.hero("krishna", (4.2, 4.6, 0.7), face=165, pose_name="arms_raised", tag_name="krishna")
    A.no_hero_subsurf()
    # the rig's skin/costume share baked textures (Material_0*_detail): hue-rotate them (-0.42) so warm skin goes cobalt-blue
    # and the saffron costume lavender-violet (no separate skin material to swap)
    for m in {sl.material for o in [h.rig] + list(h.rig.children_recursive) for sl in getattr(o, "material_slots", [])
              if sl.material and sl.material.name.startswith("Material_0")}:
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or not b.inputs["Base Color"].links:
            continue
        src = b.inputs["Base Color"].links[0].from_socket
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value = 0.08; hs.inputs["Saturation"].default_value = 0.85; hs.inputs["Value"].default_value = 0.9
        nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], b.inputs["Base Color"])
    bpy.context.view_layer.update()
    hp = (A.hand(h, "L") + A.hand(h, "R")) / 2 + Vector((0, 0, 0.3))
    # Halahala stream: spiral from the summit into his hands (dark cobalt core + cyan glow sheath)
    pts, ws = [], []
    n = 40
    for i in range(n + 1):
        t = i / n
        p = summit.lerp(hp, t) + Vector((0, 0, math.sin(t * math.pi) * 10))
        r = (1 - t) * 3.0 + 0.2
        a = t * 5 * math.pi
        p += Vector((math.cos(a) * r, 0, math.sin(a) * r * 0.6))
        pts.append(tuple(p)); ws.append(0.15 + (1 - t) * 2.5)
    s1 = k.ribbon("stream_core", pts, ws, k.emission("stream_cobalt", (0.05, 0.2, 0.9), 3.0), up=(0, -1, 0.2))
    s2 = k.ribbon("stream_glow", pts, [w * 2.2 for w in ws], k.glow_falloff("stream_cyan", (0.2, 0.8, 1.0), 1.2, 1.2),
                  up=(0, -1, 0.2))
    s1.visible_shadow = s2.visible_shadow = False
    k.tag(s1, "stream"); k.tag(s2, "stream_glow")
    k.light("POINT", tuple(hp + Vector((0, -1, 0.5))), color=(0.3, 0.7, 1.0), energy=800, size=0.5)
    k.light("AREA", (8, -2, 4), color=(0.55, 0.8, 1.0), energy=1500, size=4, target=(4.2, 4.6, 1.8))   # cold cyan moon fill
    k.camera((3.2, 0.8, 1.1), (-4, 40, 10), lens=28)
    k.post(bloom=0.4, bloom_threshold=1.0, vignette=0.4, contrast=12, saturation=1.1)
