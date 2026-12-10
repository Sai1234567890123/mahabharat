from google import genai
from PIL import Image
import json
import re

client = genai.Client(vertexai=True, project="aiautomationplatform", location="global")

img_open = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\claude_mouth_open.png")
img_sheet = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\brain\ff2606af-769f-4b93-b380-56ef6b8d5a77\claude_progress_status_sheet.png")
img_ref = Image.open(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\krishna_closeup_approved.png")

print(f"mouth_open.png size: {img_open.size}")
print(f"progress_status_sheet.png size: {img_sheet.size}")
print(f"krishna_closeup_approved.png size: {img_ref.size}")

prompt = (
    "You are the Lead Visual Reviewer for character 3D look-dev.\n"
    "Look at:\n"
    "Image 1: 'mouth_open.png' (Claude's jaw-open render from mouth_fix_v5b.blend)\n"
    "Image 2: 'progress_status_sheet.png' (4-panel sheet showing: panel 1 front closed, panel 2 jaw closed closeup, panel 3 jaw open, panel 4 turnaround)\n"
    "Image 3: 'krishna_closeup_approved.png' (Approved 2D close-up reference)\n\n"
    "Answer the following four specific production questions in plain, precise words:\n"
    "1. Is the lip seam parted in mouth_open.png? (Describe what happened to the lips)\n"
    "2. Are the upper and lower teeth visible in mouth_open.png? (Describe what teeth are showing, their color/shape, and whether both arches read)\n"
    "3. Is the tongue visible in mouth_open.png? (Describe whether a tongue is visible, its position, color, and shape)\n"
    "4. Where exactly is the grey slab in mouth_open.png? (Specify exact location: which side of the chin/neck, horizontal/vertical position, width, height, and how tall it is relative to the chin)\n"
    "5. Does the grey slab also appear in the closed frame (progress_status_sheet.png panel 2)? (Confirm presence, position, and appearance in the closed state)\n\n"
    "Format as clean JSON:\n"
    "{\n"
    "  \"lip_seam_parted\": bool,\n"
    "  \"lip_seam_description\": str,\n"
    "  \"upper_teeth_visible\": bool,\n"
    "  \"lower_teeth_visible\": bool,\n"
    "  \"teeth_description\": str,\n"
    "  \"tongue_visible\": bool,\n"
    "  \"tongue_description\": str,\n"
    "  \"grey_slab_location\": str,\n"
    "  \"grey_slab_dimensions\": str,\n"
    "  \"slab_in_closed_frame\": bool,\n"
    "  \"slab_in_closed_frame_details\": str,\n"
    "  \"texture_and_mesh_notes\": str\n"
    "}"
)

def parse_json(text):
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text.strip())

res = client.models.generate_content(
    model="gemini-4-argon",
    contents=[img_open, img_sheet, img_ref, prompt],
    config={"temperature": 0.1, "max_output_tokens": 1000}
)

data = parse_json(res.text)
print(json.dumps(data, indent=2))
with open(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\claude_render_review.json", "w") as f:
    json.dump(data, f, indent=2)
