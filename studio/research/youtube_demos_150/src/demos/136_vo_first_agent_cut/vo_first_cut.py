"""VO-first animatic cut: shots.json order + per-shot media + a VO track -> one mp4 that never ends before the VO.
python vo_first_cut.py --shots shots.json --media <dir> --vo vo.wav --out <dir> [--run]
Free, local, ffmpeg only. Not run in the study container."""
import argparse, json, os, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--shots", required=True)
ap.add_argument("--media", required=True, help="folder with S01.mp4 / S01.png ...")
ap.add_argument("--vo", default=None)
ap.add_argument("--out", default="vo_cut")
ap.add_argument("--size", default="1280x720")
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--run", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
W, H = a.size.split("x")

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

shots = json.load(open(a.shots, encoding="utf-8"))["shots"]
plan, inputs, parts = [], [], []
for i, s in enumerate(shots):
    sid, dur = s["id"], float(s["dur"])
    clip = next((os.path.join(a.media, sid + e) for e in (".mp4", ".mov", ".png", ".jpg")
                 if os.path.exists(os.path.join(a.media, sid + e))), None)
    if clip is None:
        inputs += ["-f", "lavfi", "-t", str(dur), "-i", f"color=black:s={a.size}:r={a.fps}"]
        plan.append(f"{sid} {dur:.1f}s MISSING -> black")
    elif clip.endswith((".png", ".jpg")):
        inputs += ["-loop", "1", "-t", str(dur), "-i", clip]; plan.append(f"{sid} {dur:.1f}s still {clip}")
    else:
        inputs += ["-t", str(dur), "-i", clip]; plan.append(f"{sid} {dur:.1f}s clip {clip}")
    parts.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                 f"fps={a.fps},setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[v{i}]")

footage = sum(float(s["dur"]) for s in shots)
vo_len = probe(a.vo) if a.vo else 0.0
pad = max(0.0, vo_len - footage + 0.5)            # half a second of air after the last word
graph = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(shots))) + \
        f"concat=n={len(shots)}:v=1:a=0[cat];[cat]tpad=stop_mode=clone:stop_duration={pad:.2f}[v]"
plan += [f"footage {footage:.1f}s, VO {vo_len:.1f}s, last hold extended {pad:.2f}s"]
cmd = ["ffmpeg", "-y", *inputs]
if a.vo:
    cmd += ["-i", a.vo]
cmd += ["-filter_complex", graph, "-map", "[v]"]
if a.vo:
    cmd += ["-map", f"{len(shots)}:a", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", os.path.join(a.out, "animatic_vo.mp4")]
open(os.path.join(a.out, "cut_plan.txt"), "w").write("\n".join(plan) + "\n\n" + " ".join(cmd) + "\n")
print("\n".join(plan))
if a.run:
    subprocess.run(cmd, check=True)
