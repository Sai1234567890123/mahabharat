import pathlib, re, sys
C = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\studio\cast")
R = pathlib.Path(r"D:\mahabharat_refs")
cid = sys.argv[1]
p = (C / cid / "passport.md").read_text(encoding="utf-8")
m = re.search(r"## Descriptor[^\n]*\n+(.+?)\n\n", p, re.S)
desc = m.group(1).strip()
desc = re.sub(r",?\s*painted 3D look[^,.]*", "", desc)
desc = re.sub(r",?\s*warm gold key[^,.]*", "", desc)
desc = re.sub(r",?\s*Vedic-era material culture only", "", desc)
hm = re.search(r"Height (\d+) cm", p)
h = f"{hm.group(1)} cm tall, " if hm else ""
nref = len(list((R / cid / "raw").glob("*.jpg"))) if (R / cid / "raw").exists() else 0
txt = f"""Ultra-photorealistic full-body front orthographic 3D character turnaround render, {h}in a strict symmetric A-pose (arms angled 40 degrees down from shoulders, open relaxed EMPTY hands with fingers separated, feet shoulder-width apart facing straight forward), rendered in Unreal Engine 5.8 MetaHuman / ZBrush / Marmoset Toolbag 4 AAA PBR viewport realism on a clean neutral studio charcoal-grey backdrop (#323438) with balanced 360-degree studio HDRI lighting, real skin pores, real forged metal and handloom silk, zero 2D outlines, zero painterly or cartoon look, zero plastic TV-foam props, no text, no watermark.

CHARACTER (series canon descriptor; keep every detail of face, hair, headwear, jewellery, garments and colours):
{desc}

REFERENCE USE: the attached images are real TV-serial stills and concept art of this character; borrow their authentic Indian epic costume craft, jewellery detail and facial character, but follow the canon descriptor above where they differ.
RULES FOR 3D: hands completely EMPTY, no weapon, bow, shield or prop held (any sword or quiver stays sheathed on the body or is left out), no cape or long cloth touching the legs, full-body head-to-toe framing with comfortable margin above the headwear and below the feet."""
(R / cid).mkdir(parents=True, exist_ok=True)
(R / cid / "pbr_front_prompt.txt").write_text(txt, encoding="utf-8")
print(cid, "refs", nref, "chars", len(txt))
