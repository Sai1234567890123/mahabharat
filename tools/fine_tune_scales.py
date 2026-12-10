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
with open(os.path.join(OUT_DIR, "alignment_audit_report.json"), "r", encoding="utf-8") as f:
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

    eye_center = (lp + rp) / 2.0
    d_eye = lp - rp
    angle_rad = np.arctan2(d_eye[1], d_eye[0])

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

serene_path = os.path.join(OUT_DIR, "01_serene_aligned.png")
serene_img = Image.open(serene_path)

scales_04 = [2.42, 2.44, 2.46, 2.48, 2.50]
scales_06 = [2.36, 2.38, 2.40, 2.42, 2.45, 2.50]

prompt = (
    "You are the Lead Vision Auditor for character shape keys.\n"
    "Look at this candidate expression frame alongside 01_serene (both 1024x1024).\n"
    "Evaluate cranial volume, crown width, and temple-to-temple width compared to 01_serene.\n"
    "We want ZERO head swelling when the mouth opens, with skull/head size matching 01_serene exactly.\n"
    "Measure:\n"
    "1. 'temple_width': width across temples\n"
    "2. 'crown_base_width': width of crown base\n"
    "3. 'crown_top_y': highest tip of crown\n"
    "4. 'chin_apex_y': lowest point of chin\n"
    "5. 'eye_line_y': pupil height\n"
    "6. 'head_swelling_detected': boolean, true if head appears at all swollen or larger than 01_serene\n"
    "7. 'scale_quality_score': 1 to 10 (10 = perfectly locked head scale matching 01_serene)\n"
    "Return JSON: {\"temple_width\": int, \"crown_base_width\": int, \"crown_top_y\": int, \"chin_apex_y\": int, \"eye_line_y\": int, \"head_swelling_detected\": bool, \"scale_quality_score\": int}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

print("Evaluating 04_big_laugh candidates...")
best_04 = None
for s in scales_04:
    raw_p = os.path.join(OUT_DIR, "04_big_laugh_raw.png")
    lm = landmarks_by_name["04_big_laugh"]
    cand = align_with_scale(raw_p, lm, s)
    res = client.models.generate_content(
        model="gemini-4-argon",
        contents=[serene_img, cand, f"Candidate: 04_big_laugh at scale {s:.4f}\n" + prompt],
        config={"temperature": 0.1, "max_output_tokens": 500}
    )
    d = parse_json(res.text)
    print(f"04_big_laugh @ {s:.4f} -> Score: {d.get('scale_quality_score')}, Swelling: {d.get('head_swelling_detected')}, Temples: {d.get('temple_width')}, CrownBase: {d.get('crown_base_width')}, Chin: {d.get('chin_apex_y')}")

print("\nEvaluating 06_tongue_tip candidates...")
for s in scales_06:
    raw_p = os.path.join(OUT_DIR, "06_tongue_tip_raw.png")
    lm = landmarks_by_name["06_tongue_tip"]
    cand = align_with_scale(raw_p, lm, s)
    res = client.models.generate_content(
        model="gemini-4-argon",
        contents=[serene_img, cand, f"Candidate: 06_tongue_tip at scale {s:.4f}\n" + prompt],
        config={"temperature": 0.1, "max_output_tokens": 500}
    )
    d = parse_json(res.text)
    print(f"06_tongue_tip @ {s:.4f} -> Score: {d.get('scale_quality_score')}, Swelling: {d.get('head_swelling_detected')}, Temples: {d.get('temple_width')}, CrownBase: {d.get('crown_base_width')}, Chin: {d.get('chin_apex_y')}")
