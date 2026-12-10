import os
import json
import re
from google import genai
from PIL import Image

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")
aligned_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions"

prompt = (
    "You are the Lead Vision Auditor for character shape keys.\n"
    "Look at this Krishna portrait on 1024x1024 canvas.\n"
    "Measure in pixel coordinates (0-1024):\n"
    "1. 'outer_cheek_width': maximum horizontal width across the outer cheeks (zygomatic prominence)\n"
    "2. 'outer_jaw_width': horizontal width across the jawline at the level of the mouth\n"
    "3. 'chin_apex_y': lowest point of the chin\n"
    "4. 'earring_top_y_left': top of left earring (viewer's right)\n"
    "5. 'earring_top_y_right': top of right earring (viewer's left)\n"
    "6. 'cranial_scale_assessment': short string evaluating whether the skull/cranium appears swollen or larger compared to normal resting face\n"
    "Return JSON: {\"outer_cheek_width\": int, \"outer_jaw_width\": int, \"chin_apex_y\": int, \"earring_top_y_left\": int, \"earring_top_y_right\": int, \"cranial_scale_assessment\": \"...\"}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

frames = ["01_serene", "04_big_laugh", "06_tongue_tip"]
for name in frames:
    p = os.path.join(aligned_dir, f"{name}_aligned.png")
    img = Image.open(p)
    res = client.models.generate_content(
        model="gemini-4-argon",
        contents=[img, prompt],
        config={"temperature": 0.1, "max_output_tokens": 500}
    )
    data = parse_json(res.text)
    print(f"=== {name} ===")
    print(json.dumps(data, indent=2))
