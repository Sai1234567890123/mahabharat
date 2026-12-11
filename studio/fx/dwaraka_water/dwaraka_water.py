"""Dwaraka sinking: the sea swallows the city (Mausala Parva). Headless Blender 5.3 (bpy) water FX test.

    python3 dwaraka_water.py <out_dir> [--frames N] [--res WxH] [--samples S] [--keys 1,40,...]
                             [--blend PATH] [--no-render] [--preview] [--preview-res 480x270] [--preview-step 2]

Builds a coastal stretch of Dwaraka (the existing world/cities/build_city.py `dwaraka()` builder, imported read-only),
replaces its flat sea with
  * SM_Ocean       a camera-frustum grid with an Ocean modifier (storm chop, foam written to the corner colour
                   attribute "foam") followed by the geometry-nodes group DW_Surge: rising sea level, a bore and
                   a breaking surge crest that rolls in from the west and slams the fort walls, wall-impact spray
                   and crest mist (instanced spheres), and the attributes surge_foam / surge_crest / depth,
  * SM_FloodWater  a disc inside the fort ring (DW_Flood) that rises through the streets after the wall is
                   overtopped, with a spill bump travelling with the surge and churned foam,
  * M_DW_Water     foam / whitewater shader (Principled with transmission, depth-tinted colour, foam from the
                   ocean foam attribute + surge foam + Cycles pointiness (crest curvature), noise-broken streaks),
  * M_DW_Spray     soft whitewater spray / mist,
  * a storm sky with a low gold sun break (bible key #FFC27A, cool shadow #3E5A86).
All surge timing lives in TIMELINE below (frames at 24 fps for --frames 240; other lengths are rescaled).
Renders key frames with Cycles CPU (2 threads), writes dwaraka_water_contact_sheet.jpg (4x3) and optionally
dwaraka_water_preview.mp4.
"""
import argparse
import math
import os
import subprocess
import sys
import time

import bpy  # noqa: F401  (must come before worldlib, which imports bmesh)
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "world", "cities"))

# ----------------------------------------------------------------------------------------------- parameters
FORT_C = Vector((0.0, 520.0, 0.0))   # Dwaraka island / fort centre (from build_city.dwaraka)
FORT_R = 300.0                       # fort ring radius
WALL_H = 18.0                        # wall height (merlons to ~19.6 m)

CAM_LOC = (-110.0, 330.0, 50.0)     # on a tower inside the fort, looking west over the wall to the open sea
CAM_TARGET = (-900.0, 640.0, -55.0)
CAM_LENS = 24.0

SUN_ELEV, SUN_AZIM = 6.5, -88.0       # degrees; azimuth from +Y (north) toward +X (east)
SUN_RGB = (1.0, 0.76, 0.48)          # #FFC27A
SKY_GLOW_RGB = (1.0, 0.42, 0.10)      # saturated gold for the cloud break
SHADOW_RGB = (0.24, 0.35, 0.53)      # #3E5A86

# Timeline for a 240-frame (10 s) shot; keys are (frame, value). Rescaled for other --frames.
TIMELINE = {
    # sea level outside the walls (m above the old shore line)
    "Sea Level": [(1, 0.0), (100, 3.0), (150, 8.0), (240, 26.0)],
    # surge front position along the travel direction (+X, from the open sea in the west) in metres
    "Front": [(1, -1700.0), (20, -1500.0), (140, -300.0), (240, 700.0)],
    # bore = the raised water body behind the front (stays behind it)
    "Bore Height": [(1, 0.0), (40, 5.0), (120, 15.0), (158, 17.0), (185, 8.0), (240, 4.0)],
    # crest = the breaking hump riding on the front
    "Crest Height": [(1, 0.0), (40, 8.0), (110, 26.0), (140, 34.0), (175, 15.0), (240, 5.0)],
    "Lean": [(1, 0.0), (90, 8.0), (140, 14.0), (200, 5.0)],
    # flood water inside the walls (absolute Z; the island ground is ~5 m, walls 18 m, palaces 14-36 m)
    "Flood Level": [(1, -2.0), (138, 2.0), (150, 9.0), (165, 19.0), (200, 25.0), (240, 31.0)],
    # wave of spilled water travelling through the streets after overtopping
    "Spill": [(1, 0.0), (138, 0.0), (150, 9.0), (190, 5.0), (240, 2.0)],
    "Debris Density": [(1, 0.0), (140, 0.0), (165, 0.0005), (240, 0.0011)],
    "Spray Density": [(1, 0.02), (60, 0.04), (130, 0.08), (150, 0.12), (200, 0.05), (240, 0.03)],
}
DEFAULT_KEYS_240 = [1, 50, 80, 100, 115, 128, 138, 148, 162, 185, 212, 240]


def parse():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--res", default="960x540")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--keys", default="", help="comma list of frames to render (default: 12 across the surge)")
    ap.add_argument("--blend", default="/home/user/work/dwaraka_water/dwaraka_water.blend")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--preview", action="store_true", help="also render a low-res MP4 preview")
    ap.add_argument("--preview-res", default="480x270")
    ap.add_argument("--preview-step", type=int, default=2)
    ap.add_argument("--preview-samples", type=int, default=8)
    ap.add_argument("--preview-range", default="", help="A-B: only render preview frames in this range (chunked runs; "
                    "frames already in the work folder are skipped, the MP4 is written once all exist)")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--sheet-only", action="store_true",
                    help="only (re)build the contact sheet / MP4 from frames already in the work folder")
    ap.add_argument("--volume-mist", action="store_true",
                    help="true volumetric mist puffs (much nicer, ~10x slower on CPU; use on a GPU box)")
    ap.add_argument("--grid", default="760x620", help="ocean grid columns x rows")
    return ap.parse_args(sys.argv[1:])


