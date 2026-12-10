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
    "1. 'crown_base_width': horizontal width between left and right base of crown at hairline\n"
    "2. 'temple_to_temple_width': horizontal width across temples at eye level\n"
    "3. 'outer_eye_corner_distance': distance between outer left eye corner and outer right eye corner\n"
    "4. 'crown_top_y': y coordinate of crown peak\n"
    "5. 'eye_line_y': y coordinate of eye pupil line\n"
    "Return JSON: {\"crown_base_width\": int, \"temple_to_temple_width\": int, \"outer_eye_corner_distance\": int, \"crown_top_y\": int, \"eye_line_y\": int}"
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
