"""Map every YouTube study (150 videos, demo folders 002-151) and every Instagram concept (03_concepts.csv)
to the 3-minute trailer storyboard: BIG use (the study shapes what a shot shows), SMALL use (a camera, grade,
transition, timing or sound rule applied to shots), or NOT USED (with the reason).
Method: keyword rules over each study's own text (demo README first paragraph; concept title, description, purpose,
camera, lighting, VFX), reviewed by hand for the subject rules. Writes study_usage.csv and study_usage.md, and the
per-shot roll-up storyboard_with_studies.md.
"""
import csv, json, os, re, glob, collections

H = os.path.dirname(os.path.abspath(__file__))
M = os.path.abspath(os.path.join(H, "..", "..", ".."))
YT = r"C:\Users\dharm\MahabharatBuild\youtube_demos\src\demos"
IG = os.path.join(M, "studio", "refs", "library", "03_concepts.csv")
sb = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))
SH = sb["shots"]

def ids(pred): return [x["id"] for x in SH if pred(x)]
def has(*w): return lambda x: any(k in (x["shot"] + " " + x["tags"] + " " + x["chars"]).lower() for k in w)

# subject rules -> BIG (pattern, shots, why)
BIG = [
 (r"vishva|vishwaroop|virat|cosmic form|divine form|many[- ]arm|multi[- ]arm|thousand suns", ids(has("cosmic form", "divine form")), "Vishvarupa staging: colossal form vs tiny Arjuna/court, locked frontal frame"),
 (r"chakravy|wheel formation|abhimanyu", ids(has("chakravyuha", "abhimanyu")), "Chakravyuha spiral and Abhimanyu's last stand"),
 (r"\bdice|dyut|shakuni|gaming hall|pasa", ids(has("dice", "shakuni", "loses everything")), "dice game beats"),
 (r"sabha|court|throne|royal hall|assembly", ids(has("sabha", "court rises", "throne")), "sabha staging and symmetry"),
 (r"conch|shankha|panchajanya|devadatta|paundra", ids(has("conch")), "conch roll and Krishna's conch rhyme"),
 (r"bhishma|bed of arrows|sharashayya|devavrata|oath|vow", ids(has("bhishma", "vow")), "Bhishma's vow and the bed of arrows"),
 (r"ghatotkach|rakshasa|night[- ]battle|night raid|ashwattham|ashvattham|torch|campfire|nocturnal|moonlight", ids(has("night", "torch", "ghatotkacha", "ashwatthama")), "night battle and torchlight beats"),
 (r"karna|surya|sun[- ]?(halo|god|disc)|kavacha|kundala|vasavi", ids(has("karna")), "Karna's arc: sun halo, armour gift, Vasavi, sinking wheel"),
 (r"draupadi|yajna|fire altar|swayamvara|agni", ids(has("draupadi", "yajna", "swayamvara")), "Draupadi's fire, vow and the swayamvara"),
 (r"hastinap|indraprastha|maya ?sabha|palace|citadel|rampart|gopuram|city establishing|terrace", ids(has("hastinapur", "maya sabha", "palace")), "painted-world establishing shots"),
 (r"forest|exile|vana|himalay|snow|penance|tapas|pashupat", ids(has("forest", "himalayan", "penance")), "exile and Arjuna's penance"),
 (r"gita|chariot.*krishna|krishna.*chariot|time[- ]stop|frozen", ids(has("time stops", "frozen", "gita", "turns on the chariot")), "Gita time-stop on the chariot"),
 (r"chariot|horse|cavalry|elephant", ids(has("chariot", "horses")), "chariot and mount staging"),
 (r"arrow|astra|archer|bow|volley|anjalika|gandiva|brahmastra", ids(has("arrow", "bow", "gandiva", "anjalika")), "archery, astra and arrow-storm shots"),
 (r"army|armies|crowd|formation|battlefield|kurukshetra|war[- ]camp|troops", ids(has("armies", "kurukshetra", "battlefield")), "army scale and battlefield wides"),
 (r"mace|gada|duryodhana|bhima", ids(has("mace", "bhima", "duryodhana")), "Bhima/Duryodhana beats and the mace duel"),
 (r"kunti|gandhari|dhritarashtra|mother|grief|mourning|stri parva|lament", ids(has("kunti", "gandhari", "dhritarashtra")), "family and grief beats (serial-style)"),
 (r"krishna|flute|bansuri|raas|peacock", ids(has("krishna")), "Krishna's beats and the closing flute rhyme"),
 (r"drona|guru|gurukul|archery test|bird", ids(has("drona", "bird")), "Drona's test and Drona's end"),
 (r"river|ganga|ghat|basket", ids(has("river", "ganga", "basket")), "river beats (Kunti's basket, Karna and Kunti)"),
]
# technique rules -> SMALL (pattern, shots, why)
SMALL = [
 (r"impact frame|smear|speed line|anime|hit[- ]?stop|negative|invert|whiteout|flash frame", ids(lambda x: x["src"] == "impact"), "impact/negative/whiteout frames"),
 (r"speed ramp|slow[- ]?mo|time[- ]?slow|ramp", ids(has("slow motion", "speed ramp", "time stops")), "speed ramps and slow motion"),
 (r"title|card|credit|poster|key ?art|logo|lower[- ]third|typograph|text", ids(lambda x: x["src"].startswith("card") or "place card" in x["tags"]), "title and place cards"),
 (r"yantra|mandala|lotus|sacred geometry|line[- ]art", ids(lambda x: x["src"] == "yantra" or "sacred" in x["tags"]), "sacred-geometry opener and transitions"),
 (r"halation|grain|bloom|flare|lens|chromatic|vignette|film look", [x["id"] for x in SH], "finishing pass on every shot"),
 (r"dust|haze|atmosph|smoke|fog|mist|volumetric|god ?rays|light shaft", ids(lambda x: x["act"].startswith(("4", "5")) or "haze" in x["shot"]), "atmosphere layers on war and world shots"),
 (r"close[- ]?up|portrait|face|expression|eyes|tear|emotion|micro", ids(lambda x: "close-up" in x["cam"].lower() or "ecu" in x["cam"].lower()), "character close-ups"),
 (r"colou?r script|palette|grade|lut|rim light|key light|lighting|value", [x["id"] for x in SH], "act-by-act palette and lighting"),
 (r"pacing|rhythm|edit|cut|montage|transition|hook|beat|structure|retention|first 15", ids(lambda x: x["act"].startswith(("0", "5", "7"))), "edit structure, hook and montage rhythm"),
 (r"sound|music|score|drum|vo\b|voice|narrat|silence|audio", [x["id"] for x in SH if x["vo"] or "silence" in x["sound"].lower()], "sound, VO and the silence drop"),
 (r"silhouette", ids(has("silhouette")), "silhouette reads"),
 (r"scale|tiny figure|colossal|epic wide|matte|parallax|2\.5d|projection|backdrop|painted (sky|background)", ids(has("extreme wide", "tiny", "colossal", "painted world")), "scale and painted-backdrop wides"),
 (r"crane|orbit|push[- ]in|dolly|tracking|top[- ]down|overhead|dutch|whip|handheld|camera", ids(lambda x: x["cam"] != ""), "camera moves"),
 (r"symmetr|locked|sacred frame", ids(lambda x: "symmetr" in x["cam"].lower() or "locked" in x["cam"].lower()), "locked symmetrical sacred frames"),
 (r"fire|flame|ember|spark|lightning|energy|glow", ids(has("fire", "lightning", "light", "blaz")), "2D energy FX look"),
]
PIPE = re.compile(r"rig|retarget|mocap|topolog|uv\b|unwrap|bake|lod|nanite|shader graph|modell?ing|sculpt|blockout|mesh|audit|"
                  r"pipeline|metahuman|weight|skin(ning)?|naming|export|import|render farm|queue|budget|picker|kit", re.I)

