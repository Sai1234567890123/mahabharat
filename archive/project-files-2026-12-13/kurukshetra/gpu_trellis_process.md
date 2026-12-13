# How we generate 3D models with TRELLIS.2 on a GCP L4 (step by step)

This is the process for turning a concept painting into a 3D model on a rented GPU, as we did for Hastinapur and again for Kurukshetra on 14 Nov 2026. It covers the money, the account checks and the install, and what went wrong on 14 Nov so the next run goes faster.

## Part 1: The method, from concept to world

1. **Concept image.** One object per image, whole in frame, plain white background (prompts in `kurukshetra/kurukshetra_asset_prompts.md`). Score it with the scoring model and keep 80 or above.
2. **Choose the route per asset.**
   - TRELLIS.2 on a GPU: organic or heavily carved things (statues, animals, palace carving). About 8 to 12 minutes per model.
   - Procedural Blender script on the PC: architecture, repeated kit pieces, banners, tents. No GPU, no cost.
3. **Model rules.** Real-world metres, Z up, base at Z=0, front faces -Y in Blender. One asset per file, named `SM_<name>.fbx` (Hastinapur) or `krk_<name>` (Kurukshetra).
4. **Export.** FBX, selected objects only, unit scale applied, forward -Y, up Z.
5. **Unreal import.** One master material per slot, Nanite on, labels per world (`HSTP_`/`HST3D_` for Hastinapur, `KRKP_`/`KRK3D_` for Kurukshetra), re-run replaces only its own labels.
6. **Check.** Screenshot the view with Unreal in front, score it against the painting, fix the biggest gap, repeat.

## Part 2: Before any GPU money is spent

1. **Cost estimate and a clear go.** State the VM, the hourly rate, the expected hours and the total. Wait for sai's go in his own words (the PC safety check does not accept a relayed go).
2. **Account and project.** Pick one project (for Kurukshetra now: `cs-project-07zg2j2c`, development). Check:
   - Billing is linked and open.
   - Compute Engine API and Vertex AI API are enabled.
   - The org policy `compute.vmExternalIpAccess` allows external IPs for that project (the org blocked it by default; sai changed it on 14 Nov).
   - Quotas: **GPUS_ALL_REGIONS** (the project-wide GPU limit, must be 1 or more) and **NVIDIA_L4_GPUS** in the chosen region (must be 1 or more). A new project starts with GPUS_ALL_REGIONS at 0. Request it in the console: IAM & Admin → Quotas and system limits → filter "GPUs (all regions)" → Edit quotas → 1.
3. **Check the old VM first.** If a TRELLIS VM already exists, start that one in its own zone. Do not restore snapshots or copy disks across zones without a go.

## Part 3: Create the VM

- Machine: g2-standard-8 with one NVIDIA L4 (about [removed] an hour on-demand, about [removed] to [removed] an hour spot).
- Zone: one zone only. If it reports no capacity, stop and ask, do not scan other zones.
- Disk: 100 GB pd-balanced (about [removed] a month while it exists).
- Image: a Deep Learning VM image with the NVIDIA driver and CUDA (we used `common-cu129-ubuntu-2204-nvidia-580`). A plain Ubuntu image does not come with the driver.
- Spot is cheaper but Google can take it back at any time (happened once today, about a minute after creation). On-demand can be out of stock in a zone (happened twice today).

## Part 4: Install TRELLIS.2 (about 45 minutes the first time)

1. Install Miniforge, clone the TRELLIS.2 code.
2. Create the conda env `trellis2`: torch 2.6.0 with CUDA 12.4 wheels, xformers 0.0.29.post3. Check CUDA works on the L4.
3. **Install a C++ compiler first** (`sudo apt-get install -y build-essential`). The Deep Learning image does not include `cc1plus`, so every GPU extension fails to build without it.
4. Build the GPU extensions one at a time, each to its own log file: nvdiffrast, nvdiffrec, cumesh, o_voxel, flexgemm. Then check that TRELLIS.2 imports.
5. **Hugging Face access.** TRELLIS.2 loads Meta's DINOv3 model, which is gated. Accept the licence at the model page (facebook/dinov3-vitl16-pretrain-lvd1689m) on the account that will run the job. Then create a **Read** token and log in on the VM yourself: `hf auth login` (paste the token in your own terminal, never in chat).

## Part 5: Generate and bring the models back

1. Generate one model at a time, 1024 cascade, remesh off, the main image only. Save each GLB to disk as soon as it finishes, and time each one.
2. A spot VM can be reclaimed mid-run. Keep each finished GLB; restart only the model in progress, and only with a new go.
3. Copy the GLBs to a new folder on the PC next to the Blender models. Overwrite nothing.
4. **Stop the VM** and confirm it shows TERMINATED. Do not delete the VM or its disk without sai's explicit yes.
5. Check Billing → Reports grouped by SKU after a few hours and report the real cost.
6. List leftovers (VMs, disks, static IPs, snapshots) with their monthly cost.

## Part 6: Time limits and money rules we use

- A 45-minute limit on setup. If setup is not done, stop the VM and report before continuing.
- One billed step at a time. After each attempt, report the cost before the next one.
- Every VM started for a run is stopped when the run ends or fails.
- Never scan many zones in a loop. Never restore snapshots across zones without a go.

## What went wrong on 14 Nov 2026 (so the next run is faster)

| Problem | What to do next time |
|---|---|
| The org blocked VMs with a public IP | Allow external IPs for that project first (console: Organization policies → "Define allowed external IPs for VM instances" → Override → Allow all). |
| GPUS_ALL_REGIONS was 0 on the new project | Request it before the first VM. Our approval came in about an hour. |
| On-demand L4 out of stock in us-central1-a and -b | Check capacity the day before, or plan a spot run. |
| Spot VM reclaimed about a minute after creation | Use on-demand for runs that must finish, or accept restarts. |
| Deep Learning image had no C++ compiler, so GPU extensions failed | Install build-essential before building anything. |
| The gated DINOv3 model blocked generation | Accept the licence and log in with a Read token before the first model. |
| A `pkill -f` in a shell command killed its own SSH session (about 20 minutes lost) | Never use a broad pattern kill in a remote shell. Kill by PID. |
| Setup ran past the 45-minute limit twice | Pre-check the image, compiler, licence and token before starting the clock. |

## Costs from the free credit (about [removed] valid to 12 Feb 2027)

- L4 VM, on-demand: about [removed] an hour (about [removed] to 80). Spot: about a third of that.
- Disk, 100 GB pd-balanced: about [removed] a month (about [removed] a day) while it exists.
- Plan one full run of 8 models with setup: about 2 to 2.5 hours on-demand, about [removed] to [removed].
