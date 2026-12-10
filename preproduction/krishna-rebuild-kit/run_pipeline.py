"""
Master Rebuild Pipeline for Krishna (Rebuild Kit PR #4)
Executes Steps 2 to 19 sequentially from raw TRELLIS 1536 meshes to final rigged character,
following the official instructions in preproduction/krishna-rebuild-kit/README.md.
"""
import os
import sys
import time
import subprocess

KIT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(KIT_DIR, "scripts")
MESHES = os.path.join(KIT_DIR, "meshes")
REF = os.path.join(KIT_DIR, "reference")
WORK = os.path.join(KIT_DIR, "work")
os.makedirs(WORK, exist_ok=True)

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
PYTHON = sys.executable

ENV = os.environ.copy()
ENV["HEAD_SCALE_MULT"] = "1.25"
ENV["FOREHEAD_RAISE"] = "0.014"
ENV["FACE_TOP"] = "0.056"

def run_step(step_num, desc, script_name, args, use_blender=True, skip_if_exists=None):
    print(f"\n[{step_num}/19] {desc}...")
    if skip_if_exists and os.path.exists(skip_if_exists) and os.path.getsize(skip_if_exists) > 0:
        print(f"  Already completed: {skip_if_exists}")
        return

    script_path = os.path.join(SCRIPTS, script_name)
    if use_blender:
        cmd = [BLENDER, "-b", "--python-exit-code", "1", "--python", script_path, "--"] + args
    else:
        cmd = [PYTHON, script_path] + args
        
    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    dt = time.time() - t0
    
    if res.returncode != 0:
        print(f"FAILED (code {res.returncode}):")
        print(res.stderr[-800:] if res.stderr else res.stdout[-800:])
        sys.exit(1)
        
    # Print interesting stdout lines
    for line in res.stdout.splitlines():
        if any(k in line for k in ["IMPORTED", "BOUNDING", "METARIG", "JOIN", "NECK", "FACE", "CHEST", "KEY", "PROFILE", "IRIS", "MOUTH", "RIG", "CLOTH", "GLB", "IoU", "SAVED", "RENDERED", "FEATHER", "CROWN"]):
            print("  ", line.strip())
    print(f"  Done in {dt:.1f}s")

