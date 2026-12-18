"""
blender_vse_assemble.py -- assemble the S1E01 "The Scribe" animatic in Blender's
Video Sequence Editor (VSE), headless.

UNTESTED: this script was written on a machine without Blender. It has only been
checked with `python3 -m py_compile`. Expect to fix small API details the first
time it runs on a workstation with Blender 5.3 (or 4.4+).

Usage
-----
    blender -b -P blender_vse_assemble.py -- \
        --timeline timeline.json \
        --shots    shots/ \
        --audio    temp_sound.wav \
        --out      animatic_vse.mp4 \
        [--res 50] [--save animatic_vse.blend]

What it does
------------
* Creates a new scene with a sequence editor; fps comes from timeline.json,
  resolution from timeline width/height scaled by --res (percent, default 100).
* For every shot in timeline.json it looks in --shots for, in this order:
    1. an image-sequence folder  <id>/          (png/jpg/exr frames, sorted)
    2. a movie                   <id>.mp4 / <id>.mov  (or <id>_*.mp4 / .mov)
    3. a still                   <id>.png / .jpg      (or <id>_*.png, e.g. H04_the_hunt.png)
  and places it on channel 1 at frame round(start*fps)+1, length round(dur*fps).
  Stills are held for the whole shot; sequences are padded (last frame held) or
  trimmed; movies get frame_final_duration set to the shot length.
  When nothing is found, a dark-grey COLOR strip keeps the timing.
* Channel 2: the temp sound (--audio), starting at frame 1.
* Channel 3: a small slate text at the top: "<id> · <shot_type> · <camera_move>".
* Channel 4: subtitle text strips for every dialogue entry (bottom, white).
* A timeline marker named by shot id at every shot start.
* Output: FFMPEG, MPEG4 container, H264 video, AAC audio; frame range covers
  total_s. Renders the animation to --out when given; --save writes a .blend.

Swapping in real renders later: drop the rendered frames into --shots/<id>/
(or <id>.mp4) and re-run; nothing else needs to change.

timeline.json schema (produced by another script in this folder)
---------------------------------------------------------------
{"fps":24,"width":854,"height":480,"total_s":385.0,
 "shots":[{"id":"S01","start":0.0,"end":6.0,"dur":6.0,"shot_type":"...",
           "camera_move":"...","dialogue":[{"in":18.3,"out":21.6,"who":"@vyasa",
           "text":"..."}], ...}]}
All times are seconds on the whole-episode timeline.
"""

import json
import os
import sys
import argparse

import bpy  # only available inside Blender


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CH_PICTURE = 1     # shot pictures (or grey placeholders)
CH_SOUND = 2       # temp sound
CH_SLATE = 3       # "<id> · <shot_type> · <camera_move>"
CH_SUBS = 4        # dialogue subtitles

PLACEHOLDER_RGB = (0.12, 0.12, 0.12)   # dark grey for missing shots
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".exr", ".tif", ".tiff")
STILL_EXTS = (".png", ".jpg", ".jpeg")
MOVIE_EXTS = (".mp4", ".mov", ".mkv", ".avi")


# ---------------------------------------------------------------------------
# Argument parsing (everything after the "--" Blender passes through)
# ---------------------------------------------------------------------------

def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser(
        prog="blender -b -P blender_vse_assemble.py --",
        description="Assemble the S1E01 animatic in Blender's VSE.")
    p.add_argument("--timeline", required=True, help="timeline.json")
    p.add_argument("--shots", default=None,
                   help="folder holding shot media (default: <timeline dir>/shots)")
    p.add_argument("--audio", default=None, help="temp sound .wav for channel 2")
    p.add_argument("--out", default=None, help="output .mp4; render when given")
    p.add_argument("--res", type=int, default=100,
                   help="resolution percentage of timeline width/height (default 100)")
    p.add_argument("--width", type=int, default=None, help="override width")
    p.add_argument("--height", type=int, default=None, help="override height")
    p.add_argument("--save", default=None, help="also save the .blend here")
    p.add_argument("--scene-name", default="S1E01_animatic")
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def log(msg):
    print("[vse_assemble] " + msg, flush=True)


def sec_to_frame(t, fps):
    """Episode seconds -> 1-based Blender frame number."""
    return int(round(float(t) * fps)) + 1


def sec_to_len(d, fps):
    """Duration in seconds -> frame count (at least 1)."""
    return max(1, int(round(float(d) * fps)))


def safe_name(s, limit=60):
    """Blender ID names are capped at 63 bytes; keep them short and plain."""
    s = str(s).replace("\n", " ")
    return s[:limit] if len(s) > limit else s


