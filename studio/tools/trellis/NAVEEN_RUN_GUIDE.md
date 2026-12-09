# Naveen: run the TRELLIS.2 resolution test on the RTX 5090

Hi Naveen. This guide makes 3D models from 4 of our concept pictures at 4 quality levels on your RTX 5090, so we can see how
high we can go. It is all free and stays on your PC: no cloud, no paid service, no keys from sai.

**Time:** about 1 hour of setup (mostly waiting), a 5-minute check, then 2 to 3 hours of unattended running.
**Disk:** about 60 GB free on C: (WSL, CUDA, the AI models and the results).
**What you send back at the end:** 2 small text files (`summary.md`, `run.log`) and a folder of 3D models (GLB files).

If anything fails, stop there and send the last 30 lines of the screen (or the log file named in that step) to the
thread. Do not try to fix it by reinstalling things at random.

---

## What the test does (why we are doing this)

Our earlier cloud GPU had 24 GB of memory. At the highest setting (1536), two character heads (Karna, Krishna) ran out of
memory in the clean-up step after the model was made. Your 5090 has 32 GB, so we want to know if it gets through.

The 4 pictures (already in the repo):

| name | what it is | earlier result |
|---|---|---|
| `karna_web_head` | Karna's head and crown | failed at 1536 (out of memory) |
| `krishna_web_head` | Krishna's head and crown | failed at 1536 (out of memory) |
| `karna_chariot` | Karna's chariot | never ran (no cloud GPU free) |
| `arjuna_chariot` | Arjuna's chariot | never ran |

Each picture is made at 4 settings, lowest first:

