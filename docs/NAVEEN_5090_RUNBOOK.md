# Naveen's RTX 5090 runbook

Hi Naveen. This is a step-by-step guide to the jobs we'd like your Alienware (RTX 5090, Windows 11) to run for the
Mahabharat teaser "The Anjalika". Do the parts in order. Each one says what you should see when it works and what to send
back when it doesn't.

These are the tasks from [`NEXT_TASKS.md`](NEXT_TASKS.md) that need your PC:

| Task | What | Part |
|---|---|---|
| 8 | Install the free tools and check them | 1 to 3 |
| 9 | Test TRELLIS.2 on one prop | 4 |
| 11 | Benchmark EEVEE on teaser shot A06 | 5 |
| 10 | Test image-to-video on the three AI shots A02, A08, A21 | 6 |
| 7 | Render the teaser finals overnight (as shots become ready) | 7 |

The short version, once parts 1 to 3 are done: one command runs a whole night and checks the results (part 7, step 4):

```powershell
cd C:\dev\mahabharat
powershell -NoProfile -ExecutionPolicy Bypass -File studio\tools\moves_automation\run_overnight.ps1
```

---

## Part 0. Before you start

**Nothing runs on your PC unless you choose to run it** (decision B, 9 December 2026). Claude writes scripts and notes;
you decide when to start them, and you can stop any of them at any time.

What these scripts do:

- install free tools (Git, Python 3.13, Blender, FFmpeg and a few others) and clone the project repo to `C:\dev\mahabharat`;
- render shots with Blender on your GPU, one at a time, into a folder under your user folder
  (`%USERPROFILE%\MahabharatRenders\ep01_teaser`);
- if you set it up, run an image-to-video model that **you** install (Wan 2.2 or LTX), on frames from our own project.

What they never do:

- upload anything anywhere, or sign in to any cloud account (they don't have any keys);
- delete or overwrite a render (finished frames are kept and skipped next time);
- change Windows settings. While the overnight queue runs, it asks Windows not to go to sleep; that request ends when the
  queue stops. Your screen can still turn off.
- push to GitHub. If you change something, use your own branch and a pull request for sai.

**Time and disk.** Part 1 takes about an hour (mostly downloads). The overnight queue needs at least 40 GB free on the
drive with your user folder (the queue stops by itself below that). TRELLIS (part 4) needs about 60 GB on `C:`.

When something fails, stop at that step and send the last 30 lines of the screen or the log file the step names. Don't
reinstall things at random.

---

## Part 1. Install and check (task 8)

The install script is [`studio/setup/install_workstation.ps1`](../studio/setup/install_workstation.ps1). It is safe to run
again: each step skips what is already there, and it never deletes anything.

1. Close Blender and Unreal.
2. Download just that one file from GitHub (or copy it from sai), open **PowerShell** (not as admin) in the folder where
   it is, and run:

   ```powershell
   powershell -ExecutionPolicy Bypass -File install_workstation.ps1
   ```

   It installs Git, Python 3.13, Node.js, the GitHub CLI, Blender and the Epic Games Launcher with `winget`, clones the repo to
   `C:\dev\mahabharat`, makes a Python 3.13 environment (`.venv`) with the studio packages (bpy 5.3.0, numpy, Pillow,
   scipy, soundfile, OpenTimelineIO), installs Krita, FFmpeg, Java 21 and Rhubarb (`studio\setup\install_pc.ps1`) and
   Playwright with Chromium (only for recording animatics), and renders an EEVEE test picture three times. Git may open a
   browser once to sign you in to GitHub with your own account. Each part starts with a line beginning `==`, so you can
   see where it is.
3. When it ends, it prints a report under **"== What is installed"**. To print only that report again later:

   ```powershell
   cd C:\dev\mahabharat
   powershell -ExecutionPolicy Bypass -File studio\setup\install_workstation.ps1 -CheckOnly
   ```

### What a good report looks like

| Line | Good | If not |
|---|---|---|
| first line (from `nvidia-smi`) | `NVIDIA GeForce RTX 5090, <driver version>, 32607 MiB` (or close) | `nvidia-smi MISSING`: install the NVIDIA Studio or Game Ready driver from the NVIDIA App, restart, run `-CheckOnly` again |
| `Windows long paths` | `on` | `OFF`: see "Long paths" below |
| `git`, `py`, `node`, `npm`, `gh`, `ffmpeg`, `wsl` | `ok` | `MISSING`: open a **new** PowerShell window (the new PATH only shows there) and run `-CheckOnly` again; if still missing, run the install again |
| `blender` | `BLENDER_VERSION 5.3.x` and its path, and no warning under it | a yellow `WARNING: the repo's .blend files are saved in Blender 5.3; use 5.3.`: see part 2 |
| `Unreal` | `UE_5.8` | `not found (...)`: not needed for these jobs |
| `rhubarb` | `ok` | not needed for these jobs |
| `bpy`, `numpy`, `PIL`, `scipy`, `soundfile`, `opentimelineio` | `ok` with a version | `MISSING (...)` or `repo venv not found at ...`: see the table below |

The EEVEE test (960x540, 8 samples) prints three lines like `EEVEE frame 1: 0.9 s` (the numbers are yours to report;
there is no target yet) and writes `C:\dev\mahabharat\eevee_test.png`. Open the picture: it should show Blender's default
grey cube. If no `EEVEE frame` lines appear, Blender was not found: run `-CheckOnly` and look at the `blender` line.

At the very end it prints **"Next, by hand"**: five things the script does not do (long paths, Unreal in the Epic Games
Launcher, the MahabharataWorld project, ticking OptiX in Blender, your own git branch). Only long paths and OptiX matter
for the jobs in this runbook.

`studio/setup/check_stack.sh` is the same check for Linux (the cloud machines, or WSL). On Windows, `-CheckOnly` is the check.

### Common install failures

| What you see | Why | Fix |
|---|---|---|
| `winget` is not recognized | App Installer is missing or old | Microsoft Store > App Installer > Update, then run the script again |
| `Keep the repo out of OneDrive` | the repo folder is inside OneDrive | use the default `C:\dev\mahabharat`, or `-RepoDir D:\dev\mahabharat` |
| `running scripts is disabled on this system` | PowerShell's script policy | start it exactly as shown, with `powershell -ExecutionPolicy Bypass -File ...` |
| `py -3.13` not found right after Python installed | PATH not refreshed in this window | close PowerShell, open a new one, run the script again |
| `pip install` fails on `bpy==5.3.0` | the venv is not Python 3.13 | delete nothing; run `C:\dev\mahabharat\.venv\Scripts\python.exe --version` and send it |
| `git clone` asks for a sign-in and fails | GitHub sign-in in the browser was closed | run the script again and finish the sign-in |
| long paths `OFF` | Windows default | in an **admin** PowerShell: `New-ItemProperty -Path HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force` (the script prints this line too) |

---

## Part 2. Blender 5.3 only (decision E)

Season 1 is locked to **Blender 5.3**. The repo's `.blend` files are saved in 5.3; an older Blender can lose data and a
newer one must not save season-1 files. `winget` installs the newest Blender it knows, which may not be 5.3, so check:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --version
```

(Use the folder name you actually have under `C:\Program Files\Blender Foundation\`.) The first line should start with
`Blender 5.3`. If your only Blender is another version, install 5.3 next to it from blender.org's list of previous
versions, then tell the queue which one to use (part 7, step 2), or for this PowerShell window only:

```powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
```

The overnight queue checks the version itself before any Blender job and refuses anything that isn't 5.3.

---

## Part 3. Driver, CUDA and OptiX: checks, not guesses

We haven't run anything on a 5090 yet, so treat these as checks and report what you see:

1. **Driver.** `nvidia-smi` in PowerShell shows the card name, the driver version and about 32 GB of memory. Note the
   driver version in your report. If Blender or TRELLIS complain about the GPU, update the driver first.
2. **EEVEE** (the engine for the finals) uses the graphics driver directly. It needs no CUDA install. If the EEVEE test
   frame in part 1 rendered, EEVEE works.
3. **Cycles on the GPU (OptiX).** Open Blender 5.3 > Edit > Preferences > System > Cycles Render Devices > **OptiX**. The
   RTX 5090 should be listed; tick it. If it isn't listed, or only under CUDA, write down exactly what you see. The queue
   uses Cycles only if sai asks for it (`build --engine cycles`); it then picks OptiX itself.
4. **CUDA inside WSL** (only for TRELLIS, part 4). The Windows driver also drives the GPU inside WSL; never install an
   NVIDIA driver inside Ubuntu. The TRELLIS install script installs its own CUDA compiler inside WSL and checks the 5090's
   support (`sm_120`) on its own.

---

## Part 4. TRELLIS.2 on one prop (task 9)

TRELLIS.2 turns a picture into a 3D model. It runs inside WSL (Ubuntu) on your GPU and never shuts your PC down.

1. Do **parts A to E** of [`studio/tools/trellis/NAVEEN_RUN_GUIDE.md`](../studio/tools/trellis/NAVEEN_RUN_GUIDE.md): WSL
   with Ubuntu, `nvidia-smi` inside Ubuntu, the repo clone inside Ubuntu, `install_trellis2_wsl.sh`, and your own
   Hugging Face licence and login. (Use the branch sai tells you; this guide's scripts are on the repo's current branch.)
2. One prop: Karna's bow, already prepared as a square cut-out. In the Ubuntu window:

   ```bash
   mkdir -p ~/trellis_in ~/trellis_out
   cp ~/mahabharat/studio/cast/karna/model/trellis_in/karna_bow.png ~/trellis_in/
   ls ~/trellis_in          # only karna_bow.png should be there: the script makes a model of every PNG in it
   cd ~/mahabharat
   bash studio/tools/trellis/run_local.sh 1024_cascade
   ```

   The first run downloads the models (many GB) and can take a while. It is finished when it prints `ALL_DONE`.
3. **Good:** a new `.glb` file in `~/trellis_out/` whose name starts with `karna_bow_`. Copy it to Windows to look at it:
   `mkdir -p /mnt/c/dev && cp ~/trellis_out/*.glb /mnt/c/dev/` and drag it into Blender (File > Import > glTF 2.0).
   **If not:** if it stops with `TRELLIS.2 not found`, the install (step 1) did not finish; with `no PNGs in ~/trellis_in/`,
   repeat the `cp` line. For anything else send the last 30 lines of the log (`tail -n 30 ~/trellis_out/batch_local.log`).
4. **Send back:** `~/trellis_out/batch_local.log`, the minutes it took (the `START` and `END` lines in the log) and the
   `.glb` (through a shared folder or sai; it is too big for chat).

Never run `run_batch.sh`, `run_chariot.sh`, `run_web.sh` or `run_karna_v3.sh` on your PC: they were written for the cloud
machine, and `run_chariot.sh` and `run_web.sh` start by scheduling a **shutdown of the computer**. On your PC use only
`run_local.sh` (this part) and the scripts the TRELLIS guide names. The full resolution test is part G of the TRELLIS
guide, when sai asks.

---

## Part 5. EEVEE benchmark on shot A06 (task 11)

A06 is Karna's seven-arrow volley (5 s, 120 frames). It is the one teaser shot that already has a full shot script, so it
is the benchmark. The queue does it for you as its first GPU job, `A06_bench_eevee`: it builds the shot file once, then
renders the first second (24 frames) on the GPU at 1920x1080 with EEVEE and times it.

Do part 7, steps 1 and 2 first (PowerShell in the repo, your settings). Then run the benchmark on its own:

```powershell
cd C:\dev\mahabharat
$rq = "studio\tools\moves_automation\render_queue_dispatcher.py"
py -3.13 $rq run --only A06_bench_eevee
py -3.13 $rq report
```

`--only A06_bench_eevee` also runs the job it needs first, `PREP_kurukshetra_models`, which builds the 19 battle models
(armies, chariots, elephants, tents) for the field around Karna. That part is CPU only and short (under a minute on a cloud
CPU); it is skipped once the models exist.

**Good:** the report has a **Benchmark** section such as "render_eevee took 0:02:10 for 24 frames at 1920x1080, about
5.4 s a frame" (made-up numbers). The frames are in
`%USERPROFILE%\MahabharatRenders\ep01_teaser\jobs\A06_eevee\frames\` (`0000.png` to `0023.png`); open a few.
Close games, ComfyUI and other GPU programs during the benchmark: they spoil the numbers.

**If not:** if `run` prints `BLOCKED:` or `blocked:` with a reason, find the reason in part 10. If the job ends `failed`,
`status` and `report.md` name its log: send the last 30 lines of that log.

### Cloud CPU baseline (so your number has something to beat)

Claude ran the same A06 benchmark steps on the cloud machine on 2026-12-11: Blender 5.3.0 (as a Python module), a
4-core Intel Xeon at 2.1 GHz, **no GPU at all**. Building the shot file (`build_scene`, the job's step 1) took
**8 s**. Then the render step, with the same render settings the queue gives Blender (its `blender-setup`), at full
size and, for EEVEE, also at half size:

| Engine (cloud CPU, no GPU) | Samples | Size | First frame | Next frame | 24 frames would take |
|---|---|---|---|---|---|
| Cycles, CPU | 16 | 1920x1080 | 57.5 s | 51.7 s | about 21 min |
| EEVEE, software OpenGL (no GPU) | 64 | 1920x1080 | 607 s (10 min) | over 290 s (stopped there) | hours |
| EEVEE, software OpenGL (no GPU) | 16 | 960x540 | 158 s | 160 s | about 64 min |
| Cycles, CPU, run by the queue itself (`A06_bench_cycles`) | 4 | 1920x1080 | 18.3 s | 18.0 s | 7 min 12 s (measured) |
| the same, vertical 9:16 (`build --aspect 9:16`, `A06_bench_cycles_916`) | 4 | 1080x1920 | 18.4 s | 18.5 s | 7 min 25 s (measured) |

The last two rows are the whole job run by the dispatcher (`run --only A06_bench_cycles`, then `report` and `verify`: 24/24
frames, OK each). The cloud has no `blender` program, so a small stand-in passed the queue's exact Blender command line to
Blender 5.3 loaded as a Python module. That run found one real problem, now fixed: the render command used to end with
`--cycles-device OPTIX`, which Blender's Cycles also reads by itself and then refuses to render on a PC without OptiX.
The queue now asks for OptiX, falls back to CUDA, then to the CPU, and the job's log says which it used.

These are a floor, not a target: EEVEE is made for a GPU, and on the cloud it had to draw with the CPU. **The 5090 should
be much faster** (we expect a few seconds a frame or less for EEVEE at 64 samples; your number will tell). Fill in
your numbers from `report.md` and send them:

| Engine (your RTX 5090) | Samples | Size | First frame | Seconds a frame | 24 frames took |
|---|---|---|---|---|---|
| EEVEE (`A06_bench_eevee`) | 64 | 1920x1080 | | | |
| Cycles, OptiX (optional: `build --engine cycles`, then `run --only A06_bench_cycles`) | 128 | 1920x1080 | | | |

---

## Part 6. AI plates for A02, A08 and A21 (task 10)

Three teaser shots are wides with no hero action (decision A): **A02** (the two armies, wide), **A08** (the sky filling
with arrows) and **A21** (the column of light rising into the sun). For these we test open image-to-video models, always
starting from our own frame, and compare the result with the 3D version. Nothing from this test is used without sai's
review.

1. **Install a model yourself.** ComfyUI with Wan 2.2 (image to video) is the main route (see
   [`WORKFLOW.md`](WORKFLOW.md), stage 8); LTX-Video is the second. Follow their own install instructions. Before any result
   is used, check that the model's licence allows commercial use ([`RULES.md`](RULES.md), licences). The queue has no way
   to install or download a model.
2. **The inputs** are already in the repo. Each job writes its prompt to `prompt.txt` in its output folder:
   - frame: what each shot card asks for. A02 and A08 start from our own 3D layout render
     (`studio\episodes\ep01_arjuna_vs_karna\layout\A02.jpg`, `A08.jpg`; simple stand-in figures). A21 starts from its key
     frame (`keyframes_nb3\best\A21.jpg`), which is still a **candidate**: sai has not locked it yet (task 4). So this is
     a test of the route, not a final. sai can point a shot at another frame in the settings (`ai > input_frames`);
   - prompt: the shot's block in `studio\episodes\ep01_arjuna_vs_karna\motion_prompts.md`, without its Sound line;
   - negative prompt: the `NEGATIVE` line of `studio\tools\gen_video.py`;
   - length: the shot's length at 24 fps (5 s gives 120 frames, rounded up to 121 because Wan wants 4n+1 frames).
3. **Tell the queue how to run your model.** In your settings file (part 7, step 2), fill
   `ai > models > wan2.2 > command`. Until you do, the three AI jobs show as `blocked: the wan2.2 command is not set yet`.

   **With ComfyUI (easiest).**
   1. Build a Wan 2.2 image-to-video workflow in ComfyUI that works by hand on `A02.jpg`.
   2. Type these placeholders into its fields: `__INPUT_IMAGE__` in the Load Image node's image name, `__PROMPT__` in
      the positive prompt, `__NEGATIVE__` in the negative prompt, `__SEED__`, `__STEPS__`, `__FRAMES__` (length),
      `__WIDTH__`, `__HEIGHT__`, `__FPS__` where the workflow has those, and `__OUTPUT_PREFIX__` as the save node's
      filename prefix. If a field won't take text, leave its real value; only `__INPUT_IMAGE__` is required.
   3. Save it with **Export (API)** (in the Workflow menu) as, for example, `C:\ComfyUI\mahabharat\wan22_i2v_api.json`.
      The normal save does not work here.
   4. Copy `ai > command_examples > comfyui` from your settings file into `ai > models > wan2.2 > command`, and change
      the two paths in it: the workflow file, and your ComfyUI `input` folder.
   5. Start ComfyUI before the queue. The queue copies the frame into ComfyUI's `input` folder, sends the workflow to
      the ComfyUI on your own PC (`127.0.0.1:8188`; it refuses any other address), waits, and copies the finished video
      into the job's folder.

   **With a command-line runner.** Put the command as a list, one item per word, with these placeholders where the
   values go: `{python}` `{input_frame}` `{prompt}` `{prompt_file}` `{negative}` `{out}` `{steps}` `{seed}`
   `{num_frames}` `{fps}` `{width}` `{height}`. The command must write its video into `{out}`; a job that writes nothing
   counts as failed. Set `cwd` to the runner's folder if it needs one. Example shape (check every flag against your
   runner's own README; these names are only an illustration):

   ```json
   "command": ["C:\\wan\\venv\\Scripts\\python.exe", "generate.py", "--image", "{input_frame}",
               "--prompt", "{prompt}", "--frame_num", "{num_frames}", "--save_file", "{out}\\take.mp4"],
   "cwd": "C:\\wan\\Wan2.2"
   ```

4. **LTX as well.** Rebuild the queue with both models (`py -3.13 $rq build --ai-models wan2.2,ltx`) and fill
   `ai > models > ltx > command` the same way. The LTX jobs end in `_ai_ltx` (for example `A02_ai_ltx`). Run them with
   the `py -3.13 $rq run ...` commands: `run_overnight.ps1` builds its own queue with Wan 2.2 only.
5. Try one shot first: `py -3.13 $rq run --only A02_ai_wan22`. **Good:** the job ends `done` and a video is in
   `%USERPROFILE%\MahabharatRenders\ep01_teaser\jobs\A02_ai_wan22\` next to `prompt.txt`. **If not:** a job whose
   command wrote nothing into that folder counts as failed (`the command ended without writing anything into ...`); the
   ComfyUI messages are in part 10. Send the job's log (`report.md` names it).

---

## Part 7. The overnight queue

The queue script is [`studio/tools/moves_automation/render_queue_dispatcher.py`](../studio/tools/moves_automation/render_queue_dispatcher.py).
It needs only Python 3.13. The job list is `render_queue.json` next to it, built from the teaser's 22 shots.

**Today only a few jobs can run.** What can run now: the battle models (`PREP_kurukshetra_models`), the A06 benchmark,
the full A06 render, and the three AI shots once part 6 is set up.

**14 shots wait on the filmed battle moves** (sai films them; `moves_map.py` says which move goes in which shot). They
show as `waiting_on_capture` with the move number, for example `ASM_A16 ... waiting on the filmed move07
(jump_wheel_heave)`. You don't need to do anything for them: each shot has two jobs, an **assemble** job (`ASM_A16`: the
layout scene plus the captured move become one shot file, `A16_scene.blend`, on the CPU) and right after it the
**render** job (`A16_eevee`). They start by themselves on the next run once the move's retarget output is in the
captures folder (part 7, step 6). Four shots (A01, A09, A12, A18) need no filmed move but have no shot script yet; they
show as `blocked` with the reason. Each time sai or Claude adds a script, you pull the repo and the next run picks it up.

### 1. Open PowerShell in the repo

```powershell
cd C:\dev\mahabharat
git pull                      # only if sai asked you to update; it never touches your renders
$rq = "studio\tools\moves_automation\render_queue_dispatcher.py"
```

### 2. Your settings, once

```powershell
py -3.13 $rq init-settings
notepad "$env:USERPROFILE\.mahabharat\render_queue_settings.json"
```

`init-settings` prints `wrote ...render_queue_settings.json` the first time. If the file is already there it prints
`... exists already; edit it (nothing was changed)`: that is fine, it never overwrites your file.

Empty values (`""`) mean "find it automatically". The ones you may want to change:

| Setting | Default | Change it when |
|---|---|---|
| `blender` | found automatically: `BLENDER_EXE`, then `blender` on PATH, then a 5.3 folder under `C:\Program Files\Blender Foundation` | you have more than one Blender: put the full path of 5.3's `blender.exe` |
| `out_root` | `%USERPROFILE%\MahabharatRenders\ep01_teaser` | you want renders on another drive, e.g. `D:\MahabharatRenders\ep01_teaser` (never inside OneDrive) |
| `width`, `height` | 1920, 1080 | sai asks for another size (use a new `out_root` then, so old and new frames don't mix) |
| `eevee_samples` | 64 | sai asks |
| `min_free_disk_gb` | 40 | no new job starts below this much free space |
| `gpu > pause_above_c` / `resume_below_c` / `kill_above_c` | 83 / 75 / 92 °C | see part 9 |
| `gpu > min_free_vram_mb` / `vram_wait_min` | 6000 MB / 20 min | see part 9 |
| `max_attempts` | 2 | sai asks for more tries per job |
| `ai > models > ...` | not set | part 6 |
| `captures_dir` | `<out_root>\_captures` | sai's captured moves are somewhere else (step 6) |
| `capture_accept` | `["pass", "warn"]` | sai asks you to also try takes whose report says `fail` |
| `vertical > width`, `height` | 1080, 1920 | sai asks for another vertical size (step 7) |
| `assemble > command` | runs `assemble_shot.py` in Blender | only if sai asks |

Windows paths in this file need double backslashes: `"D:\\MahabharatRenders\\ep01_teaser"`.

### 3. Look before you run (dry run)

```powershell
py -3.13 $rq run --dry-run
```

This starts nothing and writes nothing. It prints, in order, every job that would run with its exact commands, and every
blocked job with its reason. Check that the Blender path is your 5.3 and the output folder is where you want it.

**Good:** the top lines show `blender:` with your 5.3 path and `output folder:` where you want it, and it ends with
`... job(s) would run.` (today about three: the battle models, the A06 benchmark and the full A06 render).
**If not:** `blender: NOT FOUND`: set `blender` in your settings (step 2) or `BLENDER_EXE` (part 2). The dry run does
not check the Blender version (the real run does, before the first Blender job). Any `BLOCKED:` reason: see part 10.

### 4. Run it overnight: one command

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File studio\tools\moves_automation\run_overnight.ps1
```

It first checks that no other queue is running, then does the night in five logged steps. The logs go to
`%USERPROFILE%\MahabharatRenders\ep01_teaser\overnight\<date_time>\` (`1_build.log`, `2_dry_run.log`, `3_run.log`,
`4_verify.log`, `5_report.log`, and `overnight.log` with the times):

0. **Checks that no other queue is running.** If one is, it says `Not starting: another render run is going` and stops.
1. **Builds the queue** into the output folder (`render_queue_overnight.json`), so your git checkout stays unchanged.
2. **Dry run**: prints what would run, what waits on filmed moves and what is blocked.
3. **Runs until 07:00.** Same rules as below.
4. **Checks the renders** and writes `verify.md` (see step 5).
5. **Writes `report.md`**, with those checks in it.

**Good:** the last lines say `overnight run finished.` and `send sai: ...report.md, ...verify.md and the folder ...`.
**If not:** the last line says what ended it (for example `run ended with exit code 1`, or `some renders FAILED the checks
(verify.md)`); send `report.md`, `verify.md` and the `overnight\<date_time>` folder (part 8). If you stop it with Ctrl+C,
steps 4 and 5 don't run: run `verify` and `report` by hand (step 5).

It finds Blender by itself (your `BLENDER_EXE`, then `blender` on PATH, then a `Blender 5.3` folder under
`C:\Program Files\Blender Foundation`) and Python (the repo's `.venv`, then `py -3`, then `python`). Useful options:

| Option | What it does |
|---|---|
| `-Until 06:30` | stop starting new jobs at 6:30 instead of 7:00 |
| `-Only A06` | only these jobs or shots (and what they need first) |
| `-Aspect both` | also render the vertical 9:16 versions for Shorts (step 7) |
| `-Engine cycles` | Cycles instead of EEVEE |
| `-Blender "D:\Blender 5.3\blender.exe"` | use this Blender |
| `-DryRunOnly` | stop after the dry run (nothing starts) |
| `-OutRoot D:\MahabharatRenders\ep01_teaser` | another output folder (or set `out_root` in your settings) |
| `-CapturesDir D:\captures` | where sai's captured moves are (step 6) |
| `-Settings D:\my_settings.json` | another settings file than yours in `%USERPROFILE%\.mahabharat` |
| `-Python C:\path\to\python.exe` | use this Python (3.10 or newer) |
| `-NoBuild` | reuse last night's `render_queue_overnight.json` instead of building it again |

If Windows says "running scripts is disabled on this system", use exactly the `powershell -NoProfile -ExecutionPolicy
Bypass -File ...` line above: it allows this one script for this one run and changes no setting.

**Every night by itself (optional).** This prints the lines that register a Windows Scheduled Task; it registers nothing
itself. Read them, then paste them into PowerShell if you want it:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File studio\tools\moves_automation\run_overnight.ps1 -PrintScheduledTask -TaskTime 23:30
```

The task runs as you, only while you're logged on (so Blender sees the GPU), and wakes the PC for it. Remove it any time
with `Unregister-ScheduledTask -TaskName 'Mahabharat overnight renders' -Confirm:$false`.

**The same by hand**, step by step:

```powershell
py -3.13 $rq run --until 07:00
```

- One GPU job at a time, in priority order: the battle models, the A06 benchmark, then grade S, A, B, C shots in teaser
  order.
- `--until 07:00`: no new job starts after 7 am; a job already running finishes.
- Each job has a time limit. A failed job is retried once more (`max_attempts` 2), then left as `failed` and the queue
  moves on.
- You don't need to watch it. Leave the PowerShell window open (minimising is fine).
- Ran out of time, or stopped it? Run the same command again: finished jobs are skipped and half-finished renders keep
  their finished frames.

### 5. In the morning

```powershell
py -3.13 $rq status
py -3.13 $rq verify
py -3.13 $rq report
```

If the night ran through `run_overnight.ps1` with any option such as `-Aspect both`, `-Engine cycles` or `-Only`, point
these at the queue it built (it is in the output folder), so the jobs listed are the ones that ran. Put `--queue` before
the command word:

```powershell
$q = "$env:USERPROFILE\MahabharatRenders\ep01_teaser\render_queue_overnight.json"
py -3.13 $rq --queue $q status
```

`status` prints one line per job (done, failed, waiting_on_capture, blocked, pending). `verify` checks every finished job
and writes `verify.md` (run_overnight.ps1 does this for you):

- **every frame is there**: frame count = seconds x 24 (A06: 5 s = 120 frames, `0000.png` to `0119.png`; the benchmark
  is the first 24), none empty or cut off;
- **the right size and shape**: 1920x1080 (16:9) for finals, 1080x1920 (9:16) for the vertical versions;
- **no broken pictures**: no frame fully black, fully white or one flat colour, and a frame that is mostly pink (Blender's
  "texture missing" colour) is flagged. This needs Pillow. The repo's `.venv` has it (the `PIL ok` line in part 1), and
  run_overnight.ps1 uses that Python; for the `py -3.13` commands above, install it once with
  `py -3.13 -m pip install pillow`. Without it this check is skipped and `verify.md` says so;
- **videos** (the A06 web preview, the AI takes): the right length and shape, if `ffprobe` (part of ffmpeg) is installed;
  without it the length is not checked and `verify.md` says so.

Each job gets **OK**, **WARN** (have a look), **FAIL** (send `verify.md` to sai), **PARTIAL** (not finished yet) or
**SKIP** (nothing to check yet). `verify` changes and deletes nothing. `report` writes
`%USERPROFILE%\MahabharatRenders\ep01_teaser\report.md` with the checks in it.

Other useful options for `run`: `--only A06_eevee` (one job; shot ids such as `A06` work too), `--max-jobs 1`,
`--retry-failed` (give failed jobs fresh tries after you fixed something). `verify --only A06` checks one shot.

### 6. When sai's filmed moves arrive

sai (or Claude) turns each filmed move into a "captured" move with the retarget script, and sends you its output folder,
or asks you to run it. Put that folder at the captures folder, `%USERPROFILE%\MahabharatRenders\ep01_teaser\_captures\`
(or set `captures_dir` in your settings, or pass `-CapturesDir` to run_overnight.ps1). Inside it the queue looks for:

```
_captures\captured\move07_jump_wheel_heave.json     the move itself (one file per move)
_captures\reports\move07_jump_wheel_heave.json      its quality report: "pass" or "warn" counts, "fail" doesn't
```

(a folder per hero, `_captures\karna\captured\...`, works too). On the next run the shots that use that move leave
`waiting_on_capture` by themselves: first `PREP_layout` builds the layout scene once (CPU, a few minutes), then each
shot's `ASM_...` job and its render. `status` shows `captured: starts on the next run` for them.

Until Claude has written the assemble script (task 6b, `studio\tools\blender\assemble_shot.py`), those jobs stop at
`blocked: input not found: ...assemble_shot.py (the assemble script ... is not written yet)`. That is expected: pull the
repo when sai says it's in.

### 7. Vertical 9:16 versions for Shorts and Reels

```powershell
py -3.13 $rq build --aspect 9:16      # only vertical jobs (1080x1920), ids end in _916
py -3.13 $rq build --aspect both      # 16:9 finals first, then every vertical version
py -3.13 $rq build                    # back to 16:9 only (what is in the repo)
```

or `run_overnight.ps1 -Aspect both`. The vertical jobs render into their own folders (`jobs\A06_eevee_916\...`), so
nothing mixes with the 16:9 frames. Change the vertical size with `vertical > width/height` in your settings.

`build` (here and in part 6) rewrites `studio\tools\moves_automation\render_queue.json` in your checkout. If a later
`git pull` says your local changes to that file would be overwritten, run
`git checkout -- studio/tools/moves_automation/render_queue.json` and pull again: it only resets the job list. Your
renders, `state.json` and your settings live outside the repo and are not touched. (`run_overnight.ps1` never changes
this file: it builds its queue in the output folder.)

### What has not been tried yet (so you know where surprises may come from)

- **run_overnight.ps1 has never run on Windows.** The cloud has no PowerShell; it was checked by reading and by a test
  that the dispatcher accepts every command it sends. If it stops with a PowerShell error, send the error and run the
  steps by hand (steps 3 to 5).
- **Blender's own `blender.exe` has not been run by Claude**, only Blender 5.3 as a Python module (part 5). Your first
  benchmark run is the first real one.
- The Wan 2.2 / LTX commands in part 6 are examples until you have set yours.
- The assemble script for the filmed moves (task 6b) is not written yet (step 6).

---

## Part 8. What to send back to sai and Claude

1. `report.md` and `verify.md` (open them in Notepad and paste them into the thread, or attach them). If you used
   run_overnight.ps1, also zip its folder `overnight\<date_time>` (the five step logs).
2. The newest log folder, zipped:

   ```powershell
   $root = "$env:USERPROFILE\MahabharatRenders\ep01_teaser"
   $last = Get-ChildItem "$root\runs" -Directory | Sort-Object Name | Select-Object -Last 1
   Compress-Archive -Path $last.FullName, "$root\state.json" -DestinationPath "$root\logs_$($last.Name).zip"
   ```
3. The output of `install_workstation.ps1 -CheckOnly` (part 1) the first time, and the driver version from `nvidia-smi`.
4. Renders and videos are big: don't paste them into chat. Share the `jobs` folders through a shared drive or give them to
   sai when asked.

Never send passwords, tokens or keys (for example your Hugging Face token). None of these jobs need them.

---

## Part 9. Safety

- **Temperature.** Before each GPU job the queue reads the GPU temperature with `nvidia-smi`. At 83 °C or more it waits
  until the GPU is back to 75 °C. If a running job keeps the GPU at 92 °C or more for two readings in a row, the queue stops
  that job. You can change these numbers in your settings (part 7, step 2). Give the PC room to breathe and keep the
  vents clear for an overnight run.
- **GPU memory.** If another program is using the GPU (a game, ComfyUI with a model loaded), the queue waits up to 20
  minutes for memory to free up, then starts anyway and says so in the log.
- **Disk.** No new job starts when the output drive has less than 40 GB free.
- **Stopping.**
  - *Stop now:* press **Ctrl+C** in the PowerShell window. The running job is stopped, marked "pending", and runs again
    next time (it doesn't count as a failed try).
  - *Stop after the current job:* create a file named `STOP` in the output folder:

    ```powershell
    New-Item -ItemType File "$env:USERPROFILE\MahabharatRenders\ep01_teaser\STOP"
    ```

    Delete that file before the next run (`Remove-Item` with the same path).
  - If the PC crashes or loses power, just run the queue again. If it says a program from an earlier run "still seems
    to be running", close that Blender (or Python) in Task Manager first.
- **Only one queue at a time.** A second copy refuses to start while the first is running.
- **Nothing leaves your PC** and no render is deleted. Your renders stay in the output folder until you decide otherwise.

---

## Part 10. Troubleshooting

| What you see | What it means | What to do |
|---|---|---|
| `queue not found` | you are not in `C:\dev\mahabharat`, or the file was moved | `cd C:\dev\mahabharat`, then run again; or `py -3.13 $rq build` |
| `git pull` says local changes to `render_queue.json` would be overwritten | you ran `build` by hand (part 7, step 7) | `git checkout -- studio/tools/moves_automation/render_queue.json`, then `git pull` |
| `Blender not found` | no `blender` on PATH and none under `C:\Program Files\Blender Foundation` | set `blender` in your settings (part 7, step 2) |
| `blocked: Blender is 5.x, season 1 is locked to 5.3` | the queue found the wrong Blender | install 5.3 and set `blender` to its path (part 2) |
| `waiting_on_capture: waiting on the filmed move07 ...` | expected: sai hasn't filmed or sent that move yet | nothing; it starts by itself once the move is in the captures folder (part 7, step 6) |
| `waiting_on_capture` on `PREP_layout` | expected: the layout is only built once some move is captured | nothing |
| `blocked: input not found: ...assemble_shot.py (the assemble script ...)` | the move is captured, but the assemble script (task 6b) isn't in the repo yet | tell sai; pull when it's in |
| `captured but not accepted: move07 (retarget report says fail)` | that take failed its checks | tell sai; the move needs filming again |
| `blocked: no shot build script yet` (A01, A09, A12, A18) | expected: that shot isn't built yet | nothing; it runs once its script exists |
| `verify.md` says **FAIL** | missing, empty, black/white or wrong-size frames, or a wrong-length video | send `verify.md` and that job's log; to re-render, delete only the bad frames and run again |
| a Cycles job's log says `RENDER_SETUP cycles devices: no OPTIX/CUDA device found: rendering on the CPU` | Blender did not see the card through OptiX or CUDA (it falls back to CUDA, then to the CPU, instead of stopping) | stop the run; check the driver (part 3) and send the log |
| `Not starting: another render run is going` | run_overnight.ps1 found a running queue | wait for it, or make a `STOP` file (part 9) |
| `running scripts is disabled on this system` | Windows' script policy | use the `powershell -NoProfile -ExecutionPolicy Bypass -File ...` line (part 7, step 4) |
| `blocked: the wan2.2 command is not set yet` | expected until part 6 | part 6, or ignore |
| `blocked: input not found: ...karna_fulldraw...` | the repo clone is missing Karna's rig file | `git pull`, or send the message to the thread |
| `blocked: waits on PREP_kurukshetra_models, which is failed` | the battle models didn't build | send that job's log (path in `status`/`report`) |
| `nvidia-smi did not answer: GPU temperature and memory checks are OFF` | `nvidia-smi` isn't on PATH | update the NVIDIA driver; the queue still runs, but watch the temperature yourself |
| a job `failed` with `timeout` | it ran longer than its limit | send the log; sai decides on a longer limit |
| a job `failed` with `exit code ...` | the program itself failed | send the log named in `report.md` (the last 30 lines are usually enough) |
| `ComfyUI is not answering at http://127.0.0.1:8188` | ComfyUI isn't running | start ComfyUI, then run the queue again |
| `this workflow is the normal UI save` | the workflow wasn't saved with Export (API) | part 6, step 3.3 |
| `another dispatcher is already running` | a queue is already running in another window | use that window; if you're sure none runs, delete `dispatcher.lock` in the output folder |
| `only ... GB free on the output drive` | the disk is nearly full | free space or move `out_root` to a bigger drive (part 7, step 2) |
| the PC went to sleep anyway | a power plan or laptop lid overrides the request | Settings > System > Power: sleep "Never" while plugged in, for the night |
| the desktop lags during a render | normal: the GPU is at 100% | don't game at the same time |