def strips_of(ed):
    """Blender 4.4+ renamed SequenceEditor.sequences -> .strips (old name
    removed in 5.0). Prefer `strips`, fall back to `sequences`."""
    coll = getattr(ed, "strips", None)
    if coll is None:
        coll = getattr(ed, "sequences", None)
    if coll is None:
        raise RuntimeError("SequenceEditor has neither .strips nor .sequences")
    return coll


def set_if(obj, attr, value):
    """Set an attribute only if this Blender build has it; never fail."""
    if hasattr(obj, attr):
        try:
            setattr(obj, attr, value)
            return True
        except Exception as e:  # wrong type/enum in this version
            log("  note: could not set %s.%s (%s)" % (type(obj).__name__, attr, e))
    return False


def set_length(strip, length):
    """Force a strip's visible length in frames."""
    try:
        strip.frame_final_duration = length
    except Exception as e:
        log("  note: frame_final_duration failed on %s (%s)" % (strip.name, e))


# ---------------------------------------------------------------------------
# Strip creation wrappers (keyword names differ slightly between versions)
# ---------------------------------------------------------------------------

def new_effect(coll, name, etype, channel, start, length):
    """COLOR / TEXT strips. 5.x takes `length`; 4.x took `frame_end`."""
    try:
        s = coll.new_effect(name=name, type=etype, channel=channel,
                            frame_start=start, length=length)
    except TypeError:
        s = coll.new_effect(name=name, type=etype, channel=channel,
                            frame_start=start, frame_end=start + length)
    set_length(s, length)
    return s


def new_image(coll, name, filepath, channel, start):
    try:
        return coll.new_image(name=name, filepath=filepath, channel=channel,
                              frame_start=start, fit_method='FIT')
    except TypeError:
        return coll.new_image(name=name, filepath=filepath, channel=channel,
                              frame_start=start)


def new_movie(coll, name, filepath, channel, start):
    try:
        return coll.new_movie(name=name, filepath=filepath, channel=channel,
                              frame_start=start, fit_method='FIT')
    except TypeError:
        return coll.new_movie(name=name, filepath=filepath, channel=channel,
                              frame_start=start)


# ---------------------------------------------------------------------------
# Finding media for a shot
# ---------------------------------------------------------------------------

def find_shot_media(shots_dir, sid):
    """Return (kind, payload) where kind is 'seq', 'movie', 'still' or None.
    'seq'   -> (folder, [sorted frame filenames])
    'movie' -> filepath
    'still' -> filepath
    """
    if not shots_dir or not os.path.isdir(shots_dir):
        return None, None

    # 1. image-sequence folder <id>/
    folder = os.path.join(shots_dir, sid)
    if os.path.isdir(folder):
        frames = sorted(f for f in os.listdir(folder)
                        if f.lower().endswith(IMAGE_EXTS)
                        and os.path.isfile(os.path.join(folder, f)))
        if frames:
            return "seq", (folder, frames)

    entries = sorted(os.listdir(shots_dir))

    def matches(fname, exts):
        base, ext = os.path.splitext(fname)
        if ext.lower() not in exts:
            return False
        return base == sid or base.startswith(sid + "_")

    # Exact "<id>.ext" wins over "<id>_something.ext".
    def pick(exts):
        exact = [f for f in entries if os.path.splitext(f)[0] == sid
                 and os.path.splitext(f)[1].lower() in exts]
        loose = [f for f in entries if matches(f, exts)]
        for f in exact + loose:
            path = os.path.join(shots_dir, f)
            if os.path.isfile(path):
                return path
        return None

    # 2. movie
    mv = pick(MOVIE_EXTS)
    if mv:
        return "movie", mv

    # 3. still
    st = pick(STILL_EXTS)
    if st:
        return "still", st

    return None, None


# ---------------------------------------------------------------------------
# Picture strips (channel 1)
# ---------------------------------------------------------------------------

