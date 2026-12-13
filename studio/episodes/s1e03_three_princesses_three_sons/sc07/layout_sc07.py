"""Layout pass for S1E0 sc07 "Amba's Road (flash-forward)" (Blender 5.3): 13 shots, 70 s.

Builds the scene from sc07/shots.json with the shared builder ../../_series_layout/scene_layout.py: proxy set(s)
GNG, HRM, one grey-box proxy per character, one animated camera per shot bound to timeline markers.

    blender -b -P layout_sc07.py -- --render            # one still per shot + contact_sheet.png in sc07/layout/
    blender -b -P layout_sc07.py -- --save              # also save sc07/layout/layout_sc07.blend
    python  layout_sc07.py -- --render --samples 8      # same with the bpy 5.3 wheel
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "_series_layout"))

import scene_layout  # noqa: E402

scene_layout.build(HERE)
