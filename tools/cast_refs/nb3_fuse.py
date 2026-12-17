"""Call GCP Vertex AI Nano Banana (gemini-3.1-flash-image / gemini-3-pro-image-preview)
with multi-image reference conditioning to generate production-grade 3D PBR character turnarounds.

Usage:
  python gcp_nb3_fuse.py --out <out.png> --refs img1.jpg img2.jpg ... --prompt-file prompt.txt
"""
import argparse
import base64
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

PROJECT = "project-af55d56b-c3c7-4bf5-af5"
LOCATION = "global"
DEFAULT_MODELS = [
    "gemini-nano-banana-3",
    "gemini-3.1-flash-image",
]


def get_token():
    gcloud = shutil.which("gcloud") or shutil.which("gcloud.cmd") or "gcloud"
    env = os.environ.copy()
    env["CLOUDSDK_METRICS_ENVIRONMENT"] = "antigravity"
    # Use active gcloud user token first
    for args in (
        [gcloud, "auth", "print-access-token"],
        [gcloud, "auth", "application-default", "print-access-token"],
    ):
        r = subprocess.run(args, capture_output=True, text=True, env=env)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    sys.exit("ERROR: Could not obtain GCP access token")


def mime_of(p: pathlib.Path) -> str:
    ext = p.suffix.lower()
    if ext == ".png":
        return "image/png"
    if ext == ".webp":
        return "image/webp"
    return "image/jpeg"


def call_vertex(model: str, tok: str, prompt: str, refs: list[pathlib.Path], aspect: str):
    parts = [
        {"inline_data": {"mime_type": mime_of(r), "data": base64.b64encode(r.read_bytes()).decode()}}
        for r in refs
    ]
    parts.append({"text": prompt})
    gen_cfg = {"responseModalities": ["IMAGE"]}
    if aspect:
        gen_cfg["imageConfig"] = {"aspectRatio": aspect}
    url = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/{LOCATION}/publishers/google/models/{model}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": gen_cfg}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json",
            "x-goog-user-project": PROJECT,
        },
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--refs", nargs="*", default=[])
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--aspect", default="3:4")
    ap.add_argument("--model", default="")
    args = ap.parse_args()

    tok = get_token()
    prompt = pathlib.Path(args.prompt_file).read_text(encoding="utf-8").strip()
    refs = [pathlib.Path(r) for r in args.refs]
    models = [args.model] if args.model else DEFAULT_MODELS

    last_err = None
    for m in models:
        for attempt in range(1, 9):
            try:
                print(f"Trying Vertex AI model={m} with {len(refs)} refs (attempt {attempt})...", flush=True)
                res = call_vertex(m, tok, prompt, refs, args.aspect)
                imgs = [
                    p for c in res.get("candidates", [])
                    for p in c.get("content", {}).get("parts", [])
                    if "inlineData" in p
                ]
                if not imgs:
                    print(f"  model={m} returned no image: {json.dumps(res)[:600]}")
                    break
                out = pathlib.Path(args.out)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(base64.b64decode(imgs[0]["inlineData"]["data"]))
                print(f"SUCCESS model={m} -> {out} ({out.stat().st_size:,} bytes) usage={res.get('usageMetadata')}")
                return
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")[:500]
                print(f"  model={m} HTTP {e.code}: {body}", flush=True)
                last_err = f"HTTP {e.code}: {body}"
                if e.code in (429, 500, 503) and attempt < 8:
                    wait_s = min(60 * attempt, 300)
                    print(f"  429 rate-limit; sleeping {wait_s}s before retry...", flush=True)
                    time.sleep(wait_s)
                    continue
                break
    sys.exit(f"ALL MODELS FAILED: {last_err}")


if __name__ == "__main__":
    main()
