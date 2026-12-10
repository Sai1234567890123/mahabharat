from google import genai
from PIL import Image
import json
import re

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")

img_closed = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_jaw_closed.png")
img_open = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\mouth_fix_v5b_jaw_open.png")

prompt = (
    "You are the Lead 3D Look-Dev and Rigging QA Auditor for Krishna character.\n"
    "Compare these two 3D model renders from Blender 5.2:\n"
    "Image 1: Jaw closed (KRISHNA_expr_jaw_open = 0.0)\n"
    "Image 2: Jaw open (KRISHNA_expr_jaw_open = 1.0)\n\n"
    "Evaluate against Claude's 3 acceptance checks:\n"
    "Check 1: In jaw closed, are the teeth completely hidden, and do the lips read as naturally sealed/closed?\n"
    "Check 2: In jaw open (1.0), do the lower teeth and tongue drop cleanly with the jaw while the upper teeth remain fixed, and does the oral cavity sit properly between the lips without clipping through the chin or cheeks?\n"
    "Check 3: Are there any unwanted Rigify widgets or wireframe artifacts visible?\n\n"
    "Return JSON:\n"
    "{\n"
    "  \"check_1_jaw_closed_pass\": bool,\n"
    "  \"check_1_notes\": str,\n"
    "  \"check_2_jaw_open_pass\": bool,\n"
    "  \"check_2_notes\": str,\n"
    "  \"check_3_clean_render_pass\": bool,\n"
    "  \"check_3_notes\": str,\n"
    "  \"overall_verdict\": \"PASS\" or \"FAIL\",\n"
    "  \"recommendations_for_claude\": str\n"
    "}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

res = client.models.generate_content(
    model="gemini-4-argon",
    contents=[img_closed, img_open, prompt],
    config={"temperature": 0.1, "max_output_tokens": 1000}
)

data = parse_json(res.text)
print(json.dumps(data, indent=2))
with open(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\mouth_audit_claude.json", "w") as f:
    json.dump(data, f, indent=2)
