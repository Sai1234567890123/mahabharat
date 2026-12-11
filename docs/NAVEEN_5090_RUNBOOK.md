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
   `C:\dev\mahabharat`, makes a Python 3.13 environment (`.venv`) with the studio packages, installs Krita, FFmpeg, Java 21
   and Rhubarb, and renders one EEVEE test frame. Git may open a browser once to sign you in to GitHub with your own account.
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
| `blender` | `5.3.x (path)` and no warning | a yellow `WARNING: ... use 5.3`: see part 2 |
| `Unreal` | `UE_5.8` | not needed for these jobs |
| `rhubarb` | `ok` | not needed for these jobs |
| `bpy`, `numpy`, `PIL`, `scipy`, `soundfile`, `opentimelineio` | `ok` with a version | `MISSING` or `repo venv not found`: see the table below |

The EEVEE test frame prints lines like `EEVEE frame 1: 0.9 s` (the numbers are yours to report; there is no target yet)
and writes `C:\dev\mahabharat\eevee_test.png`. Open the picture: it should show Blender's default grey cube.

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
   `cp ~/trellis_out/*.glb /mnt/c/dev/` and drag it into Blender (File > Import > glTF 2.0).
4. **Send back:** `~/trellis_out/batch_local.log`, the minutes it took (the `START` and `END` lines in the log) and the
   `.glb` (through a shared folder or sai; it is too big for chat).

Never run `run_batch.sh`, `run_chariot.sh`, `run_web.sh` or `run_karna_v3.sh` on your PC: those are for the cloud machine
and their first line **shuts the computer down**. The full resolution test is part G of the TRELLIS guide, when sai asks.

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

`--only A06_bench_eevee` also runs the job it needs first, `PREP_kurukshetra_models`, which builds the 17 battle models
(armies, chariots, elephants, tents) for the field around Karna. That part is CPU only and short (under a minute on a cloud
CPU); it is skipped once the models exist.

**Good:** the report has a **Benchmark** section such as "render_eevee took 0:02:10 for 24 frames at 1920x1080, about
5.4 s a frame" (made-up numbers). The frames are in
`%USERPROFILE%\MahabharatRenders\ep01_teaser\jobs\A06_eevee\frames\` (`0000.png` to `0023.png`); open a few.
Close games, ComfyUI and other GPU programs during the benchmark: they spoil the numbers.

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
   `ai > models > ltx > command` the same way.
5. Try one shot first: `py -3.13 $rq run --only A02_ai_wan22`. The video lands in
   `%USERPROFILE%\MahabharatRenders\ep01_teaser\jobs\A02_ai_wan22\`.

---

## Part 7. The overnight queue

The queue script is [`studio/tools/moves_automation/render_queue_dispatcher.py`](../studio/tools/moves_automation/render_queue_dispatcher.py).
It needs only Python 3.13. The job list is `render_queue.json` next to it, built from the teaser's 22 shots.

**Today only a few jobs can run.** Most 3D shots wait on the 10 battle moves sai is filming (then Claude assembles each
shot, task 6b); they show as `blocked` with the reason. What can run now: the battle models (`PREP_kurukshetra_models`),
the A06 benchmark, the full A06 render, and the three AI shots once part 6 is set up. Each time sai or Claude adds a shot
script, you pull the repo and the next run picks the new jobs up.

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

Empty values (`""`) mean "find it automatically". The ones you may want to change:

| Setting | Default | Change it when |
|---|---|---|
| `blender` | found automatically (prefers a 5.3 folder) | you have more than one Blender: put the full path of 5.3's `blender.exe` |
| `out_root` | `%USERPROFILE%\MahabharatRenders\ep01_teaser` | you want renders on another drive, e.g. `D:\MahabharatRenders\ep01_teaser` (never inside OneDrive) |
| `width`, `height` | 1920, 1080 | sai asks for another size (use a new `out_root` then, so old and new frames don't mix) |
| `eevee_samples` | 64 | sai asks |
| `min_free_disk_gb` | 40 | no new job starts below this much free space |
| `gpu > pause_above_c` / `resume_below_c` / `kill_above_c` | 83 / 75 / 92 °C | see part 9 |
| `ai > models > ...` | not set | part 6 |

Windows paths in this file need double backslashes: `"D:\\MahabharatRenders\\ep01_teaser"`.

### 3. Look before you run (dry run)

```powershell
py -3.13 $rq run --dry-run
```

This starts nothing and writes nothing. It prints, in order, every job that would run with its exact commands, and every
blocked job with its reason. Check that the Blender path is your 5.3 and the output folder is where you want it.

### 4. Run it overnight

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
py -3.13 $rq report
```

`status` prints one line per job (done, failed, blocked, pending). `report` writes
`%USERPROFILE%\MahabharatRenders\ep01_teaser\report.md`.

Other useful options: `--only A06_eevee` (one job), `--max-jobs 1`, `--retry-failed` (give failed jobs fresh tries after
you fixed something).

---

## Part 8. What to send back to sai and Claude

1. `report.md` (open it in Notepad and paste it into the thread, or attach it).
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
| `Blender not found` | no `blender` on PATH and none under `C:\Program Files\Blender Foundation` | set `blender` in your settings (part 7, step 2) |
| `blocked: Blender is 5.x, season 1 is locked to 5.3` | the queue found the wrong Blender | install 5.3 and set `blender` to its path (part 2) |
| `blocked: no shot build script yet: waiting on the filmed move ...` | expected: that shot isn't built yet | nothing; it runs once its script exists |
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