def main():
    print("=" * 60)
    print("STARTING KRISHNA FULL REBUILD FROM SCRATCH (KIT PR #4)")
    print("=" * 60)
    
    body_glb = os.path.join(MESHES, "krishna_front_trellis2_1536.glb")
    head_glb = os.path.join(MESHES, "krishna_head_trellis2_1536.glb")
    approved_ref = os.path.join(REF, "krishna_closeup_approved.png")
    
    # Paths for sequential blend files
    b2_prepared = os.path.join(WORK, "02_prepared.blend")
    b3_joined   = os.path.join(WORK, "03_joined.blend")
    b4_head_fix = os.path.join(WORK, "04_head_fixed.blend")
    b5_polish   = os.path.join(WORK, "05_polished.blend")
    b6_face_prj = os.path.join(WORK, "06_face_projected.blend")
    b7_neck_mat = os.path.join(WORK, "07_neck_matched.blend")
    b8_chest    = os.path.join(WORK, "08_chest_projected.blend")
    b9_keys     = os.path.join(WORK, "09_face_keys.blend")
    b10_eye     = os.path.join(WORK, "10_eye_matched.blend")
    b10b_spk    = os.path.join(WORK, "10b_speckle_fixed.blend")
    b11_profile = os.path.join(WORK, "11_profile_fixed.blend")
    b12_iris    = os.path.join(WORK, "12_iris_marked.blend")
    b13_mouth   = os.path.join(WORK, "13_mouth_interior.blend")
    b14_rigged  = os.path.join(WORK, "14_rig_skinned.blend")
    b15_feather = os.path.join(WORK, "15_feather_rebuilt.blend")
    b16_crown   = os.path.join(WORK, "16_crown_back.blend")
    b17_cloth   = os.path.join(WORK, "17_cloth_built.blend")
    b17b_static = os.path.join(WORK, "17b_cloth_static.blend")
    final_glb   = os.path.join(WORK, "krishna_master.glb")
    critique_dir = os.path.join(WORK, "critique")
    
    # Step 2: Character prepare
    run_step(2, "Character Prepare (scale to 1.75m, metarig)", "character_prepare.py", [body_glb, b2_prepared, "1.75"], skip_if_exists=b2_prepared)
    
    # Step 3: Head join
    run_step(3, "Head Join (first pass)", "head_join.py", [b2_prepared, head_glb, b3_joined], skip_if_exists=b3_joined)
    
    # Step 4: Head fix
    run_step(4, "Head Fix (feather card removal, jaw & neck texture)", "head_fix.py", [b3_joined, b4_head_fix], skip_if_exists=b4_head_fix)
    
    # Step 5: Head polish
    run_step(5, "Head Polish (colour grade, crown jewels, smile key)", "head_polish.py", [b4_head_fix, approved_ref, b5_polish], skip_if_exists=b5_polish)
    
    # Step 6: Face project
    run_step(6, "Face Project (approved portrait onto face UVs)", "face_project.py", [b5_polish, approved_ref, b6_face_prj], skip_if_exists=b6_face_prj)
    
    # Step 7: Neck match
    run_step(7, "Neck Match (neck skin tone to face)", "neck_match.py", [b6_face_prj, b7_neck_mat], skip_if_exists=b7_neck_mat)
    
    # Step 8: Chest project
    run_step(8, "Chest Project (pearl necklaces & garlands)", "chest_project.py", [b7_neck_mat, approved_ref, b8_chest], skip_if_exists=b8_chest)
    
    # Step 9: Face keys
    run_step(9, "Face Keys (expression shape keys, mouth slit & cavity)", "face_keys.py", [b8_chest, b9_keys], skip_if_exists=b9_keys)
    
    # Step 10: Eye match & speckle fix
    run_step(10, "Eye Match (copy clean eye)", "eye_match.py", [b9_keys, b10_eye], skip_if_exists=b10_eye)
    run_step("10b", "Speckle Fix (remove cheek speckles)", "speckle_fix.py", [b10_eye, b10b_spk], skip_if_exists=b10b_spk)
    
    # Step 11: Profile fix
    run_step(11, "Profile Fix (nose & chin forward)", "profile_fix.py", [b10b_spk, b11_profile], skip_if_exists=b11_profile)
    
    # Step 12: Iris mark
    run_step(12, "Iris Mark (left iris enlargement)", "iris_mark.py", [b11_profile, b12_iris], skip_if_exists=b12_iris)
    
    # Step 13: Mouth interior
    run_step(13, "Mouth Interior (teeth and tongue before rigging)", "mouth_interior.py", [b12_iris, b13_mouth], skip_if_exists=b13_mouth)
    
    # Step 14: Rig & skin
    run_step(14, "Rig & Skin (Rigify generation & auto-skinning)", "rig_skin.py", [b13_mouth, b14_rigged], skip_if_exists=b14_rigged)
    
    # Step 15: Feather rebuild
    run_step(15, "Feather Rebuild (curved peacock feather bound to head bone)", "feather_rebuild.py", [b14_rigged, b15_feather], skip_if_exists=b15_feather)
    
    # Step 16: Crown back
    run_step(16, "Crown Back (relief & jewel stud displacement)", "crown_back.py", [b15_feather, b16_crown], skip_if_exists=b16_crown)
    
    # Step 17: Cloth build & static rig
    run_step(17, "Cloth Build (dhoti pleats & shawl sheets)", "cloth_build.py", [b16_crown, b17_cloth], skip_if_exists=b17_cloth)
    run_step("17b", "Cloth Static (bone-weighting to rig)", "cloth_static.py", [b17_cloth, b17b_static], skip_if_exists=b17b_static)
    
    # Step 18: Export GLB
    run_step(18, "Export GLB", "export_glb.py", [b17b_static, final_glb], skip_if_exists=final_glb)
    
    # Step 19: Visual critique loop
    run_step(19, "Critique Loop (Render front & side)", "critique_loop.py", [b17b_static, critique_dir])
    run_step("19b", "Critique Scoring (IoU, Gold & Skin share)", "critique_loop.py", ["--score", critique_dir], use_blender=False)
    
    print("\n" + "=" * 60)
    print("REBUILD PIPELINE FINISHED SUCCESSFULLY!")
    print(f"Final Blend: {b17b_static}")
    print(f"Final GLB:   {final_glb}")
    critique_file = os.path.join(critique_dir, "critique.md")
    if os.path.exists(critique_file):
        with open(critique_file, "r", encoding="utf-8") as f:
            print("\n" + f.read())
    print("=" * 60)

if __name__ == "__main__":
    main()
