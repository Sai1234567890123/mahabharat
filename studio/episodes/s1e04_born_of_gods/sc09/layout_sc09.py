"""Layout pass for S1E0 sc09 "The King Gives Away His Crown" (Blender 5.3): 12 shots, 75 s.

Builds the scene from sc09/shots.json with the shared builder ../../_series_layout/scene_layout.py: proxy set(s)
HIM, one grey-box proxy per character, one animated camera per shot bound to timeline markers.

    blender -b -P layout_sc09.py -- --render            # one still per shot + contact_sheet.png in sc09/layout/
    blender -b -P layout_sc09.py -- --save              # also save sc09/layout/layout_sc09.blend
    python  layout_sc09.py -- --render --samples 8      # same with the bpy 5.3 wheel
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "_series_layout"))

import scene_layout  # noqa: E402

scene_layout.build(HERE)
