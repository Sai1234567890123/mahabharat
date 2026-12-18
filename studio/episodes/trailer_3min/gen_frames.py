"""Generate the NB3 concept frame for every storyboard shot with src == "new".
python -I gen_frames.py [TR001 TR002 ...]   (skips frames that already exist; logs to gen_log.csv)
Refs: locked web-series hero set for krishna/arjuna/karna (bible), else the cast c1 concept front.
"""
import csv, json, os, subprocess, sys, time

H = os.path.dirname(os.path.abspath(__file__))
M = os.path.abspath(os.path.join(H, "..", "..", ".."))
CAST = os.path.join(M, "studio", "cast")
FUSE = os.path.join(M, "tools", "cast_refs", "nb3_fuse.py")
OUT = os.path.join(H, "frames"); os.makedirs(OUT, exist_ok=True)
LOCKED = {"krishna": "krishna/web/close_v2.png", "arjuna": "arjuna/web/close_v4.png", "karna": "karna/web/close_v1.png"}

STYLE = ("Classical academic oil painting of an Indian epic, painted-3D web-series look: realistic anatomy and faces, "
         "soft broad painted value shapes with a slight brush texture on cloth and skin, crisp silhouettes, painted matte "
         "skies with visible brushwork, warm low-sun gold key light (#FFC27A) against cool blue shadow and fill (#3E5A86), "
         "deeply carved gold armour and chariots with black enamel inlay, saturated silk cloth, atmospheric haze in layers, "
         "cinematic wide lens, 16:9 frame composed for a 2.39:1 letterbox with the subject inside the centre 9:16 band. "
         "Glow and bloom only on energy, sun and fire, never on skin or armour. Vedic-era material culture: no stirrups, "
         "no stone idols, no Western fantasy armour. Original characters. No text, no letters, no logos, no watermark, no "
         "captions, no borders. No gore, no wounds, no blood. No flat cartoon, no cel shading, no plastic 3D look, no real "
         "actor likeness.")

def refs_for(chars):
    out = []
    for c in [x for x in chars.split(",") if x][:4]:
        p = os.path.join(CAST, LOCKED[c]) if c in LOCKED else os.path.join(CAST, c, "model", "tripo_in", "c1_concept", f"{c}_c1_front.png")
        if os.path.exists(p): out.append((c, p))
    return out

def prompt_for(x, refs):
    p = [STYLE, "", f"SHOT: {x['shot']}", f"CAMERA: {x['cam']}."]
    if refs:
        names = ", ".join(f"image {i+1} = {c}" for i, (c, _) in enumerate(refs))
        p.append(f"CHARACTER DESIGN REFERENCES ({names}): keep each character's face, hair, crown, costume, jewellery and "
                 "colours exactly as in their reference, but repose, relight and paint them into this scene; the "
                 "references are our own character sheets.")
    if "bhishma" in x["chars"] and "Young Devavrata" in x["shot"]:
        p.append("Bhishma is shown young here (about 25, dark hair and dark short beard), same costume colours.")
    p.append("One single cinematic frame, landscape 16:9.")
    return "\n".join(p)

def main():
    sb = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))
    only = set(sys.argv[1:])
    logp = os.path.join(H, "gen_log.csv"); new = not os.path.exists(logp)
    lf = open(logp, "a", newline="", encoding="utf-8"); w = csv.writer(lf)
    if new: w.writerow(["time", "shot", "out", "refs", "result", "seconds"])
    for x in sb["shots"]:
        if x["src"] != "new" or (only and x["id"] not in only): continue
        out = os.path.join(OUT, f"{x['id']}_v1.png")
        if os.path.exists(out): continue
        refs = refs_for(x["chars"])
        pf = os.path.join(OUT, f"{x['id']}_prompt.txt")
        open(pf, "w", encoding="utf-8").write(prompt_for(x, refs))
        t = time.time()
        r = subprocess.run([sys.executable, "-I", FUSE, "--out", out, "--aspect", "16:9", "--prompt-file", pf, "--refs"] + [p for _, p in refs],
                           capture_output=True, text=True)
        ok = os.path.exists(out)
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), x["id"], out if ok else "", ";".join(c for c, _ in refs),
                    "ok" if ok else ("fail: " + (r.stderr or r.stdout)[-200:].replace("\n", " ")), round(time.time() - t)])
        lf.flush(); print(x["id"], "ok" if ok else "FAIL", round(time.time() - t), flush=True)
        time.sleep(8)
    print("ALL_FRAMES_DONE")

if __name__ == "__main__":
    main()
