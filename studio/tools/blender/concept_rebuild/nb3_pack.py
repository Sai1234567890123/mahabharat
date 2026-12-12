"""Nano Banana 3 prompt pack for the concept rebuild: one keyframe prompt per target (722) and one isolation prompt per
3D asset for TRELLIS.2.

    python3 nb3_pack.py OUT_DIR       # writes prompts.json, KEYFRAMES.md, ASSETS.md

sai runs the prompts in the Gemini app (Google AI Pro, free to us) and saves each image as
  claude projects/concept-rebuild-nb3/keyframes/<ID>.png      (CON-xxxx 16:9, REF-xxxx 9:16)
  claude projects/concept-rebuild-nb3/assets/<ASSET_ID>.png   (1:1, transparent background)
Keyframes then become the look target for the Blender builds (scored with similarity.py); asset images go to
TRELLIS.2 on the L4 VM, and the GLBs come back into kit.py builds.

House rule (docs/RULES.md): only our own images go to the model. Prompts carry the reels' framing, light and palette
in words, taken from our own research (07_deep_style_matrix), never the reel frames themselves.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STUDIO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import targets  # noqa: E402

STYLE_LOCK = (
    "Cinematic key frame for an Indian epic animated series, the Mahabharata. Painterly 3D look: a painted, "
    "sculpted 3D world with visible soft brushwork, broad value shapes, crisp silhouettes. Warm low-sun key light "
    "(#FFC27A) against cool blue shadow and fill (#3E5A86). Rich controlled colour: cream marble (#EFE6D2), polished "
    "gold (#D9A532), saffron (#E8871E), deep red (#7A1A12), malachite green (#2E6B3F), war dust (#B48A5A), night blue "
    "(#0E2347). Mythic scale, layered depth with a framed foreground and hazy far layers. Ancient India only."
)
HOUSE_RULES = (
    "Original design. No text, letters, logos, watermarks or signatures. No real people or actor likeness, no "
    "characters or designs from any existing film, game or show. No gore. No Western fantasy armour or castles, no "
    "Mughal domes or minarets, no glass, electric lights or concrete. No plastic 3D look."
)
ASSET_RULES = (
    "Isolated 3D asset reference for image-to-3D reconstruction. Exactly one object, the whole object inside the frame "
    "with a small margin, centred, three-quarter view from slightly above, transparent background, soft even studio "
    "light, no cast shadow, no ground plane, no other objects, no text. Sculpted, physically plausible proportions, "
    "painted realistic materials (stone, bronze, gold, wood, cloth), ancient Indian design, original design. 1:1, 16K."
)

HEROES = ["arjuna", "karna", "krishna", "bhima", "hanuman", "draupadi", "drona", "bhishma", "duryodhana", "shiva",
          "ghatotkacha", "shalya", "yudhishthira", "abhimanyu", "ashvatthama", "kunti", "gandhari", "shakuni",
          "parashurama", "indra", "surya", "jarasandha", "shikhandi", "nakula", "sahadeva", "vidura", "dhritarashtra"]


def descriptor(name):
    for f in (f"{name}/passport_web.md", f"{name}/passport.md"):
        p = STUDIO / "cast" / f
        if p.exists():
            lines = p.read_text(encoding="utf-8").splitlines()
            for i, l in enumerate(lines):
                if l.startswith("## Descriptor"):
                    for m in lines[i + 1:]:
                        if m.strip():
                            return m.strip()
    return ""


def who(text):
    t = text.lower()
    found = [h for h in HEROES if re.search(r"\b" + h + r"\b", t)]
    if not found and re.search(r"\bhero\b|warrior|archer", t):
        found = []
    return found[:3]


def clean(s):
    s = re.sub(r"\[[A-Z]+\]\s*", "", s or "")
    s = re.sub(r"\s+", " ", s).strip(" .;|")
    return s


def keyframe_prompt(t):
    r, st = t["research"], t.get("style", {})
    ar = "16:9" if t["kind"] == "concept" else "9:16"
    if t["kind"] == "concept":
        shot = clean(r["original_shot_description"].split(" — ")[0])
        parts = [f"Scene: {shot}.",
                 f"Story beat: {clean(r['story_purpose'])}." if r.get("story_purpose") else "",
                 f"Camera: {clean(r['camera_plan'])}." if r.get("camera_plan") else "",
                 f"Action: {clean(r['animation_requirements'])}." if r.get("animation_requirements") else "",
                 f"Lighting: {clean(r['lighting_plan'].split('| Palette:')[0])}." if r.get("lighting_plan") else "",
                 f"Effects and mood: {clean(r['vfx_requirements'].split('| Style:')[0])}." if r.get("vfx_requirements") else "",
                 f"Framing reference (from our reel study): {clean(st.get('shot_scale', ''))}; {clean(st.get('camera_angle', ''))}."
                 if st.get("shot_scale") else "",
                 f"Palette: {clean(st.get('palette', ''))}." if st.get("palette") else ""]
        text_for_who = " ".join([shot, r.get("animation_requirements", ""), r.get("required_assets", ""), t["title"]])
    else:
        app = clean(r["mahabharata_application"])
        parts = [f"Scene: a Mahabharata moment for {app}.",
                 f"Framing: {clean(r['shot_scale'])}; {clean(r['camera_angle'])}.",
                 f"Camera move to imply: {clean(r['camera_movement'])}.",
                 f"Lighting: {clean(r['lighting'])}.",
                 f"Palette: {clean(r['palette'])}.",
                 f"Atmosphere: {clean(r['atmosphere'])}.",
                 f"Effects: {clean(r['vfx_elements'])}.",
                 "Translate the framing, light and colour into our own Mahabharata scene; do not show the original "
                 "subject, location, people or any modern objects."]
        text_for_who = app
    heroes = who(text_for_who)
    cast = [f"{descriptor(h)}" for h in heroes if descriptor(h)]
    body = " ".join(p for p in parts if p)
    if cast:
        body += " Characters (keep exactly): " + " ".join(cast)
    return f"[{t['id']}] {ar}, 16K. {body} {HOUSE_RULES}"


# ---- 3D assets for TRELLIS.2 (props, architecture pieces, creatures; heroes already have rigs) ---------------------
ASSETS = [
    # weapons and hand props
    ("A001", "Gandiva bow", "Arjuna's great recurve bow, dark horn and wood limbs bound with gold bands, lotus-carved grip, a taut string, about 1.9 m tall"),
    ("A002", "Vijaya bow", "Karna's great bow, gold-sheathed recurved limbs with sun-ray engraving, red silk grip wrap, about 1.9 m tall"),
    ("A003", "Quiver with arrows", "tall cylindrical leather and bronze quiver with gold sun bands, full of fletched arrows with white feathers"),
    ("A004", "Divine arrow", "single long war arrow with a leaf-shaped gilded steel head, red and white fletching, engraved shaft"),
    ("A005", "Khanda sword", "straight double-edged khanda sword with a wide spatulate tip, basket hilt with a spike pommel, gold inlay"),
    ("A006", "Talwar sword", "curved Indian sword with a disc pommel and knuckle guard, damascus blade"),
    ("A007", "Ornate gada", "heavy golden war mace, a fluted lotus-bud head on a long shaft with twisted rope grip and gold rings"),
    ("A008", "Sudarshana chakra", "spinning divine discus with 108 serrated teeth, a lotus hub and fine engraved spokes, gold and blue-white"),
    ("A009", "Vasavi Shakti spear", "divine spear with a broad flame-shaped head of white-gold metal and a red tassel"),
    ("A010", "Trident", "tall iron trishula with three curved prongs and a small damaru drum tied below the head"),
    ("A011", "Panchajanya conch", "large white sacred conch shell with gold-capped mouth and a hanging silk tassel"),
    ("A012", "Round shield", "round bronze shield with a raised sun-boss and four studs, leather rim"),
    ("A013", "Brass diya lamp", "standing brass oil lamp, five-wick tiers on a tall stem with a peacock finial"),
    ("A014", "Mashal torch", "wooden war torch with an iron cage head wrapped in oiled cloth"),
    ("A015", "Brass kalash", "brass water pot with mango leaves and a coconut on top"),
    ("A016", "War drum", "large two-headed war drum (nagara) on a carved wooden stand, red and gold bands"),
    ("A017", "Dice board", "royal chaupar dice board of inlaid ivory and ebony on a low carved table with long dice"),
    ("A018", "Royal throne", "carved sandstone and gold lion throne with a tall back, cushions and a parasol stand"),
    ("A019", "Royal crown", "tall tiered conical kiritamukuta crown of gold with rubies and pearl strings"),
    ("A020", "Armour cuirass", "sculpted gold breastplate with a sun face, shoulder guards and a pearl hip chain, on its own"),
    # chariots, vehicles, banners
    ("A021", "Hero war chariot", "two-wheeled Indian war chariot with tall spoked wheels, a curved carved car, a canopy on posts and a tall flag pole, no horses"),
    ("A022", "Spoked chariot wheel", "single tall chariot wheel with 12 spokes, lotus hub, bronze rim with studs"),
    ("A023", "Broken chariot", "overturned wrecked war chariot with a snapped axle and one wheel stuck in mud"),
    ("A024", "Kapi-dhvaja banner", "tall war standard with a fierce monkey emblem in gold on a saffron pennant"),
    ("A025", "Sun banner", "tall war standard with an elephant-rope emblem on a deep red pennant and a gold finial"),
    ("A026", "War tent", "large royal war tent of red and saffron cloth with a gold finial and rope stays"),
    ("A027", "Palanquin", "covered royal palanquin with carved poles, silk curtains and gold canopy"),
    # animals and creatures
    ("A031", "War horse", "white Indian war horse in armour with gold bridle and a plumed headdress, standing"),
    ("A032", "War elephant", "armoured Indian war elephant with a howdah, gold forehead plate and tusk caps, standing"),
    ("A033", "Garuda", "giant eagle-man Garuda with huge golden wings spread, a hooked beak and a crown, original design"),
    ("A034", "Naga serpent", "giant cobra serpent with a five-hooded crown, emerald scales and gold jewelled hood"),
    ("A035", "Rakshasa warrior", "hulking forest rakshasa warrior with tusks, wild hair, bone and bronze armour, original design"),
    ("A036", "Peacock", "Indian peacock with its tail fan open"),
    ("A037", "Sacred cow", "white sacred cow with painted horns and a garland"),
    ("A038", "Deer", "golden spotted deer standing alert"),
    # architecture kit pieces
    ("A041", "Lotus pillar", "carved sandstone temple pillar with a lotus capital, bell bands and a square base, about 6 m"),
    ("A042", "Sabha pillar", "royal assembly hall pillar of white marble with gold bands and bracket figures"),
    ("A043", "Torana gate", "freestanding carved stone gateway arch with two pillars and three curved crossbeams with figures"),
    ("A044", "City gate", "massive fortified sandstone city gate with tall wooden doors with iron spikes and two guard towers"),
    ("A045", "Gate guardian statue", "colossal standing dvarapala guardian statue in bronze and sandstone, resting on a mace, original design"),
    ("A046", "Shikhara tower", "nagara temple tower, curved stacked tiers with an amalaka and a gold kalasha on top"),
    ("A047", "Gopuram", "tall tiered temple gateway tower crowded with carved figures, painted"),
    ("A048", "Mandapa", "open pillared pavilion with a stepped stone roof and carved ceiling"),
    ("A049", "Stepwell", "square stepwell with zigzag stone stairs descending to water, seen from above at an angle"),
    ("A050", "Palace balcony", "jharokha-free ancient sandstone balcony with carved railings and a canopy"),
    ("A051", "Battlement wall", "section of sandstone fort wall with crenellations and a walkway"),
    ("A052", "Fort tower", "round sandstone fort tower with a domed pavilion top"),
    ("A053", "Surya chakra window", "large round carved stone window lattice in the shape of a sun wheel"),
    ("A054", "Throne dais", "raised stepped marble platform with a carved backdrop wall for a throne"),
    ("A055", "Stone stairs", "wide ceremonial stone staircase with carved elephant balustrades"),
    ("A056", "Ghat steps", "river ghat stone steps with small shrines along them"),
    ("A057", "Village hut", "thatched mud hut with a wooden porch and clay pots"),
    ("A058", "Hermitage hut", "rishi's leaf-thatched hut with a sacred fire altar in front"),
    ("A059", "Fire altar", "square brick yajna fire altar with offerings around it"),
    ("A060", "Stone bridge", "arched stone bridge with carved parapets"),
    ("A061", "Ruined shrine", "small ruined stone shrine overgrown with roots and moss"),
    ("A062", "Broken pillar", "shattered stone pillar lying on its side with debris"),
    ("A063", "Colossal deity statue", "seated colossal stone deity statue with four arms, eyes closed, original design"),
    ("A064", "Lion statue", "gilded stone lion statue on a plinth"),
    ("A065", "Elephant statue", "carved stone elephant statue with raised trunk"),
    # nature
    ("A071", "Ancient banyan tree", "huge ancient banyan tree with hanging aerial roots and a broad canopy"),
    ("A072", "Shami tree", "gnarled old shami tree with twisted trunk and small leaves"),
    ("A073", "Peepal tree", "tall peepal tree with heart-shaped leaves"),
    ("A074", "Fallen mossy trunk", "fallen mossy tree trunk with ferns growing on it"),
    ("A075", "Fern clump", "dense clump of tall forest ferns"),
    ("A076", "Lotus pond plants", "cluster of lotus flowers and pads"),
    ("A077", "Rock ridge", "jagged sandstone rock outcrop"),
    ("A078", "Boulder set", "group of three weathered granite boulders"),
    ("A079", "Bamboo clump", "tall clump of bamboo stalks"),
    ("A080", "Kusha grass tuft", "tall wild grass tuft"),
    # battlefield dressing
    ("A081", "Arrow cluster", "cluster of arrows stuck in the ground at angles"),
    ("A082", "Fallen shields and spears", "pile of fallen shields, spears and a broken bow on the ground"),
    ("A083", "Battlefield debris", "scattered broken wheel spokes, cloth and planks"),
    ("A084", "Kaurava soldier", "Kaurava foot soldier in red and bronze armour with spear and shield, standing, original design"),
    ("A085", "Pandava archer", "Pandava foot archer in saffron and steel armour drawing a bow, original design"),
    ("A086", "Cavalry rider", "mounted cavalry warrior with a lance on an armoured horse"),
]


def asset_prompt(a):
    aid, name, desc = a
    return f"[{aid}] {name}: {desc}. {ASSET_RULES} {HOUSE_RULES}"


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    ts = targets.load()
    kf = [dict(id=i, kind=t["kind"], title=t["title"], aspect="16:9" if t["kind"] == "concept" else "9:16",
               agent=t["agent"], prompt=keyframe_prompt(t)) for i, t in sorted(ts.items())]
    assets = [dict(id=a[0], name=a[1], prompt=asset_prompt(a)) for a in ASSETS]
    data = dict(style_lock=STYLE_LOCK, house_rules=HOUSE_RULES, asset_rules=ASSET_RULES, keyframes=kf, assets=assets)
    (out / "prompts.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    md = ["# Concept rebuild keyframe prompts (Nano Banana 3)", "", "Gem instructions: " + STYLE_LOCK, ""]
    md += [f"## {k['id']} {k['title'][:80]}\n\n{k['prompt']}\n" for k in kf]
    (out / "KEYFRAMES.md").write_text("\n".join(md), encoding="utf-8")
    md = ["# TRELLIS.2 asset isolation prompts (Nano Banana 3)", ""]
    md += [f"## {a['id']} {a['name']}\n\n{a['prompt']}\n" for a in assets]
    (out / "ASSETS.md").write_text("\n".join(md), encoding="utf-8")
    print(len(kf), "keyframes,", len(assets), "assets ->", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "nb3")