| setting | meaning |
|---|---|
| `1024` | the safe level that worked before |
| `1536` | the level that failed before (with the program's normal limit) |
| `1536full` | true 1536 with the limit removed: more detail, more memory |
| `2048x` | experimental "2K"; Microsoft does not support it and it may fail. A failure here is fine and useful to know |

If memory runs out in the clean-up step, the script automatically tries again a lighter way and notes it. You don't need to
watch it.

---

## Part A. Prepare Windows (10 minutes)

1. **Update the NVIDIA driver.** Open the NVIDIA App (or GeForce Experience) > Drivers > install the latest Game Ready or
   Studio driver. Restart if it asks.
2. **Stop the PC sleeping during the run.** Settings > System > Power > Screen and sleep > set "When plugged in, put my
   device to sleep after" to **Never** (you can change it back after the test).
3. **Install WSL2 with Ubuntu.** Right-click Start > **Terminal (Admin)** and run:
   ```
   wsl --install -d Ubuntu-24.04
   ```
   If it says WSL is already installed, run `wsl --update` instead, then `wsl --install -d Ubuntu-24.04`.
   Restart the PC if asked.
4. After the restart an **Ubuntu** window opens (or open "Ubuntu 24.04" from the Start menu). It asks for a new
   **username and password**. Pick anything simple and remember the password; you will need it for `sudo` below.
   (Typing the password shows nothing on screen. That is normal.)

## Part B. Check the GPU works inside Ubuntu (1 minute)

In the Ubuntu window type:
```
nvidia-smi
```
You should see a table that says **NVIDIA GeForce RTX 5090** and about **32607MiB**. If you get "command not found" or an
error, go back to step A1 (driver), then in Windows Terminal run `wsl --shutdown`, reopen Ubuntu and try again.
**Do not install any NVIDIA driver inside Ubuntu.** The Windows driver already covers it.

## Part C. Get the project code (2 minutes)

Still in Ubuntu:
```
sudo apt-get update && sudo apt-get install -y git tmux
git clone https://github.com/Sai1234567890123/mahabharat ~/mahabharat
cd ~/mahabharat
git checkout claude/project-thread-cnkqm2
```
The last line switches to the branch that has the test scripts (they are not merged into main yet).
Keep the code inside Ubuntu (`~/mahabharat`), not on `/mnt/c/...`; it is much faster there.

## Part D. Install TRELLIS.2 (30 to 60 minutes, mostly waiting)

We run long jobs inside **tmux**, so closing the window by accident does not stop them.

```
tmux new -s trellis
cd ~/mahabharat
bash studio/tools/trellis/install_trellis2_wsl.sh
```

- It asks for your Ubuntu password once or twice (`sudo`).
- It downloads the CUDA 12.8 compiler, Python, PyTorch for the RTX 50 series, and builds 5 GPU add-ons for the 5090. The
  building part prints a lot of text and can sit quiet for several minutes. That is normal.
- It ends with **"Install finished"** and two manual steps (Part E).
- Everything it prints is also saved in `~/trellis_install.log`.

If it stops with an error: run `tail -n 30 ~/trellis_install.log` and send that text to the thread.
The most likely trouble spot is the line that checks **sm_120** (RTX 5090 support in PyTorch); if that fails, send the log
and we will give you a fixed version pair.

tmux basics: if the window closes, open Ubuntu again and type `tmux attach -t trellis` to get back.
To leave it running and get your prompt back: press `Ctrl+B`, then `D`.

## Part E. Hugging Face access (5 minutes, one time)

TRELLIS.2 uses an image model from Meta (DINOv3) that needs you to accept its licence with your **own** free account.

1. In your browser, sign in or sign up at **huggingface.co**.
2. Open **https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m**, fill the short form and accept. Approval is
   usually quick; the page shows when you have access.
3. Make a token: huggingface.co > your picture > **Settings > Access Tokens > Create new token** > type **Read** > copy it.
4. In Ubuntu:
   ```
   source ~/miniforge3/etc/profile.d/conda.sh
   conda activate trellis2
   hf auth login
   ```
   Paste the token when asked (right-click pastes in the Ubuntu window). Answer **n** to "Add token as git credential".

**Never paste this token into the chat, a file in the repo, or a screenshot.** It belongs only in your own terminal.

## Part F. 5-minute check (one picture, lowest setting)

```
cd ~/mahabharat
TIERS=1024 IMAGES=karna_web_head bash studio/tools/trellis/run_res_test.sh
```

The first time it downloads the AI models (about 15 to 20 GB), so the first run can take 10 to 20 minutes depending on your
internet. At the end it prints a small table. Success looks like:

```
| karna_web_head | 1024 | yes | 1024 | ... |
```
and a file `~/trellis_out/res_test/karna_web_head_1024.glb` exists.

If the table says **NO**, run `tail -n 40 ~/trellis_out/res_test/run.log` and send that to the thread. Do not start Part G.

Before Part G, delete the check's result so the full run makes a fresh one:
```
rm ~/trellis_out/res_test/karna_web_head_1024.glb ~/trellis_out/res_test/results.jsonl
```

## Part G. The full test (2 to 3 hours, unattended)

1. Close games, Unreal, Blender, ComfyUI and anything else that uses the GPU (they take GPU memory and spoil the numbers).
2. Start it inside tmux:
   ```
   tmux attach -t trellis      # or: tmux new -s trellis
   cd ~/mahabharat
   bash studio/tools/trellis/run_res_test.sh
   ```
3. Press `Ctrl+B` then `D` and leave the PC on. Lines like `START karna_chariot 1536 ...` and `END ... rc=0` show progress;
   `rc=1` or `rc=124` means that one job failed or ran over 40 minutes. That is expected for some of the high settings and
   the script moves on by itself.
4. It is finished when it prints **ALL_DONE** and a table of 16 rows.

To peek at progress any time: `tail -n 5 ~/trellis_out/res_test/run.log`
To see GPU memory live in a second Ubuntu window: `watch -n 1 nvidia-smi`

## Part H. Send the results back

1. Copy everything to Windows:
   ```
   mkdir -p /mnt/c/dev && cp -r ~/trellis_out/res_test /mnt/c/dev/res_test
   ```
   You now have `C:\dev\res_test` with up to 16 `.glb` files, `summary.md`, `run.log`, `results.jsonl`.
2. Paste the contents of **summary.md** into the thread (open it in Notepad and copy everything). That table is the main
   answer we need.
3. The GLB files are big (30 to 80 MB each). Upload the folder to a shared Google Drive / OneDrive folder and post the link,
   or give them to sai.
4. Optional: drag any `.glb` into Blender (File > Import > glTF 2.0) or open it in Windows' **3D Viewer** to have a look.
   Comparing `karna_web_head_1024.glb` with `karna_web_head_1536full.glb` close up on the crown shows the difference best.

After that we make turntable comparisons from your files and decide which setting to use for all future characters.

---

## Quick fixes

| problem | what to do |
|---|---|
| `nvidia-smi` fails in Ubuntu | update the Windows NVIDIA driver, `wsl --shutdown` in Windows Terminal, reopen Ubuntu |
| `conda: command not found` | run `source ~/miniforge3/etc/profile.d/conda.sh` first |
| `401` / `gated repo` / `access to model ... is restricted` | Part E not finished: accept the DINOv3 licence and `hf auth login` again |
| `TRELLIS.2 not found` | the install (Part D) did not finish; send `tail -n 30 ~/trellis_install.log` |
| `no space left on device` | free space on C: (WSL lives there), then run the same command again; finished GLBs are kept and skipped |
| the PC slept or restarted mid-run | run Part G again: models already made are kept (the script never overwrites), the rest continue |
| the Windows desktop lags during the run | normal; the GPU is at 100%. Don't run games at the same time |

## Please don't

- Run `run_chariot.sh`, `run_web.sh`, `run_batch.sh` or `run_karna_v3.sh`. Those are for the cloud machine and their first
  line **shuts the computer down**. Only `install_trellis2_wsl.sh` and `run_res_test.sh` are for your PC.
- Paste any token or password into the chat.
- Push to `main`. If you change anything, use your own branch and a pull request.
