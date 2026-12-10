from google import genai
from PIL import Image
import json
import re

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")

img_close_closed = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_closeup_closed.png")
img_close_open = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_closeup_open.png")
img_face_closed = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_face_closed.png")
img_face_open = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_face_open.png")

prompt = (
    "You are the Lead 3D Look-Dev and Rigging QA Auditor for the Krishna character.\n"
    "Look at these correctly framed 3D model renders from Claude's 'mouth_fix_v5b.blend' (Blender 5.2):\n"
    "Image 1: Mouth close-up, jaw closed (KRISHNA_expr_jaw_open = 0.0)\n"
    "Image 2: Mouth close-up, jaw open (KRISHNA_expr_jaw_open = 1.0)\n"
    "Image 3: Lower face view, jaw closed\n"
    "Image 4: Lower face view, jaw open\n\n"
    "The camera is precisely focused at the mouth line coordinates: X = -0.0094, Y = -0.1513, Z = 1.5320.\n"
    "The mesh vertices are confirmed at: Cavity Z = 1.5320, Upper Teeth Z = 1.5350, Lower Teeth Z = 1.5280, Tongue Z = 1.5240.\n\n"
    "Evaluate against Claude's 3 checks:\n"
    "Check 1: Front close-up, jaw closed: Are the teeth hidden, and do the lips read naturally as closed?\n"
    "Check 2: Front close-up, jaw open (1.0): Do the lower teeth and tongue drop cleanly with the jaw while upper teeth stay fixed, and does the oral cavity sit properly between the lips?\n"
    "Check 3: Are the Rigify widgets and extra helper meshes cleanly hidden, with no stray objects visible?\n\n"
    "Return JSON:\n"
    "{\n"
    "  \"check_1_jaw_closed_pass\": bool,\n"
    "  \"check_1_details\": str,\n"
    "  \"check_2_jaw_open_pass\": bool,\n"
    "  \"check_2_details\": str,\n"
    "  \"check_3_clean_render_pass\": bool,\n"
    "  \"check_3_details\": str,\n"
    "  \"overall_verdict\": \"PASS\" or \"FAIL\",\n"
    "  \"detailed_assessment\": str\n"
    "}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

res = client.models.generate_content(
    model="gemini-4-argon",
    contents=[img_close_closed, img_close_open, img_face_closed, img_face_open, prompt],
    config={"temperature": 0.1, "max_output_tokens": 1000}
)

data = parse_json(res.text)
print(json.dumps(data, indent=2))
with open(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\mouth_audit_v5b_verified.json", "w") as f:
    json.dump(data, f, indent=2)
