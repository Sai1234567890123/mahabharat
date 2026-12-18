"""Scaffold per-shot folders + work logs for an episode, after study 121 (Austin McConnell, 'Atlas' in 1,506 days).

His file rules: pre-production / production / post-production; one folder per scene; a thorough text log in every
folder; renders as image sequences per shot; shot folders named so a human recognises them (he switched from bare
numbers to scene + first words of the line). Our shots have ids (S01..S12) and one action each, so we name
folders '<id>_<first words of the action>'.

Plain Python 3, no Blender needed. Writes nothing into the repo; point --root at sai's build folder.
  python scaffold_shots.py --shots <repo>\\studio\\episodes\\s1e01_the_scribe\\sc01\\shots.json --root C:\\Users\\dharm\\MahabharatBuild\\s1e01
"""
import json, re, argparse, pathlib, datetime

ap = argparse.ArgumentParser()
ap.add_argument("--shots", required=True)
ap.add_argument("--root", required=True)
ap.add_argument("--words", type=int, default=4)
a = ap.parse_args()

data = json.load(open(a.shots, encoding="utf-8"))
root = pathlib.Path(a.root)
for top in ("01_preproduction", "02_production", "03_post"):
    (root / top).mkdir(parents=True, exist_ok=True)

def slug(text, n):
    words = re.sub(r"@\w+", lambda m: m.group(0)[1:], text)          # '@vyasa' -> 'vyasa'
    words = re.findall(r"[A-Za-z]+", words.lower())
    stop = {"a", "an", "the", "in", "of", "on", "and", "his", "her", "to", "at", "by", "with"}
    return "_".join([w for w in words if w not in stop][:n])

today = datetime.date.today().isoformat()
for s in data["shots"]:
    name = f"{s['id']}_{slug(s['action'], a.words)}"
    prod = root / "02_production" / f"scene{s['scene']}" / name
    post = root / "03_post" / f"scene{s['scene']}" / name / "frames"
    for d in (prod / "blend", prod / "fx", prod / "audio", post):
        d.mkdir(parents=True, exist_ok=True)
    log = prod / "LOG.md"
    if not log.exists():                                              # never overwrite a log with work in it
        log.write_text(
            f"# {s['id']} work log\n\n"
            f"- Shot: {s['dur']} s, grade {s.get('grade', '?')}, {s['camera']}\n"
            f"- One action: {s['action']}\n- Sound: {s['sound']}\n\n"
            "Write full sentences. Say what was done, what is broken, and the exact next step, so that anyone\n"
            "(or you in three months) can pick this up without guessing.\n\n"
            f"| Date | What I did | State now | Next step |\n|---|---|---|---|\n| {today} | folder created | empty | block on twos |\n",
            encoding="utf-8")
    print("ok", prod.relative_to(root))
print("Render frames go to 03_post/scene<NN>/<shot>/frames/####.png (image sequences, never a single video).")
