"""PIL playblast of the synthetic BVH mace swing, retargeted with the repo pipeline onto the stand-in rig at Bhima's
height (1.98 m). Left, grey: the source landmarks (bvh_adapter output). Right, gold: the baked rig, with a 1.5 m mace
along the hands. Writes the .blend and the MP4.

    python3 playblast_swing.py [--blend-out X.blend] [--mp4 X.mp4]
"""
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import bvh_adapter as A          # noqa: E402
import synth_bvh as S            # noqa: E402


def main():
    args = sys.argv[1:]
    blend_out = args[args.index("--blend-out") + 1] if "--blend-out" in args else \
        "/mnt/project-files/choreography/blend/mocap/bhima_bvh_mace_swing.blend"
    mp4 = args[args.index("--mp4") + 1] if "--mp4" in args else \
        "/mnt/project-files/choreography/previews/mocap/bhima_bvh_mace_swing_retarget.mp4"
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from PIL import Image, ImageDraw
    import freemocap_io as fio
    tmp = pathlib.Path(tempfile.mkdtemp())
    bvh = S.write_bvh(str(tmp / "synthetic_mace_swing.bvh"))
    A.convert(bvh, tmp / "mace_swing", fps=24)
    rig, res, skel, rep = A.retarget_to_blend(tmp / "mace_swing", blend_out, height=1.98, fps=24, hero="bhima")
    Xa, _ = fio.to_hero_frame(np.load(tmp / "mace_swing" / "output_data" / "mediapipe_body_3d_xyz.npy"))
    sc = bpy.context.scene
    cam = bpy.data.objects.new("PB_cam", bpy.data.cameras.new("PB_cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (3.2, -6.2, 1.6); cam.data.lens = 35
    d = Vector((0.0, 0.2, 1.05)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    W, H = 640, 360
    off = np.array([-1.3, 0.0, 0.0])

    def proj(p):
        v = world_to_camera_view(sc, cam, Vector(tuple(float(x) for x in p)))
        return (v.x * W, (1 - v.y) * H)
    I = A.IDX
    src_lines = [("left_shoulder", "left_elbow"), ("left_elbow", "left_wrist"), ("right_shoulder", "right_elbow"),
                 ("right_elbow", "right_wrist"), ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
                 ("right_hip", "right_knee"), ("right_knee", "right_ankle"), ("left_shoulder", "right_shoulder"),
                 ("left_hip", "right_hip"), ("left_ankle", "left_foot_index"), ("right_ankle", "right_foot_index")]
    frames_dir = tmp / "frames"; frames_dir.mkdir()
    F = res["report"]["frames_out"]
    for f in range(F):
        sc.frame_set(f + 1)
        im = Image.new("RGB", (W, H), (24, 22, 30)); dr = ImageDraw.Draw(im)
        g = [proj((x, y, 0)) for x, y in ((-3, -1.5), (3, -1.5), (3, 2.5), (-3, 2.5))]
        dr.polygon(g, fill=(52, 46, 40))
        X = Xa[f] + off
        for a, b in src_lines:
            dr.line([proj(X[I[a]]), proj(X[I[b]])], fill=(150, 150, 160), width=4)
        hc = 0.5 * (X[I["left_ear"]] + X[I["right_ear"]])
        c = proj(hc); dr.ellipse([c[0] - 7, c[1] - 9, c[0] + 7, c[1] + 9], outline=(150, 150, 160), width=3)
        mw = rig.matrix_world
        for pb in rig.pose.bones:
            if pb.name.startswith(("f_", "thumb")) or "ik" in pb.name or pb.name in ("root",):
                continue
            h, t = mw @ pb.head, mw @ pb.tail
            wdt = 9 if pb.name in ("torso", "chest") else 6
            dr.line([proj(h), proj(t)], fill=(214, 170, 70), width=wdt)
        hl = np.array(mw @ rig.pose.bones["hand_fk.L"].head); hr = np.array(mw @ rig.pose.bones["hand_fk.R"].head)
        fa = np.array((mw @ rig.pose.bones["hand_fk.L"].tail) - (mw @ rig.pose.bones["hand_fk.L"].head))
        fb = np.array((mw @ rig.pose.bones["hand_fk.R"].tail) - (mw @ rig.pose.bones["hand_fk.R"].head))
        grip = 0.5 * (hl + hr); dirv = fa / np.linalg.norm(fa) + fb / np.linalg.norm(fb); dirv /= np.linalg.norm(dirv)
        a0, a1 = grip - 0.25 * dirv, grip + 1.25 * dirv
        dr.line([proj(a0), proj(a1)], fill=(190, 190, 200), width=5)
        c = proj(a1); dr.ellipse([c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10], fill=(170, 170, 185))
        dr.text((10, 8), f"BVH (synthetic) -> bvh_adapter -> moves pipeline -> stand-in 1.98 m   f{f + 1:03d}  {f / 24:4.2f}s",
                fill=(230, 230, 230))
        dr.text((10, 340), "grey: source landmarks   gold: baked rig + 1.5 m mace", fill=(200, 200, 200))
        im.save(frames_dir / f"f{f:04d}.png")
    pathlib.Path(mp4).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", str(frames_dir / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=True)
    Image.open(frames_dir / f"f{int(0.75 * 24):04d}.png").save(pathlib.Path(mp4).with_suffix(".peak.png"))
    print(mp4, blend_out, F, "frames")


if __name__ == "__main__":
    main()