def add_picture(coll, shot, fps, shots_dir):
    sid = str(shot["id"])
    start = sec_to_frame(shot["start"], fps)
    dur_s = shot.get("dur", float(shot.get("end", 0)) - float(shot.get("start", 0)))
    length = sec_to_len(dur_s, fps)
    kind, payload = find_shot_media(shots_dir, sid)
    name = safe_name("pic_" + sid)

    try:
        if kind == "seq":
            folder, frames = payload
            # Pad with the last frame (hold) if the render is short; trim if long.
            if len(frames) < length:
                frames = frames + [frames[-1]] * (length - len(frames))
            frames = frames[:length]
            s = new_image(coll, name, os.path.join(folder, frames[0]),
                          CH_PICTURE, start)
            for f in frames[1:]:
                s.elements.append(f)
            set_length(s, length)
            log("%s: image sequence (%d frames) from %s" % (sid, len(frames), folder))
            return s

        if kind == "movie":
            s = new_movie(coll, name, payload, CH_PICTURE, start)
            src_len = getattr(s, "frame_duration", length)
            if src_len < length:
                log("  warning: %s movie is %d frames, shot needs %d; "
                    "the tail will be empty/held depending on Blender version"
                    % (sid, src_len, length))
            set_length(s, length)
            log("%s: movie %s" % (sid, os.path.basename(payload)))
            return s

        if kind == "still":
            s = new_image(coll, name, payload, CH_PICTURE, start)
            set_length(s, length)   # single-image strips stretch freely
            log("%s: still %s" % (sid, os.path.basename(payload)))
            return s
    except Exception as e:
        log("  error loading media for %s (%s); using grey placeholder" % (sid, e))

    # Nothing found (or load failed): grey colour strip keeps the timing.
    s = new_effect(coll, name, 'COLOR', CH_PICTURE, start, length)
    set_if(s, "color", PLACEHOLDER_RGB)
    log("%s: no media found, grey placeholder (%d frames)" % (sid, length))
    return s


# ---------------------------------------------------------------------------
# Text strips (channels 3 and 4)
# ---------------------------------------------------------------------------

def style_text(s, text, size, y, anchor_y, with_box):
    s.text = text
    set_if(s, "font_size", size)
    set_if(s, "color", (1.0, 1.0, 1.0, 1.0))
    # Normalised position (0..1). Newer builds use .location.
    if not set_if(s, "location", (0.5, y)):
        set_if(s, "position", (0.5, y))
    set_if(s, "anchor_x", 'CENTER')
    set_if(s, "anchor_y", anchor_y)
    set_if(s, "align_x", 'CENTER')            # older name
    set_if(s, "alignment_x", 'CENTER')        # 4.x name
    set_if(s, "wrap_width", 0.9)
    set_if(s, "use_shadow", True)
    if with_box:
        set_if(s, "use_box", True)
        set_if(s, "box_color", (0.0, 0.0, 0.0, 0.55))
        set_if(s, "box_margin", 0.01)
    set_if(s, "blend_type", 'ALPHA_OVER')


def add_slate(coll, shot, fps, height):
    sid = str(shot["id"])
    start = sec_to_frame(shot["start"], fps)
    dur_s = shot.get("dur", float(shot.get("end", 0)) - float(shot.get("start", 0)))
    length = sec_to_len(dur_s, fps)
    label = "%s · %s · %s" % (sid, shot.get("shot_type", "?"),
                              shot.get("camera_move", "?"))
    s = new_effect(coll, safe_name("slate_" + sid), 'TEXT', CH_SLATE, start, length)
    style_text(s, label, size=max(10, int(height * 0.035)), y=0.97,
               anchor_y='TOP', with_box=True)
    return s


def add_subtitles(coll, shot, fps, height):
    sid = str(shot["id"])
    out = []
    for i, d in enumerate(shot.get("dialogue") or []):
        text = str(d.get("text", "")).strip()
        if not text:
            continue
        t_in = float(d.get("in", shot["start"]))
        t_out = float(d.get("out", t_in + 2.0))
        start = sec_to_frame(t_in, fps)
        length = sec_to_len(t_out - t_in, fps)
        s = new_effect(coll, safe_name("sub_%s_%02d" % (sid, i + 1)), 'TEXT',
                       CH_SUBS, start, length)
        style_text(s, text, size=max(12, int(height * 0.05)), y=0.06,
                   anchor_y='BOTTOM', with_box=True)
        out.append(s)
    return out


# ---------------------------------------------------------------------------
# Scene / render setup
# ---------------------------------------------------------------------------

def setup_scene(name, fps_value, width, height, total_frames):
    scene = bpy.data.scenes.new(name)
    # Make it the active scene where a window exists (not in pure -b mode).
    try:
        if bpy.context.window is not None:
            bpy.context.window.scene = scene
    except Exception:
        pass

    if scene.sequence_editor is None:
        scene.sequence_editor_create()

    r = scene.render
    # Support fractional rates like 23.976 via fps_base.
    fps_f = float(fps_value)
    if abs(fps_f - round(fps_f)) < 1e-6:
        r.fps, r.fps_base = int(round(fps_f)), 1.0
    else:
        r.fps = int(round(fps_f))
        r.fps_base = r.fps / fps_f
    r.resolution_x = int(width)
    r.resolution_y = int(height)
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    set_if(r, "use_sequencer", True)
    set_if(r, "use_compositing", False)

    scene.frame_start = 1
    scene.frame_end = max(1, total_frames)
    return scene


