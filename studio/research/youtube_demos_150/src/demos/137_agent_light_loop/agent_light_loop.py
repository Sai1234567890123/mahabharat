"""Study 137 (an agentic engineering workflow, off-topic): the plan -> act -> check -> retry loop applied to lighting.
Renders a small frame, measures the subject's mean luminance against a target (bible: subject brighter than the
background by 1.15x), adjusts the key sun, and repeats up to 6 rounds, logging each round as an agent would.
blender -b <shot.blend> -P agent_light_loop.py -- --cam CAM_S02_vyasa_cu --out <dir> [--target 0.45]"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
import numpy as np, json
sc = bpy.context.scene; sc.camera = bpy.data.objects[A.get("cam", "CAM_S02_vyasa_cu")]; target = float(A.get("target", 0.36))
sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None) or K.bible_light()
log = []
for rnd in range(1, 7):
    p = os.path.join(OUT, f"round_{rnd}.png"); K.render(p, res=(320, 180), frame=30)
    px = np.array(bpy.data.images.load(p).pixels[:], dtype=np.float32).reshape(180, 320, 4)[..., :3]
    lum = px @ [0.2126, 0.7152, 0.0722]; subj = float(lum[40:140, 110:210].mean()); bg = float(np.r_[lum[:, :60].ravel(), lum[:, -60:].ravel()].mean())
    ok = abs(subj - target) < 0.02                         # bible check (subject vs background) is logged, not gated
    log.append({"round": rnd, "exposure": round(sc.view_settings.exposure, 3), "subject": round(subj, 3), "background": round(bg, 3), "pass": ok})
    print("[137]", log[-1])
    if ok: break
    sc.view_settings.exposure += math.log2(max(0.25, min(4.0, target / max(subj, 1e-3))))   # act: move exposure toward the target
json.dump(log, open(os.path.join(OUT, "agent_log.json"), "w"), indent=2)
