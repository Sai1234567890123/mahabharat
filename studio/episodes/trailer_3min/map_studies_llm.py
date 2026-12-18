"""Second, stricter mapping pass: Gemini (gemini-3-flash-preview on Vertex) reads each study's own text plus the
78-shot storyboard and decides BIG / SMALL / NOT USED with shots and a one-line reason. Batches of 20.
Overwrites study_usage.csv/.md and storyboard_with_studies.md (the keyword pass in map_studies.py was too loose).
"""
import csv, glob, json, os, re, shutil, subprocess, time, urllib.request, collections

H = os.path.dirname(os.path.abspath(__file__))
M = os.path.abspath(os.path.join(H, "..", "..", ".."))
YT = r"C:\Users\dharm\MahabharatBuild\youtube_demos\src\demos"
IG = os.path.join(M, "studio", "refs", "library", "03_concepts.csv")
PROJ = "project-af55d56b-c3c7-4bf5-af5"
URL = f"https://aiplatform.googleapis.com/v1/projects/{PROJ}/locations/global/publishers/google/models/gemini-3-flash-preview:generateContent"
sb = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))
SH = sb["shots"]
BOARD = "\n".join(f"{x['id']} [{x['act']}] {x['shot'][:140]} | cam: {x['cam']} | sound: {x['sound']}" for x in SH)

def token():
    g = shutil.which("gcloud") or shutil.which("gcloud.cmd")
    return subprocess.run([g, "auth", "print-access-token"], capture_output=True, text=True).stdout.strip()