def classify(text):
    big = [(sh, why) for pat, sh, why in BIG if re.search(pat, text, re.I) and sh]
    small = [(sh, why) for pat, sh, why in SMALL if re.search(pat, text, re.I) and sh]
    if big:
        shots = sorted({s for sh, _ in big for s in sh})
        return "BIG", shots, "; ".join(dict.fromkeys(w for _, w in big)) + ("" if not small else " (+ " + "; ".join(dict.fromkeys(w for _, w in small)) + ")")
    if small:
        shots = sorted({s for sh, _ in small for s in sh})
        return "SMALL", shots, "; ".join(dict.fromkeys(w for _, w in small))
    if PIPE.search(text):
        return "NOT USED", [], "production pipeline technique (rigging, modelling, assets, render ops): applies when the shots are built in 3D, not to the storyboard"
    return "NOT USED", [], "episode-specific scene or look with no beat in the trailer; kept for the episodes"

rows = []
for d in sorted(glob.glob(os.path.join(YT, "[0-9][0-9][0-9]_*"))):
    sid = os.path.basename(d); rd = os.path.join(d, "README.md")
    txt = open(rd, encoding="utf-8", errors="ignore").read() if os.path.exists(rd) else sid
    head = re.sub(r"\s+", " ", txt[:900])
    role, shots, why = classify(sid.replace("_", " ") + " " + head)
    rows.append(dict(source="YouTube", id=sid[:3], title=sid[4:].replace("_", " "), role=role, shots=" ".join(shots), why=why))