def setup_output(scene, out_path):
    r = scene.render
    ims = r.image_settings
    # Blender 5.0+ splits image vs video output via media_type.
    set_if(ims, "media_type", 'VIDEO')
    ims.file_format = 'FFMPEG'
    ff = r.ffmpeg
    ff.format = 'MPEG4'
    ff.codec = 'H264'
    set_if(ff, "constant_rate_factor", 'MEDIUM')
    set_if(ff, "ffmpeg_preset", 'GOOD')
    set_if(ff, "gopsize", 12)
    ff.audio_codec = 'AAC'
    set_if(ff, "audio_channels", 'STEREO')
    set_if(ff, "audio_mixrate", 48000)
    set_if(ff, "audio_bitrate", 192)
    if out_path:
        r.filepath = os.path.abspath(out_path)
        set_if(r, "use_file_extension", False)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()

    tl_path = os.path.abspath(args.timeline)
    with open(tl_path, "r", encoding="utf-8") as fh:
        tl = json.load(fh)

    fps = float(tl.get("fps", 24))
    base_w = args.width or int(tl.get("width", 854))
    base_h = args.height or int(tl.get("height", 480))
    pct = max(1, int(args.res)) / 100.0
    # Keep dimensions even: H264 needs even width/height.
    width = max(2, int(round(base_w * pct / 2.0)) * 2)
    height = max(2, int(round(base_h * pct / 2.0)) * 2)

    shots = sorted(tl.get("shots", []), key=lambda s: float(s.get("start", 0)))
    last_end = max([float(s.get("end", float(s.get("start", 0)) + float(s.get("dur", 0))))
                    for s in shots] or [0.0])
    total_s = float(tl.get("total_s", last_end)) or last_end
    total_frames = sec_to_len(max(total_s, last_end), fps)

    shots_dir = args.shots or os.path.join(os.path.dirname(tl_path), "shots")
    shots_dir = os.path.abspath(shots_dir)
    if not os.path.isdir(shots_dir):
        log("shots folder %s not found: every shot becomes a grey placeholder"
            % shots_dir)

    log("timeline %s: %d shots, %.1fs, %g fps, %dx%d"
        % (tl_path, len(shots), total_s, fps, width, height))

    scene = setup_scene(args.scene_name, fps, width, height, total_frames)
    ed = scene.sequence_editor
    coll = strips_of(ed)

    # Pictures, slates, subtitles, markers.
    for shot in shots:
        if "id" not in shot or "start" not in shot:
            log("skipping malformed shot entry: %r" % (shot,))
            continue
        add_picture(coll, shot, fps, shots_dir)
        add_slate(coll, shot, fps, height)
        add_subtitles(coll, shot, fps, height)
        scene.timeline_markers.new(safe_name(shot["id"]),
                                   frame=sec_to_frame(shot["start"], fps))

    # Fill any tail gap after the last shot so the render has no empty frames.
    last_frame = sec_to_frame(last_end, fps)
    if last_frame <= total_frames:
        tail = total_frames - last_frame + 1
        s = new_effect(coll, "pic_tail", 'COLOR', CH_PICTURE, last_frame, tail)
        set_if(s, "color", (0.0, 0.0, 0.0))

    # Temp sound on channel 2.
    if args.audio:
        apath = os.path.abspath(args.audio)
        if os.path.isfile(apath):
            try:
                snd = coll.new_sound(name="temp_sound", filepath=apath,
                                     channel=CH_SOUND, frame_start=1)
                if getattr(snd, "frame_final_duration", 0) > total_frames:
                    set_length(snd, total_frames)
                log("audio: %s" % apath)
            except Exception as e:
                log("could not add audio %s (%s)" % (apath, e))
        else:
            log("audio file %s not found; continuing without sound" % apath)

    setup_output(scene, args.out)

    if args.save:
        bpath = os.path.abspath(args.save)
        os.makedirs(os.path.dirname(bpath) or ".", exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=bpath)
        log("saved %s" % bpath)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
        log("rendering frames %d-%d to %s"
            % (scene.frame_start, scene.frame_end, scene.render.filepath))
        bpy.ops.render.render(animation=True, scene=scene.name)
        log("done: %s" % scene.render.filepath)
    else:
        log("no --out given; edit assembled but not rendered")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:
        import traceback
        traceback.print_exc()
        log("FAILED: %s" % exc)
        sys.exit(1)
