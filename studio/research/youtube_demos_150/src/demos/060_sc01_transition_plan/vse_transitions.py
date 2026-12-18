"""Study 060 demo: build the sc01 edit with transitions from transition_plan.json in Blender's VSE.
blender -b --factory-startup -P vse_transitions.py -- --plan transition_plan.json --clips DIR --out sc01.blend [--render]"""
import bpy, sys, os, json, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--plan", required=True)
ap.add_argument("--clips", default="")
ap.add_argument("--out", default="sc01_transitions.blend")
ap.add_argument("--render", action="store_true")
a = ap.parse_args(argv)
plan = json.load(open(a.plan))
fps = plan["fps"]
sc = bpy.context.scene
sc.render.fps = fps
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
if not sc.sequence_editor:
    sc.sequence_editor_create()
seqs = sc.sequence_editor.strips if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences
GOLD, WHITE, BLACK = (1.0, 0.86, 0.6), (1.0, 0.97, 0.9), (0, 0, 0)

def clip(sid, ch, start, length):
    for ext in (".mp4", ".mov", ".mkv"):
        p = os.path.join(a.clips, sid + ext)
        if a.clips and os.path.exists(p):
            s = seqs.new_movie(sid, p, ch, start)
            s.frame_final_duration = length
            return s
    d = os.path.join(a.clips, sid)
    if a.clips and os.path.isdir(d):
        files = sorted(f for f in os.listdir(d) if f.lower().endswith(".png"))
        if files:
            s = seqs.new_image(sid, os.path.join(d, files[0]), ch, start)
            for f in files[1:]:
                s.elements.append(f)
            s.frame_final_duration = length
            return s
    s = seqs.new_effect(sid + "_missing", "COLOR", ch, frame_start=start, length=length)
    s.color = (0.15 + 0.05 * (ch % 2), 0.15, 0.2)          # placeholder, keeps timing visible
    return s

def colour(name, ch, start, length, rgb):
    s = seqs.new_effect(name, "COLOR", ch, frame_start=start, length=length)
    s.color = rgb
    return s

t = 1
prev = None
for i, shot in enumerate(plan["shots"]):
    length = shot["dur"] * fps
    kind, n = shot["in"], shot["frames"]
    ch = 1 + (i % 2) * 2                                    # 1 or 3: room for effects on 2/4/5
    start = t - n if kind in ("dissolve_through_gold", "match_dissolve") and prev else t
    cur = clip(shot["id"], ch, start, length + (t - start))
    if kind == "fade_from_black":
        b = colour("black_in", ch + 1, t, n, BLACK)
        cross = seqs.new_effect("fade_in", "GAMMA_CROSS", 5, frame_start=t, length=n, input1=b, input2=cur)
    elif kind == "match_dissolve" and prev:
        seqs.new_effect(f"{shot['id']}_matchdiss", "GAMMA_CROSS", 5, frame_start=start, length=n, input1=prev, input2=cur)
    elif kind == "dissolve_through_gold" and prev:
        g = colour("gold_flash", 4, start, n, GOLD)
        half = max(n // 2, 1)
        seqs.new_effect("to_gold", "GAMMA_CROSS", 5, frame_start=start, length=half, input1=prev, input2=g)
        seqs.new_effect("from_gold", "GAMMA_CROSS", 6, frame_start=start + half, length=n - half, input1=g, input2=cur)
    elif kind == "dip_to_white":
        w = colour("white_dip", 4, t, n, WHITE)
        w.blend_type, w.blend_alpha = "ALPHA_OVER", 0.0
        w.keyframe_insert("blend_alpha", frame=t)
        w.blend_alpha = 0.9; w.keyframe_insert("blend_alpha", frame=t + n // 2)
        w.blend_alpha = 0.0; w.keyframe_insert("blend_alpha", frame=t + n)
    # VO / sound with J-cut lead
    for tag in ("vo", "sfx"):
        wav = os.path.join(a.clips, f"{shot['id']}_{tag}.wav") if a.clips else ""
        if wav and os.path.exists(wav):
            seqs.new_sound(f"{shot['id']}_{tag}", wav, 7 if tag == "vo" else 8, max(1, t - shot.get("audio_lead", 0)))
    print(f"{shot['id']}: {kind} ({n}f), audio lead {shot.get('audio_lead', 0)}f, starts {t}")
    prev = cur
    t += length

# final fade to black after the title hold
fb = colour("black_out", 9, t - fps, fps, BLACK)
fb.blend_type = "ALPHA_OVER"; fb.blend_alpha = 0.0; fb.keyframe_insert("blend_alpha", frame=t - fps)
fb.blend_alpha = 1.0; fb.keyframe_insert("blend_alpha", frame=t)
sc.frame_start, sc.frame_end = 1, t
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
if a.render:
    setattr(sc.render.image_settings, "media_type", "VIDEO") if hasattr(sc.render.image_settings, "media_type") else None; sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format, sc.render.ffmpeg.codec = "MPEG4", "H264"
    sc.render.filepath = os.path.splitext(os.path.abspath(a.out))[0] + ".mp4"
    bpy.ops.render.render(animation=True)
print("edit saved:", a.out, "frames:", t - 1)
