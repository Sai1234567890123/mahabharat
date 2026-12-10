import os
from PIL import Image
from google import genai
import json
import re

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")
raw_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions"

prompt = (
    "You are the Lead Vision Auditor for character shape keys.\n"
    "Look at this raw cropped image of Krishna.\n"
    "Measure the following in pixel coordinates of this image:\n"
    "1. 'head_width_at_temples': width across temples\n"
    "2. 'outer_eye_corners_width': width between outer corners of eyes\n"
    "3. 'crown_width': width across base of crown\n"
    "4. 'ear_to_ear_width': width across outer edges of ears or earrings\n"
    "Return JSON: {\"head_width_at_temples\": int, \"outer_eye_corners_width\": int, \"crown_width\": int, \"ear_to_ear_width\": int}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

for name in ["01_serene", "04_big_laugh", "06_tongue_tip"]:
    p = os.path.join(raw_dir, f"{name}_raw.png")
    img = Image.open(p)
    print(f"Image {name} size:", img.size)
    res = client.models.generate_content(
        model="gemini-4-argon",
        contents=[img, prompt],
        config={"temperature": 0.1, "max_output_tokens": 500}
    )
    print(name, parse_json(res.text))
