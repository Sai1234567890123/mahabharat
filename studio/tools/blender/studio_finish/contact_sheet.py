"""Contact sheet of preview renders with labels and status. python3 contact_sheet.py OUT.jpg REPORT_JSON... (run with the bpy venv python, needs Pillow)"""
import json, os, sys
from PIL import Image, ImageDraw
out, reps = sys.argv[1], sys.argv[2:]
cell, cols = 224, 6
rows = (len(reps) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell, rows * (cell + 30)), (236, 236, 232))
d = ImageDraw.Draw(sheet)
for i, rp in enumerate(reps):
    r = json.load(open(rp)); x, y = (i % cols) * cell, (i // cols) * (cell + 30)
    pv = os.path.join(os.path.dirname(rp), r.get("files", {}).get("preview", ""))
    if os.path.isfile(pv):
        im = Image.open(pv).convert("RGBA"); im.thumbnail((cell, cell))
        bg = Image.new("RGBA", im.size, (236, 236, 232, 255)); bg.alpha_composite(im); sheet.paste(bg.convert("RGB"), (x, y))
    col = (30, 120, 40) if r.get("status") == "PASS" else (190, 110, 0)
    d.text((x + 4, y + cell + 2), r["id"][:34], fill=(20, 20, 20))
    dims = r.get("after", {}).get("dims", [])
    d.text((x + 4, y + cell + 15), f'{r.get("status")}  {"x".join(str(v) for v in dims)} m', fill=col)
sheet.save(out, quality=85)
print(out)
