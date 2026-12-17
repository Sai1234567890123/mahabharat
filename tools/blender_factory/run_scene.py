"""Headless Blender entry point for any target scene module in tools/blender_factory/scenes/.

Usage:
  blender -b --python-exit-code 1 --python tools/blender_factory/run_scene.py -- --target CON-0001 --out work/blender_factory_out/renders --frames 48 --samples 24
"""

from __future__ import annotations

import argparse
import importlib
import json
import pathlib
import sys

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import scene_kit  # noqa: E402


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, help="e.g. CON-0001 or REF-0001")
    ap.add_argument("--out", required=True, help="Output root directory")
    ap.add_argument("--manifest", default=str(scene_kit.ROOT / "work" / "blender_factory_out" / "manifest.json"))
    ap.add_argument("--engine", default="CYCLES", choices=["CYCLES", "EEVEE"])
    ap.add_argument("--frames", type=int, default=48)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--still-only", action="store_true")
    return ap.parse_args(argv)


def main() -> None:
    args = parse_args()
    mod_name = "scenes." + args.target.replace("-", "_")
    mod = importlib.import_module(mod_name)

    manifest = json.loads(pathlib.Path(args.manifest).read_text(encoding="utf-8"))
    spec = next((t for t in manifest["targets"] if t["target_id"] == args.target), {})

    scene_kit.reset_scene(
        engine=args.engine,
        res_x=args.width,
        res_y=args.height,
        fps=24,
        frames=args.frames,
        samples=args.samples,
    )
    hero_frame = mod.build(spec, frames=args.frames)
    out_dir = pathlib.Path(args.out) / args.target
    info = scene_kit.finalize_and_render(
        args.target,
        out_dir,
        hero_frame=hero_frame,
        render_anim=not args.still_only,
    )
    print("[run_scene] DONE:", json.dumps(info))


if __name__ == "__main__":
    main()
