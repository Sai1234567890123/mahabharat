"""Generate unified visual contact sheets for all 330 folders in work/ref_frames/.

- 100-frame video folders -> 10x10 contact sheet (scale=240:-2)
- Carousel / screenshot folders -> single stitched grid of all slides/screens
Outputs to work/contact_sheets/<folder_name>.jpg (gitignored).
"""

import csv
import math
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
FRAMES_DIR = REPO_ROOT / "work" / "ref_frames"
SHEETS_DIR = REPO_ROOT / "work" / "contact_sheets"


def build_sheet(folder: Path) -> tuple[str, bool, str]:
    out_jpg = SHEETS_DIR / f"{folder.name}.jpg"
    if out_jpg.exists() and out_jpg.stat().st_size > 5000:
        return folder.name, True, "cached"

    frames = sorted(folder.glob("frame_*.jpg"))
    if len(frames) >= 90:
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-threads",
            "2",
            "-i",
            str(folder / "frame_%03d.jpg"),
            "-vf",
            "scale=240:-2,tile=10x10",
            "-q:v",
            "3",
            str(out_jpg),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        return folder.name, res.returncode == 0 and out_jpg.exists(), res.stderr.strip()[:120]

    # Browser/carousel folder: prefer high-res slides, fall back to screenshots
    slides = sorted(folder.glob("slide_*"))
    if not slides:
        slides = sorted(folder.glob("screen_*"))
    if not slides:
        return folder.name, False, "no images found"

    n = len(slides)
    cols = min(5, max(1, math.ceil(math.sqrt(n))))
    rows = math.ceil(n / cols)
    # Build concat list or filter_complex to handle mixed dimensions cleanly
    inputs: list[str] = []
    filters: list[str] = []
    for idx, p in enumerate(slides):
        inputs.extend(["-i", str(p)])
        filters.append(f"[{idx}:v]scale=360:360:force_original_aspect_ratio=decrease,pad=360:360:(ow-iw)/2:(oh-ih)/2:black[v{idx}]")

    if n == 1:
        vf = f"{filters[0]};[v0]copy[out]"
    else:
        stack_in = "".join(f"[v{i}]" for i in range(n))
        vf = ";".join(filters) + f";{stack_in}xstack=inputs={n}:layout="
        layouts = []
        for i in range(n):
            c = i % cols
            r = i // cols
            x = "+".join(["w0"] * c) if c > 0 else "0"
            y = "+".join(["h0"] * r) if r > 0 else "0"
            layouts.append(f"{x}_{y}")
        vf += "|".join(layouts) + "[out]"

    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", vf, "-map", "[out]", "-q:v", "3", str(out_jpg)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return folder.name, res.returncode == 0 and out_jpg.exists(), res.stderr.strip()[:120]


def main() -> None:
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    folders = sorted([d for d in FRAMES_DIR.iterdir() if d.is_dir()])
    t0 = time.monotonic()
    ok = 0
    err = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(build_sheet, d) for d in folders]
        for i, fut in enumerate(as_completed(futs), 1):
            name, success, msg = fut.result()
            if success:
                ok += 1
            else:
                err.append((name, msg))
            if i % 50 == 0 or i == len(folders):
                print(f"[{i}/{len(folders)}] sheets_ok={ok} err={len(err)} elapsed={time.monotonic()-t0:.1f}s", flush=True)

    if err:
        print("Errors:", err[:10])
    total_mb = sum(p.stat().st_size for p in SHEETS_DIR.glob("*.jpg")) / (1024**2)
    print(f"DONE: {ok}/{len(folders)} contact sheets ready ({total_mb:.1f} MB) in {SHEETS_DIR}")


if __name__ == "__main__":
    main()
