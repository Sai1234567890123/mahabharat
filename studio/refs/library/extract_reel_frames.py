"""High-speed, resumable multi-worker Instagram reel frame extractor.

Queues all non-SKIP reels from 01_references.csv + triage_*.csv (Score 3 -> 2 -> 1),
downloads video-only streams via yt-dlp with rate-limit guards, and immediately
extracts N evenly-spaced JPEG frames per reel in parallel using ffmpeg.

All outputs are stored under work/ref_frames/ (gitignored).
"""

from __future__ import annotations

import argparse
import csv
import queue
import random
import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

LIB_DIR = Path(__file__).resolve().parent
REPO_ROOT = LIB_DIR.parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "work" / "ref_frames"
DEFAULT_TMP_DIR = REPO_ROOT / "work" / "_tmp_videos"


@dataclass(frozen=True)
class ReelJob:
    shortcode: str
    ref_id: str
    score: int
    tag: str
    url: str

    @property
    def folder_name(self) -> str:
        safe_ref = re.sub(r"[^A-Za-z0-9_-]+", "_", self.ref_id)
        return f"{safe_ref}_{self.shortcode}"


def extract_shortcode(url: str) -> str:
    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else ""


def build_manifest() -> list[ReelJob]:
    """Build deduplicated, priority-sorted (Score 3 -> 2 -> 1) list of non-SKIP reels."""
    triage_by_code: dict[str, dict[str, str]] = {}
    for fn in ["triage_229.csv", "triage_266_566.csv", "triage_567_944.csv"]:
        p = LIB_DIR / fn
        if not p.exists():
            continue
        with p.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                sc = (row.get("shortcode") or extract_shortcode(row.get("instagram_url", ""))).strip()
                if sc and sc not in triage_by_code:
                    triage_by_code[sc] = row

    refs_by_code: dict[str, dict[str, str]] = {}
    with (LIB_DIR / "01_references.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            sc = extract_shortcode(row.get("instagram_url", ""))
            if sc and sc not in refs_by_code:
                refs_by_code[sc] = row

    jobs_map: dict[str, ReelJob] = {}
    for sc, r in refs_by_code.items():
        if r.get("analysis_status") == "ANALYSED":
            raw_url = r.get("instagram_url") or ""
            kind = "reel" if "/reel/" in raw_url else "p"
            score_val = int(r["score"]) if (r.get("score") or "").isdigit() else 3
            jobs_map[sc] = ReelJob(
                shortcode=sc,
                ref_id=r["reference_id"],
                score=score_val,
                tag=(r.get("tag") or r.get("primary_category") or "LOOK").strip(),
                url=f"https://www.instagram.com/{kind}/{sc}/",
            )

    for sc, tr in triage_by_code.items():
        if tr.get("tag") == "SKIP":
            continue
        score_str = (tr.get("score") or "").strip()
        if score_str in ("1", "2", "3") and sc not in jobs_map:
            ref = refs_by_code.get(sc, {})
            jobs_map[sc] = ReelJob(
                shortcode=sc,
                ref_id=ref.get("reference_id") or f"TRIAGE_{sc}",
                score=int(score_str),
                tag=(tr.get("tag") or "LOOK").strip(),
                url=f"https://www.instagram.com/p/{sc}/",
            )

    jobs = list(jobs_map.values())
    jobs.sort(key=lambda j: (-j.score, j.ref_id))
    return jobs


def count_existing_frames(out_dir: Path) -> int:
    if not out_dir.exists():
        return 0
    return sum(1 for _ in out_dir.glob("frame_*.jpg"))


def probe_duration(video_path: Path) -> float:
    """Return video duration in seconds via ffprobe, or 0.0 on failure."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        try:
            val = float(res.stdout.strip())
            if val > 0:
                return val
        except ValueError:
            pass
    return 0.0


def extract_frames_ffmpeg(
    video_path: Path,
    frame_dir: Path,
    target_frames: int,
    jpg_quality: int,
    ffmpeg_threads: int,
) -> tuple[int, float, str]:
    """Extract target_frames evenly spaced JPEGs from video_path."""
    frame_dir.mkdir(parents=True, exist_ok=True)
    duration = probe_duration(video_path)
    if duration <= 0.05:
        duration = 10.0

    # Slight headroom in fps so rounding never stops a few frames short before -frames:v cap
    fps_expr = f"{(target_frames * 1.02) / duration:.6f}"
    vf = f"fps={fps_expr},scale='min(1280,iw)':-2"

    for old in frame_dir.glob("frame_*.jpg"):
        old.unlink()

    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-threads",
        str(ffmpeg_threads),
        "-i",
        str(video_path),
        "-vf",
        vf,
        "-frames:v",
        str(target_frames),
        "-q:v",
        str(jpg_quality),
        str(frame_dir / "frame_%03d.jpg"),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return 0, duration, res.stderr.strip()[:200]
    count = count_existing_frames(frame_dir)
    return count, duration, ""


def download_video_ytdlp(
    job: ReelJob,
    tmp_dir: Path,
    cookies_file: Path | None,
    sleep_jitter: tuple[float, float],
) -> tuple[Path | None, str, str]:
    """Download video-only/mp4 stream to tmp_dir using yt-dlp."""
    time.sleep(random.uniform(*sleep_jitter))
    existing = list(tmp_dir.glob(f"{job.shortcode}.*"))
    for p in existing:
        if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"} and p.stat().st_size > 10_000:
            return p, "CACHED_VIDEO", ""

    out_tpl = str(tmp_dir / f"{job.shortcode}.%(ext)s")
    cmd = [
        "yt-dlp",
        "--no-update",
        "--no-warnings",
        "--no-playlist",
        "--retries",
        "2",
        "--socket-timeout",
        "20",
        "-f",
        "bv*[ext=mp4]/b[ext=mp4]/bv*/b",
        "-o",
        out_tpl,
    ]
    if cookies_file and cookies_file.exists():
        cmd.extend(["--cookies", str(cookies_file)])
    cmd.append(job.url)

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        files = [
            p
            for p in tmp_dir.glob(f"{job.shortcode}.*")
            if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"} and not p.name.endswith(".part")
        ]
        if files:
            return files[0], "DOWNLOADED", ""
        return None, "NO_FILE", "yt-dlp exited 0 without video file"

    err = (res.stderr or res.stdout or "").strip()
    low = err.lower()
    if "no video formats found" in low or "there is no video" in low:
        return None, "IMAGE_OR_NO_VIDEO", err[:180]
    if "429" in low or "rate-limit" in low or "please wait a few minutes" in low:
        return None, "RATE_LIMIT", err[:180]
    if "login" in low or "cookies" in low or "restricted" in low or "401" in low:
        return None, "AUTH_REQUIRED", err[:180]
    return None, "DL_ERROR", err[:180]


def main() -> None:
    parser = argparse.ArgumentParser(description="Fast multi-worker Instagram reel frame extractor.")
    parser.add_argument("--frames", type=int, default=100, help="Target frames per reel (default: 100)")
    parser.add_argument("--quality", type=int, default=3, help="FFmpeg JPEG quality 2-31, lower=better (default: 3)")
    parser.add_argument("--dl-workers", type=int, default=4, help="Parallel yt-dlp downloaders (default: 4)")
    parser.add_argument("--fx-workers", type=int, default=6, help="Parallel ffmpeg extractors (default: 6)")
    parser.add_argument("--ffmpeg-threads", type=int, default=2, help="Threads per ffmpeg process (default: 2)")
    parser.add_argument("--limit", type=int, default=0, help="Process at most N pending reels (0 = all)")
    parser.add_argument("--keep-videos", action="store_true", help="Keep downloaded .mp4 files after extraction")
    parser.add_argument("--cookies-file", type=Path, default=None, help="Optional Netscape cookies.txt path")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--tmp-dir", type=Path, default=DEFAULT_TMP_DIR)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.tmp_dir.mkdir(parents=True, exist_ok=True)

    all_jobs = build_manifest()
    pending: list[ReelJob] = []
    already_done = 0
    for job in all_jobs:
        existing_cnt = count_existing_frames(args.out_dir / job.folder_name)
        if existing_cnt >= max(1, int(args.frames * 0.9)):
            already_done += 1
        else:
            pending.append(job)

    if args.limit > 0:
        pending = pending[: args.limit]

    print(
        f"Manifest total: {len(all_jobs)} | Already extracted: {already_done} | "
        f"Queued now: {len(pending)} | Workers: {args.dl_workers} dl / {args.fx_workers} ffmpeg"
    )
    if not pending:
        return

    t_start = time.monotonic()
    manifest_csv = args.out_dir / "frames_manifest.csv"
    rows_lock = threading.Lock()
    rate_limit_lock = threading.Lock()
    rate_limit_hits = 0
    abort_event = threading.Event()
    stats = {"ok": 0, "skipped_image": 0, "auth": 0, "rate_limit": 0, "err": 0, "frames": 0}

    results_by_sc: dict[str, dict[str, str]] = {}
    if manifest_csv.exists():
        with manifest_csv.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                results_by_sc[r["shortcode"]] = r

    extract_q: queue.Queue[tuple[ReelJob, Path] | None] = queue.Queue()

    def write_manifest_locked() -> None:
        fieldnames = [
            "ref_id",
            "shortcode",
            "score",
            "tag",
            "url",
            "status",
            "frame_count",
            "duration_sec",
            "folder",
            "detail",
        ]
        ordered_rows = [results_by_sc[k] for k in sorted(results_by_sc.keys())]
        with manifest_csv.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\r\n")
            writer.writeheader()
            writer.writerows(ordered_rows)

    def record_result(job: ReelJob, status: str, frames: int, duration: float, detail: str) -> None:
        folder = args.out_dir / job.folder_name
        with rows_lock:
            results_by_sc[job.shortcode] = {
                "ref_id": job.ref_id,
                "shortcode": job.shortcode,
                "score": str(job.score),
                "tag": job.tag,
                "url": job.url,
                "status": status,
                "frame_count": str(frames),
                "duration_sec": f"{duration:.2f}",
                "folder": str(folder) if frames > 0 else "",
                "detail": detail.replace("\n", " "),
            }
            done_n = stats["ok"] + stats["err"] + stats["skipped_image"] + stats["auth"] + stats["rate_limit"]
            if done_n % 10 == 0 or done_n == len(pending):
                elapsed = time.monotonic() - t_start
                rate = done_n / elapsed if elapsed > 0 else 0.0
                print(
                    f"[{done_n}/{len(pending)}] ok={stats['ok']} img={stats['skipped_image']} "
                    f"auth={stats['auth']} rl={stats['rate_limit']} err={stats['err']} "
                    f"frames={stats['frames']} ({rate:.2f} reels/s, elapsed={elapsed:.1f}s)",
                    flush=True,
                )
            if done_n % 25 == 0:
                write_manifest_locked()

    def downloader_worker(job: ReelJob) -> None:
        nonlocal rate_limit_hits
        if abort_event.is_set():
            return
        vpath, dl_status, err = download_video_ytdlp(job, args.tmp_dir, args.cookies_file, (0.25, 0.75))
        if vpath is not None:
            extract_q.put((job, vpath))
            return

        if dl_status == "RATE_LIMIT":
            with rate_limit_lock:
                rate_limit_hits += 1
                stats["rate_limit"] += 1
                if rate_limit_hits >= 5:
                    abort_event.set()
            record_result(job, dl_status, 0, 0.0, err)
            return

        if dl_status == "IMAGE_OR_NO_VIDEO":
            with rows_lock:
                stats["skipped_image"] += 1
        elif dl_status == "AUTH_REQUIRED":
            with rows_lock:
                stats["auth"] += 1
        else:
            with rows_lock:
                stats["err"] += 1
        record_result(job, dl_status, 0, 0.0, err)

    def extractor_worker() -> None:
        while True:
            item = extract_q.get()
            if item is None:
                extract_q.task_done()
                return
            job, vpath = item
            try:
                frame_dir = args.out_dir / job.folder_name
                cnt, dur, err = extract_frames_ffmpeg(
                    vpath, frame_dir, args.frames, args.quality, args.ffmpeg_threads
                )
                status = "OK" if cnt > 0 else "FFMPEG_ERROR"
                if cnt > 0:
                    if not args.keep_videos and vpath.exists():
                        vpath.unlink(missing_ok=True)
                    with rows_lock:
                        stats["ok"] += 1
                        stats["frames"] += cnt
                else:
                    with rows_lock:
                        stats["err"] += 1
                record_result(job, status, cnt, dur, err)
            finally:
                extract_q.task_done()

    fx_threads = [threading.Thread(target=extractor_worker, daemon=True) for _ in range(args.fx_workers)]
    for t in fx_threads:
        t.start()

    with ThreadPoolExecutor(max_workers=args.dl_workers) as pool:
        futures = [pool.submit(downloader_worker, job) for job in pending]
        for fut in futures:
            fut.result()

    extract_q.join()
    for _ in fx_threads:
        extract_q.put(None)
    for t in fx_threads:
        t.join()

    with rows_lock:
        write_manifest_locked()

    elapsed = time.monotonic() - t_start
    print(
        f"DONE in {elapsed:.1f}s | ok={stats['ok']} | total_frames={stats['frames']} | "
        f"image_only={stats['skipped_image']} | auth={stats['auth']} | rate_limit={stats['rate_limit']} | err={stats['err']}"
    )
    if abort_event.is_set():
        print("ABORTED EARLY DUE TO MULTIPLE 429 RATE-LIMIT RESPONSES. Re-run later to resume cleanly.")


if __name__ == "__main__":
    main()
