"""Pass 2 (sai: "use them all, mix 4-5 concepts into one"): no study is left unused.
Every NOT_USED study from pass 1 is either mixed into an existing shot (with the specific idea it adds) or grouped
4-5 at a time into NEW shots. New shots are inserted into the storyboard (storyboard_v1.json is kept), the total
stays within 3:30-4:00, then study_usage.* is rebuilt by map_studies_llm.py's writer.
"""
import json, os, shutil, collections
import map_studies_llm as m1

H = os.path.dirname(os.path.abspath(__file__))
CAST = sorted(d for d in os.listdir(os.path.join(m1.M, "studio", "cast"))
              if os.path.exists(os.path.join(m1.M, "studio", "cast", d, "model", "tripo_in", "c1_concept", f"{d}_c1_front.png")))

def main():
    res = json.load(open(os.path.join(H, "study_usage_llm.json"), encoding="utf-8"))
    its = {i["id"]: i for i in m1.items()}
    left = [i for k, i in its.items() if res.get(k, {}).get("role", "NOT_USED") == "NOT_USED"]
    v1 = os.path.join(H, "storyboard_v1.json")
    if not os.path.exists(v1): shutil.copy(os.path.join(H, "storyboard.json"), v1)
    sb = json.load(open(v1, encoding="utf-8")); SH = sb["shots"]
    print("left", len(left))
    new_shots, assigns = [], []
    for b in range(0, len(left), 40):
        batch = left[b:b + 40]
        board = "\n".join(f"{x['id']} [{x['act']}] {x['dur']}s {x['shot'][:120]}" for x in SH + new_shots)
        p = f"""You are the trailer director. The user wants EVERY study used in the Mahabharat trailer, with 4-5 study ideas mixed into each shot.
These studies were not used yet. For each one, either:
 (a) ASSIGN it to an existing shot id where its idea can honestly be mixed in (staging, camera, lighting, FX, edit, sound,
     or for a pipeline/rigging/modelling technique: how that shot will be built in 3D), role BIG if it shapes what the shot shows, else SMALL; or
 (b) group 4-5 related studies into a NEW shot that fits the trailer's story (Mahabharata: bloodline, dice, warning, war, fall of Karna),
     placed after an existing shot id in the right act. New shots: 1-3 s each; all new shots together in this batch at most 18 s.
Rules: no gore or wounds; no text in frame; Krishna is blue-skinned; Vedic-era culture; characters only from this list: {', '.join(CAST)}.
Every study id given must appear exactly once, either in "assign" or in one new shot's "studies".
Return JSON: {{"assign": [{{"id": "...", "shot": "TRxxx", "role": "BIG|SMALL", "why": "one sentence naming the idea used"}}],
 "new_shots": [{{"after": "TRxxx", "dur": 2.0, "act": "<copy the act label of the shot it follows>", "shot": "what we see, one or two vivid sentences",
 "chars": "comma ids or empty", "cam": "camera", "sound": "sound", "studies": ["id", ...], "why": "how the 4-5 studies combine here"}}]}}

STORYBOARD:
{board}

STUDIES:
""" + "\n".join(f"[{i['id']}] {i['title']}: {i['text'][:500]}" for i in batch)
        out = m1.ask(p)
        for a in out.get("assign", []): assigns.append(a)
        for n in out.get("new_shots", []):
            n["id"] = f"TR{101 + len(new_shots)}"; new_shots.append(n)
        print("pass2 batch", b // 40 + 1, flush=True)
    # merge: insert new shots after their anchors (chain after other new shots with the same anchor)
    valid = {x["id"] for x in SH}
    order = list(SH)
    for n in new_shots:
        anc = n.get("after") if n.get("after") in valid | {s["id"] for s in order} else SH[-8]["id"]
        k = max(i for i, s in enumerate(order) if s["id"] == anc or s.get("_anchor") == anc)
        n["_anchor"] = anc
        x = dict(dur=float(min(3.0, max(1.0, n.get("dur", 2.0)))), act=n.get("act") or order[k]["act"], src="new", shot=n["shot"],
                 chars=",".join(c for c in n.get("chars", "").replace(" ", "").split(",") if c in CAST), cam=n.get("cam", ""),
                 sound=n.get("sound", ""), vo="", tags="v2 mix: " + " ".join(n.get("studies", [])), id=n["id"], _anchor=anc)
        order.insert(k + 1, x)
    t = 0.0
    for x in order:
        x.pop("_anchor", None); x["t0"] = round(t, 3); t += x["dur"]; x["t1"] = round(t, 3)
    sb2 = dict(sb, title="Mahabharat trailer v2 (all studies)", duration=round(t, 3), shots=order)
    json.dump(sb2, open(os.path.join(H, "storyboard.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    # fold pass-2 decisions back into the pass-1 cache so the writer shows every study
    for a in assigns:
        if a.get("id") in res: res[a["id"]] = dict(id=a["id"], role=a.get("role", "SMALL"), shots=[a.get("shot")], why="(pass 2) " + a.get("why", ""))
    for n in new_shots:
        for sid in n.get("studies", []):
            if sid in res: res[sid] = dict(id=sid, role="BIG", shots=[n["id"]], why=f"(pass 2, new shot {n['id']} mixes {len(n['studies'])} studies) " + n.get("why", ""))
    json.dump(res, open(os.path.join(H, "study_usage_llm.json"), "w", encoding="utf-8"), indent=0)
    print("new shots", len(new_shots), "assigned", len(assigns), "total", round(t, 1), "s")

if __name__ == "__main__":
    main()
    m1.SH[:] = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))["shots"]
    m1.BOARD = ""  # writer only
    m1.main()
