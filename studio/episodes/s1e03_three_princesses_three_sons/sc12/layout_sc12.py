"""Layout pass for S1E0 sc12 "The Lamp and the Closed Eyes" (Blender 5.3): 15 shots, 85 s.

Builds the scene from sc12/shots.json with the shared builder ../../_series_layout/scene_layout.py: proxy set(s)
HST, one grey-box proxy per character, one animated camera per shot bound to timeline markers.

    blender -b -P layout_sc12.py -- --render            # one still per shot + contact_sheet.png in sc12/layout/
    blender -b -P layout_sc12.py -- --save              # also save sc12/layout/layout_sc12.blend
    python  layout_sc12.py -- --render --samples 8      # same with the bpy 5.3 wheel
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "_series_layout"))

import scene_layout  # noqa: E402

scene_layout.build(HERE)