# ----------------------------------------------------------------------------------------------- node helper
class NB:
    """Tiny node-building helper: values or sockets accepted everywhere."""

    def __init__(self, tree):
        self.t = tree
        self.N, self.L = tree.nodes, tree.links

    def node(self, typ, **props):
        n = self.N.new(typ)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, src, dst):
        self.L.new(src, dst)

    def set(self, sock, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        if c is not None:
            self.set(n.inputs[2], c)
        return n.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def div(self, a, b): return self.math("DIVIDE", a, b)
    def mx(self, a, b): return self.math("MAXIMUM", a, b)
    def mn(self, a, b): return self.math("MINIMUM", a, b)

    def vmath(self, op, a, b=None, out=0):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        return n.outputs[out]

    def maprange(self, v, a, b, c=0.0, d=1.0, interp="SMOOTHSTEP", clamp=True):
        n = self.node("ShaderNodeMapRange", interpolation_type=interp, clamp=clamp)
        self.set(n.inputs["Value"], v)
        self.set(n.inputs["From Min"], a)
        self.set(n.inputs["From Max"], b)
        self.set(n.inputs["To Min"], c)
        self.set(n.inputs["To Max"], d)
        return n.outputs["Result"]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.set(n.inputs[0], v)
        return n.outputs

    def comb(self, x=0.0, y=0.0, z=0.0):
        n = self.node("ShaderNodeCombineXYZ")
        self.set(n.inputs[0], x)
        self.set(n.inputs[1], y)
        self.set(n.inputs[2], z)
        return n.outputs[0]

    def noise(self, vec, scale, w=None, detail=4.0, rough=0.55, dims="3D", out="Fac", distortion=0.0):
        n = self.node("ShaderNodeTexNoise", noise_dimensions=dims)
        self.set(n.inputs["Vector"], vec)
        if w is not None:
            self.set(n.inputs["W"], w)
        self.set(n.inputs["Scale"], scale)
        self.set(n.inputs["Detail"], detail)
        self.set(n.inputs["Roughness"], rough)
        self.set(n.inputs["Distortion"], distortion)
        return n.outputs[out]

    def mix(self, f, a, b):  # float lerp
        return self.add(a, self.mul(f, self.sub(b, a)))


def gn_group(name, inputs):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nm, typ, dv in inputs:
        s = ng.interface.new_socket(nm, in_out="INPUT", socket_type=typ)
        s.default_value = dv
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nb = NB(ng)
    gi = nb.node("NodeGroupInput")
    go = nb.node("NodeGroupOutput")
    return ng, nb, gi, go


SURGE_INPUTS = [
    ("Sea Level", "NodeSocketFloat", 0.0),
    ("Front", "NodeSocketFloat", -1500.0),
    ("Bore Height", "NodeSocketFloat", 10.0),
    ("Crest Height", "NodeSocketFloat", 16.0),
    ("Front Width", "NodeSocketFloat", 85.0),
    ("Lean", "NodeSocketFloat", 8.0),
    ("Direction", "NodeSocketVector", (1.0, 0.0, 0.0)),
    ("Fort Center", "NodeSocketVector", tuple(FORT_C)),
    ("Fort Radius", "NodeSocketFloat", FORT_R),
    ("Breakup", "NodeSocketFloat", 0.35),
    ("Time", "NodeSocketFloat", 0.0),
    ("Spray Density", "NodeSocketFloat", 0.08),
    ("Spray Height", "NodeSocketFloat", 38.0),
    ("Flood Level", "NodeSocketFloat", -2.0),
    ("Spray Material", "NodeSocketMaterial", None),
    ("Mist Material", "NodeSocketMaterial", None),
]


def ground_z(nb, pos_xy_dist):
    """Analytic Dwaraka island height (build_city isl()): max(-6, 5*(1-(d/360)^6))."""
    q = nb.math("POWER", nb.div(pos_xy_dist, FORT_R + 60.0), 6.0)
    return nb.mx(-6.0, nb.mul(5.0, nb.sub(1.0, q)))


PROX = {"col": None}   # collection of drowning city geometry (walls, palaces, towers) for contact foam


def contact_foam(nb, geo, scale_m=6.0):
    """Distance from each water vertex to the city geometry -> 1 at contact, 0 beyond scale_m (foam ring where
    the water slaps against walls and buildings). Returns a float socket, or 0.0 if no collection."""
    if PROX["col"] is None or PROX.get("off"):
        return 0.0
    ci = nb.node("GeometryNodeCollectionInfo", transform_space="RELATIVE")
    ci.inputs["Collection"].default_value = PROX["col"]
    real = nb.node("GeometryNodeRealizeInstances")
    nb.link(ci.outputs[0], real.inputs[0])
    px = nb.node("GeometryNodeProximity", target_element="FACES")
    nb.link(real.outputs[0], px.inputs["Geometry"])
    nb.link(nb.node("GeometryNodeInputPosition").outputs[0], px.inputs["Sample Position"])
    return nb.maprange(px.outputs["Distance"], scale_m, 0.3, 0.0, 1.0)


def build_surge_group():
    ng, nb, gi, go = gn_group("DW_Surge", SURGE_INPUTS)
    I = gi.outputs
    pos = nb.node("GeometryNodeInputPosition").outputs[0]
    px, py, pz = nb.sep(pos)
    flat = nb.comb(px, py, 0.0)
    dirn = nb.vmath("NORMALIZE", I["Direction"])
    perp = nb.vmath("CROSS_PRODUCT", nb.comb(0, 0, 1), dirn)
    d = nb.vmath("DOT_PRODUCT", flat, dirn, out=1)
    along = nb.vmath("DOT_PRODUCT", flat, perp, out=1)
    s = nb.sub(d, I["Front"])                     # >0: still ahead of the front, <0: already passed
    fw = I["Front Width"]
    # breakup noise along the crest line (1D-ish: along + time)
    nvec = nb.comb(nb.mul(along, 0.004), nb.mul(I["Time"], 0.15), 0.0)
    brk = nb.noise(nvec, 1.0, detail=3.0)
    brk = nb.add(1.0, nb.mul(I["Breakup"], nb.mul(nb.sub(brk, 0.5), 2.4)))
    # bore: 1 behind the front, falls to 0 over one front width ahead of it
    bore01 = nb.maprange(s, fw, nb.mul(fw, -0.3), 0.0, 1.0)
    bore = nb.mul(nb.mul(I["Bore Height"], bore01), nb.add(0.85, nb.mul(0.15, brk)))
    # crest: asymmetric hump just behind the front: steep face ahead, long back slope
    sc = nb.add(s, nb.mul(fw, 0.25))
    w_face = nb.mul(fw, 0.45)
    w_back = nb.mul(fw, 1.6)
    ww = nb.node("ShaderNodeMix", data_type="FLOAT")
    nb.set(ww.inputs[0], nb.math("GREATER_THAN", sc, 0.0))
    nb.set(ww.inputs[2], w_back)
    nb.set(ww.inputs[3], w_face)
    u = nb.div(sc, ww.outputs[0])
    crest01 = nb.math("EXPONENT", nb.mul(-1.0, nb.mul(u, u)))
    crest = nb.mul(nb.mul(I["Crest Height"], crest01), brk)
    # overhang: the top of the crest is pushed forward (lip); grows with crest^2
    lip = nb.mul(I["Lean"], nb.mul(crest01, crest01))
    lipv = nb.vmath("SCALE", dirn, None)
    lipv.node.inputs["Scale"].default_value = 0.0
    nb.link(nb.mul(lip, brk), lipv.node.inputs["Scale"])
    # inside-the-walls mask: interior is handed over to SM_FloodWater (pushed below the island ground)
    rdist = nb.vmath("DISTANCE", flat, nb.comb(nb.sep(I["Fort Center"])[0], nb.sep(I["Fort Center"])[1], 0.0), out=1)
    inside = nb.maprange(rdist, nb.sub(I["Fort Radius"], 1.0), nb.sub(I["Fort Radius"], 4.0), 0.0, 1.0, "LINEAR")
    chop = pz                                      # ocean modifier displacement (base grid is at z=0)
    z_out = nb.add(nb.add(I["Sea Level"], chop), nb.add(bore, crest))
    # inside the ring the ocean is kept just under the flood surface (no curtain at the wall once it is drowned)
    # ... except the breaking crest, which rolls on over the wall and through the streets as a wall of whitewater
    # (only the front ~50 m of it: behind that the flood surface takes over)
    roll = nb.maprange(s, nb.mul(fw, -0.6), nb.mul(fw, -0.1), 0.0, 1.0)
    z_in = nb.mn(z_out, nb.add(nb.sub(I["Flood Level"], 0.6), nb.mul(nb.mul(crest, 0.8), roll)))
    z = nb.mix(inside, z_out, z_in)
    lipm = nb.vmath("SCALE", lipv)
    nb.link(nb.sub(1.0, inside), lipm.node.inputs["Scale"])
    off = nb.vmath("ADD", lipm, nb.comb(0.0, 0.0, nb.sub(z, pz)))
    setp = nb.node("GeometryNodeSetPosition")
    nb.link(gi.outputs["Geometry"], setp.inputs["Geometry"])
    nb.link(off, setp.inputs["Offset"])
    geo = setp.outputs[0]

    # attributes for the shader
    stream = nb.noise(nb.comb(nb.mul(d, 0.02), nb.mul(along, 0.004), nb.mul(I["Time"], 0.2)), 3.0, detail=5.0)
    churn = nb.mul(bore01, nb.mul(nb.maprange(s, nb.mul(fw, -6.0), 0.0, 0.25, 1.0), stream))
    foam = nb.math("MAXIMUM", nb.mul(nb.math("POWER", crest01, 1.4), nb.math("MINIMUM", brk, 1.0)), churn, clamp=True)
    foam = nb.mul(foam, nb.sub(1.0, nb.mul(inside, 0.65)))     # behind the front inside the walls: flood foam rules
    foam = nb.math("MAXIMUM", foam, nb.mul(nb.mul(inside, nb.maprange(crest01, 0.55, 0.95, 0.0, 1.0)),
                                           nb.maprange(stream, 0.42, 0.62, 0.0, 1.0)), clamp=True)
    # cascade: water pouring over the fort ring is all whitewater
    ring = nb.maprange(nb.math("ABSOLUTE", nb.sub(rdist, I["Fort Radius"])), 14.0, 2.0, 0.0, 1.0)
    foam = nb.math("MAXIMUM", foam, nb.mul(ring, nb.math("GREATER_THAN", I["Flood Level"], 4.0)), clamp=True)
    cf = contact_foam(nb, geo, 14.0)
    foam = nb.math("MAXIMUM", foam, nb.mul(cf, nb.maprange(stream, 0.3, 0.6, 0.3, 1.0)), clamp=True)
    for nm, val in (("surge_foam", foam), ("surge_crest", crest01),
                    ("depth", nb.sub(z, ground_z(nb, nb.vmath("DISTANCE", flat, nb.comb(0.0, FORT_C.y, 0.0), out=1))))):
        st = nb.node("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT")
        nb.link(geo, st.inputs["Geometry"])
        st.inputs["Name"].default_value = nm
        nb.link(val, st.inputs["Value"])
        geo = st.outputs[0]

    # ---- spray: (a) crest mist along the breaking lip, (b) big burst where the front meets the fort wall
    crest_on = nb.mul(crest01, nb.math("GREATER_THAN", I["Crest Height"], 2.0))
    wall_band = nb.maprange(nb.math("ABSOLUTE", nb.sub(rdist, nb.add(I["Fort Radius"], 6.0))), 22.0, 4.0, 0.0, 1.0)
    hit = nb.math("EXPONENT", nb.mul(-1.0, nb.math("POWER", nb.div(s, 45.0), 2.0)))
    wall_hit = nb.mul(nb.mul(wall_band, hit), nb.math("GREATER_THAN", I["Crest Height"], 6.0))
    sprays = []
    crest_top = nb.math("POWER", crest_on, 3.0)
    crest_peak = nb.math("POWER", crest_on, 8.0)
    for label, dens_field, seed, rmin, rmax, hmul, spread, mat in (
            # fine droplets off the breaking lip
            ("drops", nb.mul(crest_peak, nb.mul(I["Spray Density"], 0.2)), 3, 0.10, 0.30, 0.5, 4.0, "Spray Material"),
            # big soft mist puffs riding the crest
            ("mist", nb.mul(crest_top, nb.mul(I["Spray Density"], 0.07)), 5, 10.0, 22.0, 0.3, 10.0, "Mist Material"),
            # wall impact: a tall burst of droplets and mist where the front meets the fort ring
            ("wall_drops", nb.mul(wall_hit, nb.mul(I["Spray Density"], 0.45)), 7, 0.08, 0.25, 1.7, 14.0, "Spray Material"),
            ("wall_mist", nb.mul(wall_hit, nb.mul(I["Spray Density"], 0.2)), 9, 12.0, 28.0, 1.0, 24.0, "Mist Material")):
        dist = nb.node("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM")
        nb.link(geo, dist.inputs["Mesh"])
        nb.link(dens_field, dist.inputs["Density"])
        dist.inputs["Seed"].default_value = seed
        pts = dist.outputs["Points"]
        # random upward offsets: height ~ random^2 * Spray Height * crest, forward throw with the surge
        rid = nb.node("GeometryNodeInputID").outputs[0]
        r1 = nb.node("FunctionNodeRandomValue", data_type="FLOAT")
        nb.link(rid, r1.inputs["ID"]); r1.inputs["Seed"].default_value = seed * 3 + 1
        r2 = nb.node("FunctionNodeRandomValue", data_type="FLOAT_VECTOR")
        r2.inputs["Min"].default_value = (-1, -1, -0.2); r2.inputs["Max"].default_value = (1, 1, 0.2)
        nb.link(rid, r2.inputs["ID"]); r2.inputs["Seed"].default_value = seed * 5 + 2
        h = nb.mul(nb.mul(nb.math("POWER", r1.outputs[0], 1.7), I["Spray Height"]), hmul)
        tw = nb.node("ShaderNodeMath", operation="MULTIPLY")
        nb.set(tw.inputs[0], h); tw.inputs[1].default_value = 0.6
        fwd = nb.vmath("SCALE", dirn); nb.link(tw.outputs[0], fwd.node.inputs["Scale"])
        jit = nb.vmath("SCALE", r2.outputs[0]); fwd.node.inputs["Scale"].default_value = 0.0
        jit.node.inputs["Scale"].default_value = spread
        offv = nb.vmath("ADD", nb.vmath("ADD", fwd, jit), nb.comb(0.0, 0.0, h))
        sp = nb.node("GeometryNodeSetPosition")
        nb.link(pts, sp.inputs["Geometry"]); nb.link(offv, sp.inputs["Offset"])
        ico = nb.node("GeometryNodeMeshIcoSphere")
        ico.inputs["Radius"].default_value = 1.0
        ico.inputs["Subdivisions"].default_value = 2
        sm = nb.node("GeometryNodeSetShadeSmooth")
        nb.link(ico.outputs[0], sm.inputs[0])
        inst = nb.node("GeometryNodeInstanceOnPoints")
        nb.link(sp.outputs[0], inst.inputs["Points"])
        nb.link(sm.outputs[0], inst.inputs["Instance"])
        r3 = nb.node("FunctionNodeRandomValue", data_type="FLOAT")
        r3.inputs["Min"].default_value = rmin; r3.inputs["Max"].default_value = rmax
        nb.link(rid, r3.inputs["ID"]); r3.inputs["Seed"].default_value = seed * 7 + 3
        # higher droplets are smaller and thinner
        scl = nb.mul(r3.outputs[0], nb.maprange(r1.outputs[0], 0.0, 1.0, 1.0, 0.55, "LINEAR"))
        nb.link(nb.comb(scl, scl, nb.mul(scl, 2.6 if "drops" in label else 0.8)), inst.inputs["Scale"])
        smat = nb.node("GeometryNodeSetMaterial")
        nb.link(inst.outputs[0], smat.inputs["Geometry"])
        nb.link(gi.outputs[mat], smat.inputs["Material"])
        sprays.append(smat.outputs[0])
    join = nb.node("GeometryNodeJoinGeometry")
    for g in [geo] + sprays:
        nb.link(g, join.inputs[0])
    nb.link(join.outputs[0], go.inputs["Geometry"])
    return ng


FLOOD_INPUTS = [
    ("Flood Level", "NodeSocketFloat", 8.0),
    ("Spill", "NodeSocketFloat", 6.0),
    ("Front", "NodeSocketFloat", 0.0),
    ("Direction", "NodeSocketVector", (1.0, 0.0, 0.0)),
    ("Time", "NodeSocketFloat", 0.0),
    ("Ripple", "NodeSocketFloat", 1.6),
    ("Debris Density", "NodeSocketFloat", 0.0008),
    ("Debris Material", "NodeSocketMaterial", None),
]


def build_flood_group():
    ng, nb, gi, go = gn_group("DW_Flood", FLOOD_INPUTS)
    I = gi.outputs
    pos = nb.node("GeometryNodeInputPosition").outputs[0]
    px, py, pz = nb.sep(pos)
    flat = nb.comb(px, py, 0.0)
    dirn = nb.vmath("NORMALIZE", I["Direction"])
    d = nb.vmath("DOT_PRODUCT", flat, dirn, out=1)
    s = nb.sub(d, I["Front"])
    # spill: a broad hump that travels with the surge through the streets, long tail behind
    w = nb.node("ShaderNodeMix", data_type="FLOAT")
    nb.set(w.inputs[0], nb.math("GREATER_THAN", s, 0.0))
    w.inputs[2].default_value = 220.0
    w.inputs[3].default_value = 45.0
    u = nb.div(s, w.outputs[0])
    hump = nb.math("EXPONENT", nb.mul(-1.0, nb.mul(u, u)))
    t = I["Time"]
    rip = nb.noise(nb.comb(nb.mul(px, 0.05), nb.mul(py, 0.05), nb.mul(t, 0.35)), 1.0, detail=6.0, rough=0.6)
    rip2 = nb.noise(nb.comb(nb.mul(px, 0.012), nb.mul(py, 0.012), nb.mul(t, 0.2)), 1.0, detail=2.0)
    z = nb.add(nb.add(I["Flood Level"], nb.mul(I["Spill"], hump)),
               nb.mul(I["Ripple"], nb.add(nb.mul(nb.sub(rip, 0.5), 2.0), nb.mul(nb.sub(rip2, 0.5), 3.0))))
    setp = nb.node("GeometryNodeSetPosition")
    nb.link(gi.outputs["Geometry"], setp.inputs["Geometry"])
    nb.link(nb.comb(px, py, z), setp.inputs["Position"])
    geo = setp.outputs[0]
    streak = nb.noise(nb.comb(nb.mul(d, 0.03), nb.mul(nb.vmath("DOT_PRODUCT", flat, nb.comb(0, 1, 0), out=1), 0.008), nb.mul(t, 0.3)),
                      2.5, detail=6.0, distortion=0.6)
    foam = nb.math("MAXIMUM", nb.mul(nb.mul(hump, 0.85), nb.maprange(streak, 0.32, 0.62, 0.1, 1.0)),
                   nb.maprange(streak, 0.45, 0.7, 0.0, 0.85), clamp=True)
    cf = contact_foam(nb, geo, 7.0)
    foam = nb.math("MAXIMUM", foam, nb.mul(cf, nb.maprange(streak, 0.2, 0.6, 0.45, 1.0)), clamp=True)
    rdist = nb.vmath("DISTANCE", flat, nb.comb(0.0, FORT_C.y, 0.0), out=1)
    for nm, val in (("surge_foam", foam), ("surge_crest", nb.mul(hump, 0.4)), ("depth", nb.sub(z, ground_z(nb, rdist)))):
        st = nb.node("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT")
        nb.link(geo, st.inputs["Geometry"])
        st.inputs["Name"].default_value = nm
        nb.link(val, st.inputs["Value"])
        geo = st.outputs[0]
    # floating debris: beams, planks and roof timbers of the broken city riding the flood
    na = nb.node("GeometryNodeInputNamedAttribute", data_type="FLOAT")
    na.inputs["Name"].default_value = "depth"
    dist = nb.node("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM")
    nb.link(geo, dist.inputs["Mesh"])
    nb.link(nb.math("GREATER_THAN", na.outputs[0], 1.2), dist.inputs["Selection"])
    nb.link(I["Debris Density"], dist.inputs["Density"])
    dist.inputs["Seed"].default_value = 11
    rid = nb.node("GeometryNodeInputID").outputs[0]
    cube = nb.node("GeometryNodeMeshCube")
    cube.inputs["Size"].default_value = (1.0, 1.0, 1.0)
    inst = nb.node("GeometryNodeInstanceOnPoints")
    nb.link(dist.outputs["Points"], inst.inputs["Points"])
    nb.link(cube.outputs["Mesh"], inst.inputs["Instance"])
    rs = nb.node("FunctionNodeRandomValue", data_type="FLOAT_VECTOR")
    rs.inputs["Min"].default_value = (2.0, 0.25, 0.18); rs.inputs["Max"].default_value = (9.0, 1.4, 0.5)
    nb.link(rid, rs.inputs["ID"]); rs.inputs["Seed"].default_value = 4
    nb.link(rs.outputs[0], inst.inputs["Scale"])
    rr = nb.node("FunctionNodeRandomValue", data_type="FLOAT_VECTOR")
    rr.inputs["Min"].default_value = (-0.25, -0.2, 0.0); rr.inputs["Max"].default_value = (0.25, 0.2, 6.28)
    nb.link(rid, rr.inputs["ID"]); rr.inputs["Seed"].default_value = 6
    e2r = nb.node("FunctionNodeEulerToRotation")
    nb.link(rr.outputs[0], e2r.inputs[0])
    nb.link(e2r.outputs[0], inst.inputs["Rotation"])
    dm = nb.node("GeometryNodeSetMaterial")
    nb.link(inst.outputs[0], dm.inputs["Geometry"])
    nb.link(I["Debris Material"], dm.inputs["Material"])
    j = nb.node("GeometryNodeJoinGeometry")
    nb.link(dm.outputs[0], j.inputs[0])
    nb.link(geo, j.inputs[0])
    nb.link(j.outputs[0], go.inputs["Geometry"])
    return ng


# ----------------------------------------------------------------------------------------------- materials
HAZE_RGB = (0.22, 0.25, 0.30)


def haze_mix(nb, shader_out, out_node, dist=2600.0, mx=0.6, strength=1.0):
    cam = nb.node("ShaderNodeCameraData")
    m1 = nb.div(cam.outputs["View Distance"], -dist)
    hz = nb.mul(nb.sub(1.0, nb.math("EXPONENT", m1)), mx)
    em = nb.node("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*HAZE_RGB, 1)
    em.inputs["Strength"].default_value = strength
    mix = nb.node("ShaderNodeMixShader")
    nb.link(hz, mix.inputs[0])
    nb.link(shader_out, mix.inputs[1])
    nb.link(em.outputs[0], mix.inputs[2])
    nb.link(mix.outputs[0], out_node.inputs["Surface"])


def water_material():
    m = bpy.data.materials.new("M_DW_Water")
    nt = m.node_tree if m.node_tree else None
    if nt is None:
        m.use_nodes = True
        nt = m.node_tree
    nt.nodes.clear()
    nb = NB(nt)
    out = nb.node("ShaderNodeOutputMaterial")
    tc = nb.node("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    # --- depth-tinted body colour
    depth = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="depth").outputs["Fac"]
    dramp = nb.node("ShaderNodeValToRGB")
    cr = dramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.20, 0.24, 0.17, 1)   # silty shallows over streets
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.012, 0.035, 0.045, 1)  # deep storm sea
    e = cr.elements.new(0.25); e.color = (0.05, 0.13, 0.12, 1)
    nb.link(nb.math("DIVIDE", depth, 30.0, clamp=True), dramp.inputs[0])
    # --- foam mask: ocean foam attr + surge foam + crest curvature (pointiness), broken by streak noise
    ofoam = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="foam").outputs["Fac"]
    sfoam = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="surge_foam").outputs["Fac"]
    crest = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="surge_crest").outputs["Fac"]
    geo = nb.node("ShaderNodeNewGeometry")
    curv = nb.maprange(geo.outputs["Pointiness"], 0.5, 0.56, 0.0, 1.0, "LINEAR")
    # streaks: noise stretched along the travel direction (+X)
    mp = nb.node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.08, 0.35, 0.35)
    nb.link(obj, mp.inputs["Vector"])
    streak = nb.noise(mp.outputs[0], 1.0, detail=8.0, rough=0.62, distortion=0.4)
    cells = nb.node("ShaderNodeTexVoronoi", feature="F1")
    cells.inputs["Scale"].default_value = 0.18
    nb.link(obj, cells.inputs["Vector"])
    lace = nb.maprange(cells.outputs["Distance"], 0.15, 0.55, 0.0, 1.0)     # foam lace: bubbles bunch at cell edges
    raw = nb.add(nb.add(nb.mul(ofoam, 0.8), nb.mul(sfoam, 1.25)), nb.mul(curv, 0.15))
    broken = nb.mul(raw, nb.add(0.5, nb.add(nb.mul(streak, 0.65), nb.mul(lace, 0.25))))
    fmask = nb.maprange(broken, 0.42, 0.9, 0.0, 1.0)
    # --- water BSDF
    w = nb.node("ShaderNodeBsdfPrincipled")
    nb.link(dramp.outputs[0], w.inputs["Base Color"])
    w.inputs["Roughness"].default_value = 0.06
    w.inputs["IOR"].default_value = 1.333
    w.inputs["Transmission Weight"].default_value = 0.0
    nb.link(nb.maprange(depth, 2.0, 14.0, 0.75, 0.25, "LINEAR"), w.inputs["Transmission Weight"])
    # crests catch the low sun through their thin lip: subsurface green-teal glow
    w.inputs["Subsurface Weight"].default_value = 0.0
    nb.link(nb.mul(crest, 0.6), w.inputs["Subsurface Weight"])
    w.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.8)
    w.inputs["Subsurface Scale"].default_value = 2.0
    # fine wind ripples as bump, plus larger swell texture
    rip = nb.noise(nb.vmath("SCALE", obj), 1.0, detail=10.0, rough=0.6)
    rip.node.inputs["Scale"].default_value = 1.0
    sc_node = rip.node.inputs["Vector"].links[0].from_node
    sc_node.inputs["Scale"].default_value = 0.9
    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.4
    nb.link(rip, bump.inputs["Height"])
    nb.link(bump.outputs[0], w.inputs["Normal"])
    # --- foam BSDF (aerated white water, slightly warm from the sun, rough)
    f = nb.node("ShaderNodeBsdfPrincipled")
    fcol = nb.node("ShaderNodeMix", data_type="RGBA")
    nb.link(streak, fcol.inputs[0])
    fcol.inputs[6].default_value = (0.62, 0.68, 0.68, 1)
    fcol.inputs[7].default_value = (0.92, 0.92, 0.88, 1)
    nb.link(fcol.outputs[2], f.inputs["Base Color"])
    f.inputs["Roughness"].default_value = 0.55
    f.inputs["Subsurface Weight"].default_value = 0.35
    f.inputs["Subsurface Radius"].default_value = (0.6, 0.7, 0.7)
    f.inputs["Subsurface Scale"].default_value = 0.3
    fb = nb.node("ShaderNodeBump")
    fb.inputs["Strength"].default_value = 0.6
    nb.link(cells.outputs["Distance"], fb.inputs["Height"])
    nb.link(fb.outputs[0], f.inputs["Normal"])
    # aerated whitewater scatters light through itself: backlit foam glows warm instead of going grey
    ftr = nb.node("ShaderNodeBsdfTranslucent")
    ftr.inputs["Color"].default_value = (0.95, 0.82, 0.62, 1)
    fem = nb.node("ShaderNodeEmission")
    fem.inputs["Color"].default_value = (0.78, 0.76, 0.72, 1)
    fem.inputs["Strength"].default_value = 0.07
    fmix = nb.node("ShaderNodeMixShader")
    fmix.inputs[0].default_value = 0.3
    nb.link(f.outputs[0], fmix.inputs[1]); nb.link(ftr.outputs[0], fmix.inputs[2])
    fadd = nb.node("ShaderNodeAddShader")
    nb.link(fmix.outputs[0], fadd.inputs[0]); nb.link(fem.outputs[0], fadd.inputs[1])
    mixf = nb.node("ShaderNodeMixShader")
    nb.link(fmask, mixf.inputs[0])
    nb.link(w.outputs[0], mixf.inputs[1])
    nb.link(fadd.outputs[0], mixf.inputs[2])
    haze_mix(nb, mixf.outputs[0], out)
    return m


