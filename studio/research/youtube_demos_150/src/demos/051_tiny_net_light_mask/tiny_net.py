"""Study 051 (build an AI from scratch, off-topic): a tiny neural net written in plain numpy inside Blender.
It learns 'gold key' vs 'blue shadow' from one render of the hermitage (labels from luminance + warmth), then
predicts a key-light mask for a second camera. blender -b hermitage_set.blend -P tiny_net.py -- --out <dir>"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
import numpy as np
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 320, 180
def shot(cam):
    sc.camera = bpy.data.objects[cam]; p = os.path.join(OUT, cam + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(180, 320, 4)[::-1, :, :3]
a = shot("CAM_S01_hermitage_dawn"); b = shot("CAM_S06_ganesha_arrives")
X = a.reshape(-1, 3); lum = X @ [0.2126, 0.7152, 0.0722]; warm = X[:, 0] - X[:, 2]
y = ((lum > np.median(lum)) & (warm > 0)).astype(np.float32)[:, None]         # teacher label: warm and bright = key
rng = np.random.default_rng(0); W1 = rng.normal(0, 0.5, (3, 8)); b1 = np.zeros(8); W2 = rng.normal(0, 0.5, (8, 1)); b2 = np.zeros(1)
sig = lambda z: 1 / (1 + np.exp(-z))
for step in range(400):                                   # plain gradient descent, 3-8-1 network
    h = np.tanh(X @ W1 + b1); p = sig(h @ W2 + b2); g = (p - y) / len(X)
    gW2 = h.T @ g; gh = g @ W2.T * (1 - h * h); W2 -= 2 * gW2; b2 -= 2 * g.sum(0); W1 -= 2 * X.T @ gh; b1 -= 2 * gh.sum(0)
acc = float(((p > 0.5) == y).mean()); print(f"[051] train accuracy {acc:.3f}")
pb = sig(np.tanh(b.reshape(-1, 3) @ W1 + b1) @ W2 + b2).reshape(180, 320)
vis = np.dstack([b * 0.35 + pb[..., None] * np.array([1, 0.76, 0.48]) * 0.65, np.ones((180, 320))])[::-1]
im = bpy.data.images.new("mask", 320, 180); im.pixels = vis.astype(np.float32).ravel(); im.filepath_raw = os.path.join(OUT, "predicted_key_mask.png"); im.file_format = "PNG"; im.save()
open(os.path.join(OUT, "train.txt"), "w").write(f"accuracy {acc:.3f}\n")
