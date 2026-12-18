# Blender 5.3: build trailer_75s_v1_edit.blend, a VSE edit of the same cut (one movie strip per shot,
# music and VO as separate sound strips) so shots can be swapped and re-timed by hand.
# run: blender -b --factory-startup --python make_vse.py
import bpy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(HERE, "timeline.json")))
fps = tl["fps"]
sc = bpy.context.scene
sc.render.fps = fps
sc.render.resolution_x, sc.render.resolution_y = tl["size"]
sc.frame_start = 1
sc.frame_end = int(round(tl["duration"] * fps))
ed = sc.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
for s in tl["shots"]:
    f0 = 1 + int(round(s["t0"] * fps))
    st = strips.new_movie(name=s["id"], filepath=os.path.join(HERE, "shots", s["id"] + ".mp4"), channel=2, frame_start=f0)
    st.frame_final_end = 1 + int(round(s["t1"] * fps))
    try:
        st["note"] = s.get("note", ""); st["refs"] = s.get("refs", ""); st["placeholder"] = bool(s.get("placeholder"))
    except Exception:
        pass
strips.new_sound(name="music", filepath=os.path.join(HERE, "music.wav"), channel=4, frame_start=1)
strips.new_sound(name="vo", filepath=os.path.join(HERE, "vo.wav"), channel=5, frame_start=1)
for i, s in enumerate(tl["shots"]):
    m = sc.timeline_markers.new(s["id"], frame=1 + int(round(s["t0"] * fps)))
sc.render.filepath = os.path.join(HERE, "blender_render_")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "trailer_75s_v1_edit.blend"))
print("VSE_OK", len(tl["shots"]))