for x in csv.DictReader(open(IG, encoding="utf-8-sig")):
    text = " ".join(x[k] for k in ("concept_title", "original_shot_description", "story_purpose", "camera_plan", "lighting_plan", "vfx_requirements", "scene"))
    role, shots, why = classify(text)
    rows.append(dict(source="Instagram", id=x["concept_id"], title=x["concept_title"][:90], role=role, shots=" ".join(shots), why=why,
                     refs=x["source_reference_ids"]))

with open(os.path.join(H, "study_usage.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["source", "id", "title", "role", "shots", "why", "refs"]); w.writeheader(); w.writerows(rows)

def short(sh):
    s = sh.split()
    return s[0] if len(s) == 1 else (f"{len(s)} shots ({s[0]}..{s[-1]})" if len(s) > 4 else " ".join(s))
cnt = collections.Counter((r["source"], r["role"]) for r in rows)
with open(os.path.join(H, "study_usage.md"), "w", encoding="utf-8") as f:
    f.write("# Where every study is used in the 3-minute trailer\n\n")
    f.write("BIG = the study shapes what a shot shows. SMALL = a camera, grade, transition, timing or sound rule applied to shots. "
            "NOT USED = no trailer beat for it (reason given); those stay for the episodes.\n\n| Source | BIG | SMALL | NOT USED | Total |\n|---|---|---|---|---|\n")
    for src in ("YouTube", "Instagram"):
        n = [cnt[(src, r)] for r in ("BIG", "SMALL", "NOT USED")]
        f.write(f"| {src} | {n[0]} | {n[1]} | {n[2]} | {sum(n)} |\n")
    for src in ("YouTube", "Instagram"):
        f.write(f"\n## {src}\n\n| Id | Study | Use | Shots | Why |\n|---|---|---|---|---|\n")
        for r in rows:
            if r["source"] == src:
                f.write(f"| {r['id']} | {r['title']} | {r['role']} | {short(r['shots'])} | {r['why']} |\n")
# per-shot roll-up: BIG studies first
per = collections.defaultdict(lambda: {"BIG": [], "SMALL": []})
for r in rows:
    for s in r["shots"].split():
        if r["role"] in ("BIG", "SMALL"): per[s][r["role"]].append(("YT" if r["source"] == "YouTube" else "") + r["id"])
with open(os.path.join(H, "storyboard_with_studies.md"), "w", encoding="utf-8") as f:
    f.write("# 3-minute trailer: which studies shape each shot\n\n| Shot | What we see | BIG studies | SMALL studies (count) |\n|---|---|---|---|\n")
    for x in SH:
        b = per[x["id"]]["BIG"]; sm = per[x["id"]]["SMALL"]
        f.write(f"| {x['id']} | {x['shot'][:80]} | {', '.join(b[:12])}{' +%d' % (len(b)-12) if len(b) > 12 else ''} | {len(sm)} |\n")
print(cnt)
