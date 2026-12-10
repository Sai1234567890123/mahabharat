import os
import json
import re
from PIL import Image
import numpy as np
from google import genai

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")

ROOT = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat"
OUT_DIR = os.path.join(ROOT, "preproduction", "art", "krishna", "turnaround_v2", "aligned_expressions")

# Load raw landmarks from alignment_audit_report.json
with open(os.path.join(OUT_DIR, "alignment_audit_report.json")) as f:
    audit_data = json.load(f)

landmarks_by_name = {d["name"]: d["raw_landmarks"] for d in audit_data}

TARGET_CANVAS = (1024, 1024)
TARGET_EYE_Y = 550.0
TARGET_CENTER_X = 512.0

def align_with_scale(raw_img_path, landmarks, custom_scale):
    img = Image.open(raw_img_path)
    tw, th = TARGET_CANVAS
    w, h = img.size

    lp = np.array([landmarks["left_pupil"][1] * w / 1000.0, landmarks["left_pupil"][0] * h / 1000.0])
    rp = np.array([landmarks["right_pupil"][1] * w / 1000.0, landmarks["right_pupil"][0] * h / 1000.0])
    chin = np.array([landmarks["chin_apex"][1] * w / 1000.0, landmarks["chin_apex"][0] * h / 1000.0])
    crown = np.array([landmarks["crown_top"][1] * w / 1000.0, landmarks["crown_top"][0] * h / 1000.0])

    eye_center = (lp + rp) / 2.0
    d_eye = lp - rp
    angle_rad = np.arctan2(d_eye[1], d_eye[0])
    angle_deg = np.degrees(angle_rad)

    scale = custom_scale
    inv_scale = 1.0 / scale

    target_center_x = TARGET_CENTER_X
    target_center_y = TARGET_EYE_Y

    cos_a = np.cos(angle_rad)
    sin_a = np.sin(angle_rad)

    a = inv_scale * cos_a
    b = inv_scale * sin_a
    c = eye_center[0] - inv_scale * (cos_a * target_center_x + sin_a * target_center_y)

    d = -inv_scale * sin_a
    e = inv_scale * cos_a
    f = eye_center[1] - inv_scale * (-sin_a * target_center_x + cos_a * target_center_y)

    aligned = img.transform(
        TARGET_CANVAS,
        Image.Transform.AFFINE,
        (a, b, c, d, e, f),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(154, 154, 154)
    )
    return aligned

# Test candidate scales for 04_big_laugh and 06_tongue_tip
test_candidates = {
    "04_big_laugh": [2.46, 2.48, 2.50, 2.5414],
    "06_tongue_tip": [2.42, 2.45, 2.48, 2.5414, 2.6498]
}

serene_path = os.path.join(OUT_DIR, "01_serene_aligned.png")
serene_img = Image.open(serene_path)

prompt = (
    "You are the Lead Vision Auditor for 3D character shape-key alignment.\n"
    "Compare this candidate aligned frame to the reference frame (01_serene).\n"
    "Both images are 1024x1024.\n"
    "Measure and evaluate:\n"
    "1. 'temple_width': horizontal width across temples at eye level\n"
    "2. 'crown_width': horizontal width of crown base\n"
    "3. 'crown_top_y': highest tip of crown\n"
    "4. 'chin_y': lowest point of chin\n"
    "5. 'eye_line_y': pupil line y coordinate\n"
    "6. 'cranial_match_score': score from 1 to 10 on how perfectly the cranium/skull size matches 01_serene (10 = identical cranial volume, 0% swelling)\n"
    "7. 'jaw_motion_valid': boolean, true if the open jaw / dropped chin moves anatomically while skull remains locked\n"
    "Return JSON: {\"temple_width\": int, \"crown_width\": int, \"crown_top_y\": int, \"chin_y\": int, \"eye_line_y\": int, \"cranial_match_score\": int, \"jaw_motion_valid\": bool}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

results = {}
for name, scales in test_candidates.items():
    raw_path = os.path.join(OUT_DIR, f"{name}_raw.png")
    lm = landmarks_by_name[name]
    results[name] = {}
    for s in scales:
        aligned_cand = align_with_scale(raw_path, lm, s)
        res = client.models.generate_content(
            model="gemini-4-argon",
            contents=[serene_img, aligned_cand, f"Candidate: {name} with scale {s:.4f}\n" + prompt],
            config={"temperature": 0.1, "max_output_tokens": 500}
        )
        data = parse_json(res.text)
        results[name][f"{s:.4f}"] = data
        print(f"[{name}] Scale {s:.4f} -> Score: {data.get('cranial_match_score')}, Temple: {data.get('temple_width')}, Crown: {data.get('crown_width')}, CrownTopY: {data.get('crown_top_y')}, ChinY: {data.get('chin_y')}")

with open(os.path.join(OUT_DIR, "scale_tuning_audit.json"), "w") as f:
    json.dump(results, f, indent=2)
print("Tuning completed and saved to scale_tuning_audit.json")
