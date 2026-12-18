"""Numbered safety copies while working in Blender (study 034). Blender 5.x.
Install: copy into %APPDATA%\\Blender Foundation\\Blender\\5.2\\scripts\\startup\\ (runs on every launch), or run once
from the Text Editor. Every 20 minutes, if the open file is saved and dirty, writes //_versions/<name>_v###.blend
(a copy; the working file is untouched) and keeps the newest 10. Nothing leaves the PC."""
import bpy, os, glob, re

INTERVAL_S = 20 * 60
KEEP = 10

def _snapshot():
    path = bpy.data.filepath
    if path and bpy.data.is_dirty:
        folder = os.path.join(os.path.dirname(path), "_versions")
        os.makedirs(folder, exist_ok=True)
        stem = os.path.splitext(os.path.basename(path))[0]
        existing = sorted(glob.glob(os.path.join(folder, f"{stem}_v*.blend")))
        nums = [int(m.group(1)) for f in existing if (m := re.search(r"_v(\d+)\.blend$", f))]
        nxt = (max(nums) + 1) if nums else 1
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{stem}_v{nxt:03d}.blend"), copy=True)
        for old in existing[: max(0, len(existing) + 1 - KEEP)]:
            os.remove(old)
        print(f"[034] safety copy {stem}_v{nxt:03d}")
    return INTERVAL_S

def register():
    if not bpy.app.timers.is_registered(_snapshot):
        bpy.app.timers.register(_snapshot, first_interval=INTERVAL_S, persistent=True)

register()
