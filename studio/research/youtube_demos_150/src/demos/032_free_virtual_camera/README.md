Demonstrates study 032's virtual-camera idea (real operator movement recorded into a CG scene) for free: a phone-gyro handheld layer in Blender for S1E01 sc01 S01 (24 mm push-in) and teaser A07 (camera shake on each hit), and an Unreal 5.9 VCam + Take Recorder setup in the EP01 duel level for teaser A02 (extreme wide push-in).

# 032 free virtual camera (from study 032, FilmCore "Hollywood Spent $237M. I Spent $0 (Almost) And Remade AVATAR!")

He bought a camera rig, a VR controller and a monitor so his real hand movement drove the Unreal camera. We get the
same human feel with the phone sai already owns.

## Files
- `phone_handheld_cam.py` (Blender 5.x): reads a gyroscope CSV from any free sensor-logger phone app, integrates it,
  removes slow drift (high-pass, 1.5 s), and keys the wobble on a `HANDHELD_<camera>` parent empty, so the authored
  move (push-in, crane) is kept and the human motion rides on top. `--gain` sets how shaky (0.5 calm, 2 for A07 hits).
- `ue_vcam_setup.py` (Unreal 5.9 editor): opens `L_EP01_Duel`, spawns `EP01_VCAM` (24 mm, 2.39:1 filmback, tracking
  focus) at the A02 start, adds a VCam component when the Virtual Camera plugin is on, and makes
  `SEQ_A02_vcam` (5 s at 24 fps, camera cut) for Take Recorder.

## Run on sai's PC
```
rem 1 record 10 s of gyro while "operating" the push-in, export CSV to C:\Users\dharm\MahabharatBuild\vcam\s01_gyro.csv
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\032_free_virtual_camera\phone_handheld_cam.py -- --csv vcam\s01_gyro.csv --cam CAM_S01_hermitage_dawn --gain 0.6
rem add --save only on a copy of the set file
rem 2 Unreal: open the 5.9 project, Tools > Execute Python Script > youtube-study\demos\032_free_virtual_camera\ue_vcam_setup.py
```
Free. Only the phone and software already installed.

## What the result should look like
S01: the slow push-in now breathes, a few tenths of a degree of drift and a soft settle, like a person holding a camera
on a still morning. A07 with `--gain 2`: short jolts on each hit. In Unreal, `EP01_VCAM` sits behind Arjuna's side
looking across the ring; Take Recorder records a camera you move in the viewport or from the iOS VCAM app.
