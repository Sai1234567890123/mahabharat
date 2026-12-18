"""Study 112 (the AI influencer scam, off-topic): our answer is honest labelling. Renders the shot with a burned-in
stamp (CG + file + camera + frame + date) through Blender's metadata stamp, and writes a provenance JSON (scene file,
hash, tools, whether any AI-generated input was used) next to every frame, so no render can pass as real footage.
blender -b <shot.blend> -P honest_label.py -- --cam CAM_S01_hermitage_dawn --out <dir> [--ai-inputs none]"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
import json, hashlib, datetime
sc = bpy.context.scene; cam = A.get("cam", "CAM_S01_hermitage_dawn"); sc.camera = bpy.data.objects[cam]
r = sc.render
for k in ("use_stamp", "use_stamp_date", "use_stamp_camera", "use_stamp_frame", "use_stamp_filename", "use_stamp_note"):
    setattr(r, k, True)
r.stamp_note_text = "CG RENDER - Mahabharat series - not real footage"; r.stamp_font_size = 14
src = bpy.data.filepath; h = hashlib.sha256(open(src, "rb").read()).hexdigest()[:16] if src else ""
png = os.path.join(OUT, f"{cam}_labelled.png"); K.render(png, frame=30)
prov = {"image": os.path.basename(png), "scene": os.path.basename(src), "scene_sha256_16": h, "camera": cam, "frame": 30,
        "renderer": r.engine, "blender": bpy.app.version_string, "ai_inputs": A.get("ai-inputs", "none"),
        "made": datetime.datetime.now().isoformat(timespec="seconds"), "label": r.stamp_note_text}
json.dump(prov, open(png[:-4] + ".provenance.json", "w"), indent=2); print("[112]", prov)