def spray_material(name="M_DW_Spray", opacity=0.6, softness=0.5, glow=0.35, glow_rgb=(0.70, 0.71, 0.70)):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    nb = NB(nt)
    out = nb.node("ShaderNodeOutputMaterial")
    lw = nb.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = softness
    facing = nb.math("POWER", nb.sub(1.0, lw.outputs["Facing"]), 1.0 + 3.0 * softness)          # soft edges
    tc = nb.node("ShaderNodeTexCoord")
    n = nb.noise(tc.outputs["Object"], 1.6, detail=6.0, rough=0.7)
    alpha = nb.mul(nb.mul(facing, nb.maprange(n, 0.35, 0.7, 0.1, 1.0)), opacity)
    p = nb.node("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.95, 0.95, 0.93, 1)
    p.inputs["Roughness"].default_value = 0.5
    tr = nb.node("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (1.0, 0.9, 0.74, 1)
    body = nb.node("ShaderNodeMixShader")
    body.inputs[0].default_value = 0.55
    nb.link(p.outputs[0], body.inputs[1]); nb.link(tr.outputs[0], body.inputs[2])
    # multiple scattering inside a cloud of droplets never goes dark: self-light, painted flat like a brush mass
    em = nb.node("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*glow_rgb, 1)
    em.inputs["Strength"].default_value = glow
    lit = nb.node("ShaderNodeAddShader")
    nb.link(body.outputs[0], lit.inputs[0]); nb.link(em.outputs[0], lit.inputs[1])
    tp = nb.node("ShaderNodeBsdfTransparent")
    mx = nb.node("ShaderNodeMixShader")
    nb.link(alpha, mx.inputs[0])
    nb.link(tp.outputs[0], mx.inputs[1]); nb.link(lit.outputs[0], mx.inputs[2])
    haze_mix(nb, mx.outputs[0], out)
    return m


def mist_volume_material(name="M_DW_Mist", density=0.09):
    """Whitewater mist: a soft volume inside each instanced sphere (radial falloff x billowing noise), lit by the
    gold sun with strong forward scattering so the spray glows where it is backlit."""
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    nb = NB(nt)
    out = nb.node("ShaderNodeOutputMaterial")
    tc = nb.node("ShaderNodeTexCoord")
    ob = tc.outputs["Object"]
    r = nb.vmath("LENGTH", ob, out=1)
    fall = nb.math("POWER", nb.maprange(r, 0.92, 0.1, 0.0, 1.0, "LINEAR"), 1.6)
    n = nb.noise(nb.vmath("SCALE", ob), 1.0, detail=5.0, rough=0.62, distortion=0.3)
    n.node.inputs["Vector"].links[0].from_node.inputs["Scale"].default_value = 1.7
    dens = nb.mul(nb.mul(fall, nb.maprange(n, 0.38, 0.72, 0.0, 1.0)), density)
    v = nb.node("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (0.92, 0.93, 0.92, 1)
    v.inputs["Anisotropy"].default_value = 0.45
    nb.link(dens, v.inputs["Density"])
    nb.link(v.outputs[0], out.inputs["Volume"])
    return m


def seabed_material():
    m = bpy.data.materials.new("M_DW_Seabed")
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.05, 0.07, 0.06, 1)
    p.inputs["Roughness"].default_value = 1.0
    return m


def storm_world():
    w = bpy.data.worlds.new("DW_StormSky")
    bpy.context.scene.world = w
    if not w.node_tree:
        w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    nb = NB(nt)
    out = nb.node("ShaderNodeOutputWorld")
    bg = nb.node("ShaderNodeBackground")
    tc = nb.node("ShaderNodeTexCoord")
    nrm = nb.vmath("NORMALIZE", tc.outputs["Generated"])
    x, y, z = nb.sep(nrm)
    up = nb.mx(z, 0.0)
    el, az = math.radians(SUN_ELEV), math.radians(SUN_AZIM)
    spos = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sd = nb.mx(nb.vmath("DOT_PRODUCT", nrm, tuple(spos), out=1), 0.0)
    # gradient: warm gold horizon break -> slate -> near-black zenith
    g = nb.node("ShaderNodeValToRGB")
    cr = g.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.20, 0.215, 0.25, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.018, 0.022, 0.034, 1)
    e = cr.elements.new(0.12); e.color = (0.13, 0.145, 0.18, 1)
    e = cr.elements.new(0.4); e.color = (0.05, 0.06, 0.08, 1)
    nb.link(nb.math("POWER", up, 0.6), g.inputs[0])
    # storm clouds: two noise layers on the view direction, stretched horizontally (painted, broad shapes)
    mp = nb.node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 3.2)
    nb.link(nrm, mp.inputs["Vector"])
    c1 = nb.noise(mp.outputs[0], 2.2, detail=6.0, rough=0.55, distortion=0.25)
    c2 = nb.noise(mp.outputs[0], 7.0, detail=3.0, rough=0.5)
    cl = nb.maprange(nb.add(nb.mul(c1, 0.8), nb.mul(c2, 0.2)), 0.42, 0.62, 0.0, 1.0)
    dark = nb.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    nb.link(cl, dark.inputs[0])
    nb.link(g.outputs[0], dark.inputs[6])
    dark.inputs[7].default_value = (0.30, 0.36, 0.48, 1)
    # gold sun break: glow through a gap in the cloud
    glow = nb.add(nb.add(nb.mul(nb.math("POWER", sd, 80.0), 5.0), nb.mul(nb.math("POWER", sd, 14.0), 0.32)),
                  nb.mul(nb.math("POWER", sd, 4.0), nb.mul(0.12, nb.maprange(z, 0.2, 0.0, 0.1, 1.0))))
    gap = nb.sub(1.0, nb.mul(cl, 0.95))
    gl = nb.mul(glow, gap)
    add = nb.node("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
    nb.link(nb.math("MINIMUM", nb.mul(gl, 1.8), 1.0), add.inputs[0])
    nb.link(dark.outputs[2], add.inputs[6])
    gc = nb.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    gc.inputs[0].default_value = 1.0
    gl2 = nb.add(gl, 0.22)
    nb.link(nb.comb(gl2, gl2, gl2), gc.inputs[6])
    gc.inputs[7].default_value = (*SKY_GLOW_RGB, 1)
    nb.link(gc.outputs[2], add.inputs[7])
    # below the horizon: dark sea colour (only seen through gaps)
    below = nb.math("LESS_THAN", z, -0.01)
    gm = nb.node("ShaderNodeMix", data_type="RGBA")
    nb.link(below, gm.inputs[0])
    nb.link(add.outputs[2], gm.inputs[6])
    gm.inputs[7].default_value = (0.03, 0.05, 0.06, 1)
    nb.link(gm.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    nb.link(bg.outputs[0], out.inputs["Surface"])
    # sun lamp (gold key) + cool sky fill comes from the world
    sun = bpy.data.lights.new("DW_Sun", "SUN")
    sun.energy = 4.0
    sun.color = SUN_RGB
    sun.angle = math.radians(2.0)
    so = bpy.data.objects.new("DW_Sun", sun)
    so.rotation_euler = (-spos).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(so)
    # cool blue bounce from the opposite side (bible shadow #3E5A86)
    fill = bpy.data.lights.new("DW_Fill", "SUN")
    fill.energy = 0.6
    fill.color = SHADOW_RGB
    fill.angle = math.radians(30)
    fo = bpy.data.objects.new("DW_Fill", fill)
    fo.rotation_euler = Vector((-spos.x, -spos.y, -0.8)).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(fo)


def restyle_city():
    """Storm haze and slightly darker, wetter stone for the existing city materials (runtime only)."""
    for m in bpy.data.materials:
        if not m.name.startswith("MAT_") or not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Color"].default_value = (*HAZE_RGB, 1)
                n.inputs["Strength"].default_value = 1.0
            if n.type == "MATH" and n.operation == "DIVIDE" and n.inputs[1].default_value < 0:
                n.inputs[1].default_value = -2200.0
            if n.type == "MATH" and n.operation == "MULTIPLY" and abs(n.inputs[1].default_value - 0.55) < 1e-3:
                n.inputs[1].default_value = 0.75


# ----------------------------------------------------------------------------------------------- geometry
def frustum_grid(name, nx, ny, near=-150.0, far_d=7000.0):
    """Ocean grid shaped like the camera frustum (on the ground plane): fine near the camera, coarse toward
    the horizon. Rows run along the camera's forward direction, columns across it."""
    import numpy as np
    f = Vector((CAM_TARGET[0] - CAM_LOC[0], CAM_TARGET[1] - CAM_LOC[1], 0.0)).normalized()
    r = Vector((f.y, -f.x, 0.0))
    v = np.linspace(0.0, 1.0, ny)
    ds = near + (far_d - near) * (0.28 * v + 0.72 * v ** 3)
    u = np.linspace(-1.0, 1.0, nx)
    half = 700.0 + (ds - near) * 1.0
    D = np.repeat(ds[:, None], nx, axis=1)
    U = u[None, :] * half[:, None]
    X = CAM_LOC[0] + D * f.x + U * r.x
    Y = CAM_LOC[1] + D * f.y + U * r.y
    co = np.zeros((ny * nx, 3), dtype=np.float32)
    co[:, 0] = X.ravel(); co[:, 1] = Y.ravel()
    me = bpy.data.meshes.new(name)
    me.vertices.add(nx * ny)
    me.vertices.foreach_set("co", co.ravel())
    idx = np.arange(nx * ny).reshape(ny, nx)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    quads = np.stack([a, b, c, d], axis=1).ravel()
    nf = (nx - 1) * (ny - 1)
    me.loops.add(nf * 4)
    me.loops.foreach_set("vertex_index", quads.astype(np.int32))
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", (np.arange(nf) * 4).astype(np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    # UVs for the ocean modifier / shader
    uv = me.uv_layers.new(name="UVMap")
    return me


def disc_grid(name, radius, n):
    import numpy as np
    xs = np.linspace(-radius, radius, n)
    X, Y = np.meshgrid(xs, xs)
    co = np.zeros((n * n, 3), dtype=np.float32)
    co[:, 0] = X.ravel(); co[:, 1] = Y.ravel()
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * n)
    me.vertices.foreach_set("co", co.ravel())
    idx = np.arange(n * n).reshape(n, n)
    a = idx[:-1, :-1]; b = idx[:-1, 1:]; c = idx[1:, 1:]; d = idx[1:, :-1]
    cxm = (X[:-1, :-1] + X[1:, 1:]) / 2; cym = (Y[:-1, :-1] + Y[1:, 1:]) / 2
    keep = (np.hypot(cxm, cym) < radius).ravel()
    quads = np.stack([a.ravel(), b.ravel(), c.ravel(), d.ravel()], axis=1)[keep].ravel()
    nf = int(keep.sum())
    me.loops.add(nf * 4)
    me.loops.foreach_set("vertex_index", quads.astype(np.int32))
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", (np.arange(nf) * 4).astype(np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    return me


def socket_id(ng, name):
    for it in ng.interface.items_tree:
        if getattr(it, "in_out", None) == "INPUT" and it.name == name:
            return it.identifier
    raise KeyError(name)


def mod_input_path(mod, ng, name):
    """Blender 5.x: geometry-nodes modifier inputs live in mod.properties.inputs.<Socket_N>.value."""
    return f'modifiers["{mod.name}"].properties.inputs.{socket_id(ng, name)}.value'


def set_input(mod, ng, name, v):
    getattr(mod.properties.inputs, socket_id(ng, name)).value = v


def key_input(ob, mod, ng, name, keys, scale):
    path = mod_input_path(mod, ng, name)
    for f, v in keys:
        set_input(mod, ng, name, v)
        ob.keyframe_insert(data_path=path, frame=max(1, round(f * scale)))


def smooth_keys(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    try:
        curves = ad.action.fcurves
    except AttributeError:  # Blender 5 layered actions
        curves = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def time_driver(ob, mod, ng, name, fps=24.0):
    fc = ob.driver_add(mod_input_path(mod, ng, name))
    fc.driver.expression = f"frame / {fps}"


def build_scene(args):
    import build_city  # noqa: E402  (read-only import of the existing Dwaraka builder)
    t0 = time.time()
    build_city.dwaraka()
    # drop the flat sea, the foreground balcony and the original noon camera / sun
    for o in list(bpy.data.objects):
        if o.name.startswith(("sea.", "balcony.")) or o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    restyle_city()
    sc = bpy.context.scene
    N = args.frames
    scale = N / 240.0
    sc.frame_start, sc.frame_end = 1, N
    sc.render.fps = 24

    wmat, smat, mmat = water_material(), spray_material("M_DW_Spray", 0.55, 0.45, 0.55), (mist_volume_material("M_DW_Mist") if args.volume_mist
                                                                                 else spray_material("M_DW_Mist", 0.075, 1.0, 2.4, (1.0, 0.80, 0.58)))
    # clear the houses right around the camera tower so the view is open
    for o in list(bpy.data.objects):
        if o.name.startswith("palace_") and math.hypot(o.location.x - CAM_LOC[0], o.location.y - CAM_LOC[1]) < 70:
            bpy.data.objects.remove(o)
    # city geometry the water touches (contact foam); not linked to the scene, used only by Collection Info
    pc = bpy.data.collections.new("DW_Prox")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("fort_ring", "palace_", "gopuram_", "gold_shikhara_", "sea_torana")):
            pc.objects.link(o)
    PROX["col"] = pc
    dmat = bpy.data.materials.new("M_DW_Debris")
    if not dmat.node_tree:
        dmat.use_nodes = True
    pb = dmat.node_tree.nodes.get("Principled BSDF")
    pb.inputs["Base Color"].default_value = (0.20, 0.13, 0.08, 1)   # wet teak / sal timber
    pb.inputs["Roughness"].default_value = 0.35
    # seabed far below
    bed = bpy.data.meshes.new("SM_Seabed")
    bed.from_pydata([(-9000, -3000, -14), (9000, -3000, -14), (9000, 12000, -14), (-9000, 12000, -14)], [], [(0, 1, 2, 3)])
    bed.materials.append(seabed_material())
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("SM_Seabed", bed))

    # ---- ocean
    nx, ny = (int(v) for v in args.grid.split("x"))
    ome = frustum_grid("SM_Ocean", nx, ny)
    ome.materials.append(wmat)
    ocean = bpy.data.objects.new("SM_Ocean", ome)
    sc.collection.objects.link(ocean)
    om = ocean.modifiers.new("Ocean", "OCEAN")
    om.geometry_mode = "DISPLACE"
    om.resolution = 14
    om.spatial_size = 220
    om.wave_scale = 2.4
    om.wave_scale_min = 0.05
    om.choppiness = 1.35
    om.wind_velocity = 26.0
    om.wave_alignment = 0.55
    om.wave_direction = 0.0           # waves run with the surge (+X)
    om.depth = 60.0
    om.use_normals = False
    om.use_foam = True
    om.foam_layer_name = "foam"
    om.foam_coverage = 0.25
    om.random_seed = 3
    om.time = 0.0
    ocean.keyframe_insert(data_path='modifiers["Ocean"].time', frame=1)
    om.time = (N - 1) / 24.0
    ocean.keyframe_insert(data_path='modifiers["Ocean"].time', frame=N)
    ng = build_surge_group()
    for it in ng.interface.items_tree:
        if getattr(it, "in_out", None) == "INPUT" and it.name == "Spray Material":
            it.default_value = smat
        if getattr(it, "in_out", None) == "INPUT" and it.name == "Mist Material":
            it.default_value = mmat
    gm = ocean.modifiers.new("DW_Surge", "NODES")
    gm.node_group = ng
    for nm in ("Sea Level", "Front", "Bore Height", "Crest Height", "Lean", "Spray Density", "Flood Level"):
        key_input(ocean, gm, ng, nm, TIMELINE[nm], scale)
    time_driver(ocean, gm, ng, "Time")
    # linear ocean clock, smooth everything else
    smooth_keys(ocean)
    try:
        ad = ocean.animation_data.action
        fcs = ad.fcurves if hasattr(ad, "fcurves") else [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            if fc.data_path.endswith(".time") or "Front" in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
            # Front is a linear travel; find its socket id
        fid = socket_id(ng, "Front")
        for fc in fcs:
            if fid in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    except Exception as ex:  # pragma: no cover
        print("WARN interpolation", ex)

    # ---- far sea (beyond the grid) follows the sea level + bore after the front has passed
    far = bpy.data.meshes.new("SM_FarSea")
    f2 = Vector((CAM_TARGET[0] - CAM_LOC[0], CAM_TARGET[1] - CAM_LOC[1], 0.0)).normalized()
    r2 = Vector((f2.y, -f2.x, 0.0))
    c0 = Vector((CAM_LOC[0], CAM_LOC[1], 0.0))
    quad = [c0 + f2 * a + r2 * b for a, b in ((6900, -60000), (6900, 60000), (80000, 60000), (80000, -60000))]
    far.from_pydata([tuple(q) for q in quad], [], [(0, 1, 2, 3)])
    far.materials.append(wmat)
    fo = bpy.data.objects.new("SM_FarSea", far)
    sc.collection.objects.link(fo)
    for f, v in TIMELINE["Sea Level"]:
        fo.location.z = v - 0.5
        fo.keyframe_insert("location", index=2, frame=max(1, round(f * scale)))

    # ---- flood water inside the fort ring
    fme = disc_grid("SM_FloodWater", FORT_R - 1.5, 300)
    fme.materials.append(wmat)
    flood = bpy.data.objects.new("SM_FloodWater", fme)
    flood.location = (FORT_C.x, FORT_C.y, 0.0)
    sc.collection.objects.link(flood)
    fng = build_flood_group()
    for it in fng.interface.items_tree:
        if getattr(it, "in_out", None) == "INPUT" and it.name == "Debris Material":
            it.default_value = dmat
    fm = flood.modifiers.new("DW_Flood", "NODES")
    fm.node_group = fng
    key_input(flood, fm, fng, "Flood Level", TIMELINE["Flood Level"], scale)
    key_input(flood, fm, fng, "Spill", TIMELINE["Spill"], scale)
    key_input(flood, fm, fng, "Debris Density", TIMELINE["Debris Density"], scale)
    # the flood's front is the surge front in the disc's local space
    key_input(flood, fm, fng, "Front", [(f, v - FORT_C.x) for f, v in TIMELINE["Front"]], scale)
    time_driver(flood, fm, fng, "Time")
    smooth_keys(flood)

    # ---- camera
    cd = bpy.data.cameras.new("DW_Cam")
    cd.lens = CAM_LENS
    cd.clip_end = 40000
    cd.shift_y = 0.06
    cam = bpy.data.objects.new("DW_Cam", cd)
    cam.location = CAM_LOC
    cam.rotation_euler = (Vector(CAM_TARGET) - Vector(CAM_LOC)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    # a slow push-in over the shot (reads as dread, not action)
    cam.keyframe_insert("location", frame=1)
    fwd = (Vector(CAM_TARGET) - Vector(CAM_LOC)).normalized()
    cam.location = Vector(CAM_LOC) + fwd * 25.0
    cam.keyframe_insert("location", frame=N)

    storm_world()
    print(f"scene built in {time.time() - t0:.1f}s")
    return sc


def setup_render(sc, w, h, samples, threads):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = threads
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 32
    sc.cycles.volume_bounces = 0
    for attr, v in (("volume_step_rate", 4.0), ("volume_max_steps", 96)):
        try:
            setattr(sc.cycles, attr, v)
        except (AttributeError, TypeError):
            pass
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        try:
            sc.view_settings.look = "Medium High Contrast"
        except TypeError:
            pass
    sc.view_settings.exposure = 0.2


def render_frames(sc, frames, outdir, tag):
    paths = []
    for f in frames:
        sc.frame_set(f)
        p = os.path.join(outdir, f"{tag}_{f:04d}.png")
        sc.render.filepath = p
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"rendered {tag} frame {f} in {time.time() - t:.1f}s", flush=True)
        paths.append((f, p))
    return paths


def contact_sheet(paths, out_jpg, cols=4, cell=(480, 270)):
    from PIL import Image, ImageDraw, ImageFont
    rows = math.ceil(len(paths) / cols)
    pad = 6
    sheet = Image.new("RGB", (cols * cell[0] + (cols + 1) * pad, rows * cell[1] + (rows + 1) * pad), (14, 17, 14))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, (f, p) in enumerate(paths):
        im = Image.open(p).convert("RGB").resize(cell, Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle((6, 6, 92, 32), fill=(20, 17, 14))
        d.text((12, 9), f"f{f:03d}", fill=(217, 162, 27), font=font)
        x = pad + (i % cols) * (cell[0] + pad)
        y = pad + (i // cols) * (cell[1] + pad)
        sheet.paste(im, (x, y))
    sheet.save(out_jpg, quality=85)


def main():
    args = parse()
    os.makedirs(args.out_dir, exist_ok=True)
    work = "/home/user/work/dwaraka_water"
    os.makedirs(work, exist_ok=True)
    if args.sheet_only:
        keys = [int(k) for k in args.keys.split(",")] if args.keys else DEFAULT_KEYS_240
        paths = [(f, os.path.join(work, "frames", f"key_{f:04d}.png")) for f in keys]
        paths = [(f, p) for f, p in paths if os.path.exists(p)]
        contact_sheet(paths, os.path.join(args.out_dir, "dwaraka_water_contact_sheet.jpg"))
        print("sheet from", len(paths), "frames")
        return
    sc = build_scene(args)
    if args.blend:
        os.makedirs(os.path.dirname(args.blend), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=args.blend, compress=True)
        print("saved", args.blend)
    if args.no_render:
        return
    w, h = (int(v) for v in args.res.split("x"))
    N = args.frames
    if args.keys and args.keys != "none":
        keys = [int(k) for k in args.keys.split(",")]
    else:
        keys = sorted({max(1, min(N, round(k * N / 240.0))) for k in DEFAULT_KEYS_240})
    if args.keys == "none":
        keys = []
    setup_render(sc, w, h, args.samples, args.threads)
    frames_dir = os.path.join(work, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    paths = render_frames(sc, keys, frames_dir, "key")
    # keep the key frames (JPG) in the output folder too
    from PIL import Image
    kdir = os.path.join(args.out_dir, "frames")
    os.makedirs(kdir, exist_ok=True)
    for f, p in paths:
        Image.open(p).convert("RGB").save(os.path.join(kdir, f"dwaraka_water_{f:04d}.jpg"), quality=85)
    if len(paths) > 1:
        contact_sheet(paths, os.path.join(args.out_dir, "dwaraka_water_contact_sheet.jpg"))
    if args.preview:
        pw, ph = (int(v) for v in args.preview_res.split("x"))
        setup_render(sc, pw, ph, args.preview_samples, args.threads)
        pdir = os.path.join(work, "preview")
        os.makedirs(pdir, exist_ok=True)
        pf = list(range(1, N + 1, args.preview_step))
        lo, hi = (int(v) for v in args.preview_range.split("-")) if args.preview_range else (1, N)
        todo = [f for f in pf if lo <= f <= hi and not os.path.exists(os.path.join(pdir, f"pv_{f:04d}.png"))]
        render_frames(sc, todo, pdir, "pv")
        if not all(os.path.exists(os.path.join(pdir, f"pv_{f:04d}.png")) for f in pf):
            print("preview: frames still missing, run again with another --preview-range to finish")
            return
        # renumber for ffmpeg
        lst = os.path.join(pdir, "list.txt")
        with open(lst, "w") as fh:
            for f in pf:
                fh.write(f"file '{os.path.join(pdir, f'pv_{f:04d}.png')}'\nduration {args.preview_step / 24.0:.5f}\n")
        mp4 = os.path.join(args.out_dir, "dwaraka_water_preview.mp4")
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "26", "-preset", "slow", mp4], check=True)
        print("preview", mp4, os.path.getsize(mp4) // 1024, "KB")


if __name__ == "__main__":
    main()
