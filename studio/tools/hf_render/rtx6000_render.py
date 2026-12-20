"""On-demand 4K Cycles OptiX render client for the private HF RTX PRO 6000 Blackwell (96 GB) Blender 5.3.1 Space.

Usage:
  python studio/tools/hf_render/rtx6000_render.py path/to/scene.blend out.png --rx 3840 --ry 2160 --spp 64 --frame 1
Automatically wakes the Space, waits until RUNNING, renders via Cycles OptiX, downloads PNG, and pauses immediately.
"""
import argparse
import os
import time
from pathlib import Path
import httpx
from huggingface_hub import HfApi

REPO_ID = "prasannsaidharmana/mahabharat-l4-render-test"
BASE_URL = "https://prasannsaidharmana-mahabharat-l4-render-test.hf.space"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blend", help="Path to local .blend file (pack textures first if external!)")
    ap.add_argument("out_png", help="Output PNG path")
    ap.add_argument("--rx", type=int, default=3840)
    ap.add_argument("--ry", type=int, default=2160)
    ap.add_argument("--spp", type=int, default=64)
    ap.add_argument("--frame", type=int, default=1)
    ap.add_argument("--keep-awake", action="store_true", help="Do not pause after render (batch mode)")
    args = ap.parse_args()

    tok = (Path.home() / ".cache" / "huggingface" / "token").read_text(encoding="utf-8").strip()
    headers = {"Authorization": f"Bearer {tok}"}
    api = HfApi()

    try:
        rt = api.get_space_runtime(REPO_ID)
        if rt.stage != "RUNNING":
            print(f"Waking {REPO_ID} (was {rt.stage})...", flush=True)
            api.restart_space(REPO_ID)
            for i in range(42):
                rt = api.get_space_runtime(REPO_ID)
                print(f"  [{i*10:3d}s] stage={rt.stage} hw={rt.hardware}", flush=True)
                if rt.stage == "RUNNING":
                    break
                if rt.stage in ("RUNTIME_ERROR", "BUILD_ERROR", "CONFIG_ERROR"):
                    raise RuntimeError(f"Space failed: {rt.stage} -> {rt.raw.get('errorMessage')}")
                time.sleep(10)
            time.sleep(3)

        blend_bytes = Path(args.blend).read_bytes()
        url = f"{BASE_URL}/render_blend?rx={args.rx}&ry={args.ry}&spp={args.spp}&frame={args.frame}"
        print(f"Uploading {args.blend} ({len(blend_bytes):,}B) -> {args.rx}x{args.ry} @ {args.spp}spp...", flush=True)
        t0 = time.time()
        with httpx.Client(timeout=620.0, headers=headers, follow_redirects=True) as c:
            r = c.post(url, content=blend_bytes)
        ct = r.headers.get("content-type", "")
        if r.status_code == 200 and "image/png" in ct:
            os.makedirs(os.path.dirname(os.path.abspath(args.out_png)), exist_ok=True)
            Path(args.out_png).write_bytes(r.content)
            wall = r.headers.get("X-Render-Wall-S", f"{time.time()-t0:.2f}")
            print(f"SAVED {args.out_png} ({len(r.content):,}B) | gpu_wall={wall}s | total={time.time()-t0:.1f}s", flush=True)
        else:
            raise RuntimeError(f"Render failed HTTP {r.status_code}: {r.text[:600]}")
    finally:
        if not args.keep_awake:
            api.pause_space(REPO_ID)
            print(f"PAUSED {REPO_ID} (no idle billing)", flush=True)


if __name__ == "__main__":
    main()