TOK = [token(), time.time()]
def ask(prompt):
    for k in range(6):
        if time.time() - TOK[1] > 2400: TOK[:] = [token(), time.time()]
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
        try:
            r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), {
                "Authorization": "Bearer " + TOK[0], "x-goog-user-project": PROJ, "Content-Type": "application/json"}), timeout=240)
            j = json.loads(r.read())
            return json.loads(j["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:
            print("retry", k, str(e)[:120], flush=True); time.sleep(30 * (k + 1))
    raise SystemExit("gemini failed")

RULES = """You map film-craft studies onto a trailer storyboard. For EACH study decide:
- "BIG": the study directly shapes WHAT a shot shows or how it is staged (same subject, scene, character beat or set piece). List at most 4 shot ids it shapes most.
- "SMALL": the study contributes a technique applied to shots (camera move, lighting/grade, lens finish, transition, impact frame, pacing, sound, title card). List the shot ids it applies to (at most 8), or ["ALL"] if it is a global finishing/grade/edit rule for the whole trailer.
- "NOT_USED": no honest fit in a 3-minute storyboard animatic (e.g. a rigging, modelling or asset-pipeline technique, or a scene with no trailer beat). Give the reason and where it will be used instead (episodes, 3D production, etc.).
Be strict: do not call something BIG just because it mentions Kurukshetra or a character; the study's main idea must match the shot. "why" is one plain sentence naming the specific idea taken from the study.
Return JSON: [{"id": "...", "role": "BIG|SMALL|NOT_USED", "shots": ["TR0xx", ...], "why": "..."}] covering every study id given."""

def items():
    out = []
    for d in sorted(glob.glob(os.path.join(YT, "[0-9][0-9][0-9]_*"))):
        sid = os.path.basename(d); rd = os.path.join(d, "README.md")
        txt = open(rd, encoding="utf-8", errors="ignore").read() if os.path.exists(rd) else ""
        out.append(dict(source="YouTube", id="YT" + sid[:3], title=sid[4:].replace("_", " "), text=re.sub(r"\s+", " ", txt[:700])))
    for x in csv.DictReader(open(IG, encoding="utf-8-sig")):
        t = " | ".join(f"{k}: {x[k][:220]}" for k in ("concept_title", "original_shot_description", "story_purpose", "camera_plan", "lighting_plan", "vfx_requirements"))
        out.append(dict(source="Instagram", id=x["concept_id"], title=x["concept_title"][:100], text=t, refs=x["source_reference_ids"]))
    return out

def main():
    its = items(); res = {}
    cache = os.path.join(H, "study_usage_llm.json")
    if os.path.exists(cache): res = json.load(open(cache, encoding="utf-8"))
    todo = [i for i in its if i["id"] not in res]
    for b in range(0, len(todo), 20):
        batch = todo[b:b + 20]
        p = RULES + "\n\nSTORYBOARD (3-minute Mahabharat trailer):\n" + BOARD + "\n\nSTUDIES:\n" + "\n".join(f"[{i['id']}] {i['title']}: {i['text']}" for i in batch)
        for r in ask(p):
            if isinstance(r, dict) and r.get("id"): res[r["id"]] = r
        json.dump(res, open(cache, "w", encoding="utf-8"), indent=0)
        print("batch", b // 20 + 1, "of", (len(todo) + 19) // 20, flush=True)
    valid = {x["id"] for x in SH}
    rows = []
    for i in its:
        r = res.get(i["id"], {"role": "NOT_USED", "shots": [], "why": "not classified"})
        role = r.get("role", "NOT_USED").replace("_", " ")
        sh = r.get("shots") or []
        sh = ["ALL"] if "ALL" in sh else [s for s in sh if s in valid]
        rows.append(dict(source=i["source"], id=i["id"], title=i["title"], role=role, shots=" ".join(sh), why=r.get("why", ""), refs=i.get("refs", "")))
    with open(os.path.join(H, "study_usage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "id", "title", "role", "shots", "why", "refs"]); w.writeheader(); w.writerows(rows)
    cnt = collections.Counter((r["source"], r["role"]) for r in rows)
    with open(os.path.join(H, "study_usage.md"), "w", encoding="utf-8") as f:
        f.write("# Where every study is used in the 3-minute trailer\n\n"
                "BIG = the study shapes what a shot shows or how it is staged. SMALL = a camera, grade, lens, transition, "
                "timing or sound rule applied to shots (ALL = the whole trailer). NOT USED = no honest trailer fit; the reason "
                "says where it goes instead.\n\n| Source | BIG | SMALL | NOT USED | Total |\n|---|---|---|---|---|\n")
        for src in ("YouTube", "Instagram"):
            n = [cnt[(src, r)] for r in ("BIG", "SMALL", "NOT USED")]
            f.write(f"| {src} | {n[0]} | {n[1]} | {n[2]} | {sum(n)} |\n")
        for src in ("YouTube", "Instagram"):
            for role in ("BIG", "SMALL", "NOT USED"):
                sel = [r for r in rows if r["source"] == src and r["role"] == role]
                f.write(f"\n## {src}: {role} ({len(sel)})\n\n| Id | Study | Shots | Why |\n|---|---|---|---|\n")
                for r in sel:
                    f.write(f"| {r['id']} | {r['title']} | {r['shots']} | {r['why']} |\n")
    per = collections.defaultdict(lambda: {"BIG": [], "SMALL": []})
    glob_small = [r["id"] for r in rows if r["shots"] == "ALL"]
    for r in rows:
        for s in r["shots"].split():
            if s != "ALL" and r["role"] in per[s]: per[s][r["role"]].append(r["id"])
    with open(os.path.join(H, "storyboard_with_studies.md"), "w", encoding="utf-8") as f:
        f.write(f"# 3-minute trailer: which studies shape each shot\n\nGlobal rules on every shot ({len(glob_small)}): {', '.join(glob_small)}\n\n"
                "| Shot | In | What we see | BIG | SMALL |\n|---|---|---|---|---|\n")
        for x in SH:
            f.write(f"| {x['id']} | {x['t0']:.1f}s | {x['shot'][:90]} | {', '.join(per[x['id']]['BIG'])} | {', '.join(per[x['id']]['SMALL'])} |\n")
    print(cnt)

if __name__ == "__main__":
    main()
