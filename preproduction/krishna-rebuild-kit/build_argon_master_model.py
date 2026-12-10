"""
Argon Master Rebuild Pipeline:
Takes test_03_joined.blend (with natural athletic neck height and seated head),
and executes polished head fix, clean facial morphing, teeth, rigify rigging,
curved peacock feather, crown relief, and master GLB export without texture smearing!
"""
import os
import sys
import subprocess
import time

KIT = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit"
SCRIPTS = os.path.join(KIT, "scripts")
WORK = os.path.join(KIT, "work")
REF = os.path.join(KIT, "reference")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
PYTHON = sys.executable

approved_ref = os.path.join(REF, "krishna_closeup_approved.png")

ENV = os.environ.copy()
ENV["HEAD_SCALE_MULT"] = "1.20"
ENV["HEAD_Z_SHIFT"] = "-0.038"
ENV["HEAD_Y_SHIFT"] = "0.008"
ENV["CUT_OVERLAP"] = "0.035"
ENV["NECK_HALF_WIDTH"] = "0.088"
ENV["NECK_HALF_WIDTH_BOTTOM"] = "0.082"

b3 = os.path.join(WORK, "test_03_joined.blend")
b4 = os.path.join(WORK, "argon_04_head_fixed.blend")
b5 = os.path.join(WORK, "argon_05_polished.blend")
b8 = os.path.join(WORK, "argon_08_chest.blend")
b9 = os.path.join(WORK, "argon_09_keys.blend")
b10 = os.path.join(WORK, "argon_10_eye.blend")
b11 = os.path.join(WORK, "argon_11_profile.blend")
b12 = os.path.join(WORK, "argon_12_iris.blend")
b13 = os.path.join(WORK, "argon_13_mouth.blend")
b14 = os.path.join(WORK, "argon_14_rigged.blend")
b15 = os.path.join(WORK, "argon_15_feather.blend")
b16 = os.path.join(WORK, "argon_16_crown.blend")
b17 = os.path.join(WORK, "argon_17_cloth.blend")
b17b = os.path.join(WORK, "argon_17b_static.blend")
final_glb = os.path.join(WORK, "krishna_argon_perfect_master.glb")

def run(step, script, args):
    print(f"\n--- STEP: {step} ({script}) ---")
    cmd = [BLENDER, "-b", "--python-exit-code", "1", "--python", os.path.join(SCRIPTS, script), "--"] + args
    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    dt = time.time() - t0
    if res.returncode != 0:
        print("FAILED:")
        print(res.stderr[-800:] if res.stderr else res.stdout[-800:])
        sys.exit(1)
    for l in res.stdout.splitlines():
        if any(k in l for k in ["SAVED", "RIG", "MOUTH", "FEATHER", "CROWN", "CLOTH", "GLB", "KEY", "PROFILE"]):
            print(" ", l.strip())
    print(f"  Done in {dt:.1f}s")

# 4. Head fix (removes blue feather card, fixes jaw)
run(4, "head_fix.py", [b3, b4])

# 5. Head polish (colour grade, crown jewels, smile key)
run(5, "head_polish.py", [b4, approved_ref, b5])

# 8. Chest project (pearl necklaces & garlands)
run(8, "chest_project.py", [b5, approved_ref, b8])

# 9. Face keys (expression shape keys, mouth slit)
run(9, "face_keys.py", [b8, b9])

# 10. Eye match (symmetry)
run(10, "eye_match.py", [b9, b10])

# 11. Profile fix (nose and chin forward)
run(11, "profile_fix.py", [b10, b11])

# 12. Iris mark (enlarge iris)
run(12, "iris_mark.py", [b11, b12])

# 13. Mouth interior (teeth & tongue)
run(13, "mouth_interior.py", [b12, b13])

# 14. Rig & skin (Rigify 404 bones)
run(14, "rig_skin.py", [b13, b14])

# 15. Feather rebuild (curved peacock feather with concentric eye)
run(15, "feather_rebuild.py", [b14, b15])

# 16. Crown back (repousse relief displacement)
run(16, "crown_back.py", [b15, b16])

# 17. Cloth build & static rig
run(17, "cloth_build.py", [b16, b17])
run("17b", "cloth_static.py", [b17, b17b])

# 18. Export master GLB
run(18, "export_glb.py", [b17b, final_glb])

print("\nARGON MASTER MODEL PIPELINE COMPLETE!")
print(f"Master Blend: {b17b}")
print(f"Master GLB:   {final_glb}")
