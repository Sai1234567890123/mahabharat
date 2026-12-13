---
name: collaborator-5090-workstation
description: a collaborator's 5090 workstation joined 2026-12-01; setup guide doc link and the no-cloud-credentials rule for it
note: original memory file name was changed for this public copy
metadata:
  type: project
  modified: 2026-12-01T17:47:42.741Z
---

On 2026-12-01 a collaborator's 5090 workstation joined the project. Specs that matter: RTX 5090 32 GB, 64 GB RAM, 2 TB SSD, Windows 11.

Setup guide (Claude Doc): https://claude.ai/artifact/7pZ3u63M97qNbxaP4ztPp4 . It covers workflow, Windows setup (Blender 5.3, UE 5.8, Python 3.13, repo clone to C:\dev outside OneDrive), local ComfyUI and TRELLIS.2 in WSL2 on the 5090, and which services are optional.

Decisions in the guide: the workstation gets no cloud credentials or image-gen keys; the paid gen_*.py cloud scripts stay with sai; the collaborator uses their own GitHub, Epic and Hugging Face accounts; works on branches with PRs. The repo's run_chariot.sh / run_web.sh start with `sudo shutdown -h` and must not run locally as-is. Don't touch that PC without the collaborator's go (the "full permission" PC rule is for sai's PC only).

Scripts: PR #25 merged 2026-12-01 adds studio/setup/install_workstation.ps1 (one-run Windows setup, untested on Windows so far) and studio/tools/trellis/run_local.sh (local TRELLIS.2, no shutdown). Running it on the workstation waits on that PC being connected (the thread only saw sai's PC).

Image-to-3D pick (2026-12-09, PR #34 merged 2026-12-10; run guide for the 5090 in studio/tools/trellis/, copy in /mnt/project-files/trellis-5090/): stay on TRELLIS.2 (MIT, max official grid 1536, 4K textures; nothing open goes higher with textures). The L4 1536 head failures were CuMesh simplify after remesh (~42M faces), not generation (~12.8 GB). PR adds install_trellis2_wsl.sh (cu128 torch, sm_120 builds) and run_res_test.sh (4 images x 1024/1536/1536full/2048x, remesh-off fallback); notes in studio/tools/trellis/RES_TEST_5090.md. Waits for the collaborator to run it.

Open (for sai): local LoRA for locked looks or drafts only; how MahabharataWorld (Unreal, only on sai's PC) is shared; move shared-folder docs into the repo.

Related: [[gcp-new-account-2026-11]], [[trellis-vm-setup-gotchas]], [[series-3d-animation-tools]].
