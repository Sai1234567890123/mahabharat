"""Render the horse expression demo from horse_face.blend.

python3 -I horse_face_demo.py <rig_dir> <frames_dir> [test|all] [samples]
Close 3/4 head camera, 3-point light, grey-blue backdrop, Cycles CPU.
Sequence (24 fps by default, HORSE_FPS changes it): neutral > alert > fear > anger > curiosity > excitement/snort > calm,
each eased in/out (smoothstep) then held; flick / snort / blink spikes layered on top.
"""
import bpy, sys, json, math, os, time
from mathutils import Vector

RIG, FR, MODE = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "all")
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 16
os.makedirs(FR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(RIG, "horse_face.blend"))
EMO = json.load(open(os.path.join(RIG, "horse_emotions.json")))["emotions"]
sc = bpy.context.scene
body = bpy.data.objects["HORSE_body"]; rig = bpy.data.objects["HORSE_rig"]
kbs = body.data.shape_keys.key_blocks

# ---- render settings ----
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES; sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.threads_mode = "FIXED"; sc.render.threads = 3
sc.render.resolution_x = sc.render.resolution_y = 480; sc.render.resolution_percentage = 100
FPS = int(os.environ.get("HORSE_FPS", "24")); K = max(1, FPS // 12)
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"

# ---- world: grey-blue to camera, dim ambient to the horse ----
w = bpy.data.worlds.new("W_demo"); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld"); mix = nt.nodes.new("ShaderNodeMixShader")
lp = nt.nodes.new("ShaderNodeLightPath"); b1 = nt.nodes.new("ShaderNodeBackground"); b2 = nt.nodes.new("ShaderNodeBackground")
b1.inputs[0].default_value = (0.30, 0.36, 0.45, 1); b1.inputs[1].default_value = 0.25
b2.inputs[0].default_value = (0.20, 0.25, 0.33, 1); b2.inputs[1].default_value = 1.0
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(b1.outputs[0], mix.inputs[1])
nt.links.new(b2.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])

HEAD = Vector((0.0, -1.0, 1.80))
def look(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.objects.new("CAM_face", bpy.data.cameras.new("CAM_face")); sc.collection.objects.link(cam)
cam.data.lens = 68; cam.location = HEAD + Vector((1.25, -1.55, 0.12)); look(cam, HEAD + Vector((0, -0.02, -0.02)))
sc.camera = cam

def light(name, kind, loc, energy, size, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == "AREA": L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; look(o, HEAD); return o
light("key", "AREA", HEAD + Vector((1.3, -0.6, 1.0)), 160, 0.8, (1.0, 0.96, 0.9))
light("fill", "AREA", HEAD + Vector((-0.4, -1.4, 0.2)), 45, 1.2, (0.85, 0.9, 1.0))
light("rim", "AREA", HEAD + Vector((-0.6, 1.0, 0.9)), 220, 0.5, (0.9, 0.95, 1.0))

# ---- timeline ----
SEQ = ["neutral", "alert", "fear", "anger", "curiosity", "excitement", "calm"]
TRANS, HOLD = 5 * K, 7 * K                               # frames: ease, hold
SEG = TRANS + HOLD
NF = SEG * len(SEQ) + 4
sc.frame_start, sc.frame_end = 1, NF
names = [k.name for k in kbs][1:]
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def spike(f, f0, up, down):                    # fast attack, slower release
    if f < f0: return 0.0
    if f < f0 + up: return ease((f - f0) / up)
    return 1.0 - ease((f - f0 - up) / down)

frames = {}
still_frame = {}
for f in range(1, NF + 1):
    i = min((f - 1) // SEG, len(SEQ) - 1); local = (f - 1) - i * SEG
    prev = EMO[SEQ[i - 1]] if i > 0 else {}; cur = EMO[SEQ[i]]
    t = ease(local / TRANS) if i > 0 else 1.0
    wts = {n: (1 - t) * prev.get(n, 0) + t * cur.get(n, 0) for n in names}
    s0 = i * SEG + 1
    if SEQ[i] == "neutral":                       # an idle blink
        b = spike(f, s0 + 4 * K, 2 * K, 2 * K); wts["eyeBlinkL"] += b; wts["eyeBlinkR"] += b
    if SEQ[i] == "curiosity":                     # one ear flick
        wts["earFlickR"] = max(wts["earFlickR"], spike(f, s0 + 6 * K, 1 * K, 3 * K))
    if SEQ[i] == "excitement":                    # snort: nostrils + jaw pop
        sn = spike(f, s0 + 6 * K, 1 * K, 3 * K)
        for n in ("nostrilFlareL", "nostrilFlareR"): wts[n] += 0.5 * sn
        wts["jawOpen"] += 0.4 * sn
    if SEQ[i] == "calm":                          # soft slow blink
        b = spike(f, s0 + 6 * K, 3 * K, 4 * K); wts["eyeBlinkL"] += 0.65 * b; wts["eyeBlinkR"] += 0.65 * b
    for n in names: wts[n] = max(0.0, min(1.0, wts[n]))
    frames[f] = wts
    if local == SEG - 2: still_frame[SEQ[i]] = f
for f, wts in frames.items():
    for n, v in wts.items():
        kbs[n].value = v; kbs[n].keyframe_insert("value", frame=f)

# head motion (bone, not a face shape): small lift in fear/alert, toss in excitement
hb = rig.pose.bones["head"]; hb.rotation_mode = "XYZ"
pitch = {"neutral": 0, "alert": -4, "fear": -7, "anger": 4, "curiosity": 2, "excitement": -5, "calm": 3}
for i, e in enumerate(SEQ):
    for fr in (i * SEG + 1 + TRANS, (i + 1) * SEG):
        hb.rotation_euler = (math.radians(pitch[e]), 0, 0); hb.keyframe_insert("rotation_euler", frame=fr)
hb.rotation_euler = (0, 0, 0); hb.keyframe_insert("rotation_euler", frame=1)
json.dump({"seq": SEQ, "still_frames": still_frame, "nframes": NF, "fps": FPS}, open(os.path.join(FR, "timeline.json"), "w"))

todo = [still_frame["fear"]] if MODE == "test" else (list(still_frame.values()) if MODE == "stills" else range(1, NF + 1))
t0 = time.time()
for f in todo:
    if MODE == "all" and os.path.exists(os.path.join(FR, f"f{f:04d}.png")): continue
    sc.frame_set(f); sc.render.filepath = os.path.join(FR, f"f{f:04d}.png")
    ts = time.time(); bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time()-ts:.2f}s", flush=True)
print(f"TOTAL {time.time()-t0:.1f}s for {len(todo)} frames, NF={NF}")
