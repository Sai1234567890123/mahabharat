"""Layout pass for S1E0 sc15 "The Stake and the Three Sons" (Blender 5.3): 16 shots, 90 s.

Builds the scene from sc15/shots.json with the shared builder ../../_series_layout/scene_layout.py: proxy set(s)
HRM, CSM, HST, one grey-box proxy per character, one animated camera per shot bound to timeline markers.

    blender -b -P layout_sc15.py -- --render            # one still per shot + contact_sheet.png in sc15/layout/
    blender -b -P layout_sc15.py -- --save              # also save sc15/layout/layout_sc15.blend
    python  layout_sc15.py -- --render --samples 8      # same with the bpy 5.3 wheel
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "_series_layout"))

import scene_layout  # noqa: E402

scene_layout.build(HERE)
