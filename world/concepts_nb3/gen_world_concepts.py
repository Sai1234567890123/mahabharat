#!/usr/bin/env python3
"""Paint world concept images with Nano Banana 3 (Vertex AI), with a hard cost cap.

Same route as studio/tools/iterate_keyframes.py: model gemini-nano-banana-3, global endpoint, project cs-project-07zg2j2c
only (enforced). Reads prompts from prompts_worlds.json. Only sai's own concept paintings and our own renders are sent as
references. No judge model in this script: sai reviews the contact sheet.

  python world/concepts_nb3/gen_world_concepts.py --dry-run
  python world/concepts_nb3/gen_world_concepts.py --worlds VYC,KNV --out "C:\\Users\\dharm\\Downloads\\conceptartmahabharat"

Needs `gcloud auth application-default login` on the machine that runs it. Stops before a call that would cross --cap-inr.
Ledger: <out>/ledger.json (every image, cost, and the running total).
"""
import argparse, base64, json, pathlib, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJECT = "cs-project-07zg2j2c"
MODEL = "gemini-nano-banana-3"
PAINT_USD = {"1K": 0.0336, "2K": 0.0504, "4K": 0.113}  # list prices as in studio/tools/iterate_keyframes.py; check the bill
USD_INR = 90.0
REFS = ["studio/refs/concept/concept_26.jpeg", "studio/refs/concept/concept_34.jpeg", "studio/refs/concept/concept_42.jpeg",
        "studio/refs/concept/concept_50.jpeg", "studio/refs/concept/concept_53.jpeg", "studio/refs/concept/concept_46.jpeg"]
MAX_REFS = 14  # Nano Banana 3 accepts up to 14 reference images per request


def token():
    return subprocess.run(["gcloud", "auth", "application-default", "print-access-token"], capture_output=True,
                          text=True, check=True).stdout.strip()


def mime(p):
    return "image/png" if p.lower().endswith(".png") else "image/jpeg"


def paint(prompt, refs, tok, size, thinking):
    parts = []
    for r in refs:
        parts.append({"inline_data": {"mime_type": mime(r), "data": base64.b64encode((ROOT / r).read_bytes()).decode()}})
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "16:9", "imageSize": size}}}
    if thinking:
        # field name to confirm on the one-image test; the run stops if the API rejects it
        body["generationConfig"]["thinkingConfig"] = {"thinkingLevel": thinking}
    url = (f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/"
           f"{MODEL}:generateContent")
    for i in range(4):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
            "Authorization": f"Bearer {tok}", "Content-Type": "application/json", "x-goog-user-project": PROJECT})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                res = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < 3:
                time.sleep(20 * (2 ** i)); continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:400]}")
    for c in res.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p:
                return base64.b64decode(p["inlineData"]["data"])
    raise RuntimeError("no image returned: " + json.dumps(res)[:400])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", default="VYC,KNV")
    ap.add_argument("--out", default=str(ROOT / "world/concepts_nb3/out"))
    ap.add_argument("--cap-inr", type=float, default=1600.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--project", default=PROJECT)
    ap.add_argument("--size", default="2K", choices=list(PAINT_USD))
    ap.add_argument("--thinking", default="", help="e.g. HIGH; empty = off")
    ap.add_argument("--test-one", action="store_true", help="paint only the first image, to check fields and cost")
    a = ap.parse_args()
    if a.project != PROJECT:
        sys.exit(f"refused: only {PROJECT} is allowed")
    data = json.loads((HERE / "prompts_worlds.json").read_text(encoding="utf-8"))
    style, rules = data["style"], data["rules"]
    out = pathlib.Path(a.out)
    led_p = out / "ledger.json"
    led = json.loads(led_p.read_text()) if led_p.exists() and not a.dry_run else {"images": [], "spent_inr": 0.0}
    per = PAINT_USD[a.size] * USD_INR
    todo = [(w, p) for w in a.worlds.split(",") for p in data["worlds"][w]["prompts"]]
    print(f"{len(todo)} images, about Rs {per:.1f} each, estimate Rs {len(todo) * per:.0f}, cap Rs {a.cap_inr:.0f}")
    if a.dry_run:
        return
    if a.test_one:
        todo = todo[:1]
    tok = token()
    out.mkdir(parents=True, exist_ok=True)
    for w, p in todo:
        name = f"{w}_{p['code']}.png"
        dest = out / w / name
        if dest.exists():
            continue
        if led["spent_inr"] + per > a.cap_inr:
            print(f"cap reached at Rs {led['spent_inr']:.0f}; stopping before {name}"); break
        refs = (data["worlds"][w].get("refs", []) + REFS)[:MAX_REFS]
        png = paint(f"{style}\n\n{p['text']}\n\n{rules}", refs, tok, a.size, a.thinking)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(png)
        led["spent_inr"] += per
        led["images"].append({"file": str(dest), "world": w, "code": p["code"], "size": a.size, "refs": len(refs),
                              "thinking": a.thinking, "cost_inr": round(per, 2)})
        led_p.write_text(json.dumps(led, indent=2))
        print(f"{name} done. Running cost about Rs {led['spent_inr']:.0f}")
    print(f"done: {len(led['images'])} images, about Rs {led['spent_inr']:.0f}")


if __name__ == "__main__":
    main()
