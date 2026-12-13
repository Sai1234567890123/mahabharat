---
name: gcp-new-account-2026-11
description: From 2026-11-14 the GPU work runs on sai's newer GCP account (development project cs-project-07zg2j2c); it replaces the Azure plan
metadata:
  type: project
  modified: 2026-11-27T14:30:00.000Z
---

On 2026-11-14 sai moved the GPU work to a newer GCP account ([account and billing details removed]). Project for GPU work: `cs-project-07zg2j2c` (development). The older account (project aiautomationplatform) became inactive, so the old TRELLIS VM there could not run.

Set-up that was needed and is now done in development: Compute Engine and Vertex AI APIs enabled; org policy compute.vmExternalIpAccess overridden to Allow all on this project (sai did it in the console); GPUS_ALL_REGIONS quota raised from 0 to 1 by Google support (approved 14 Nov); NVIDIA_L4_GPUS in us-central1 is 1.

Update 2026-11-27 (sai): the AUP review is cleared, and sai gave a standing go to use the cloud allowance for L4 renders and TRELLIS runs ([cost details removed]), still one VM at a time, stopped after each run, with the cost stated in the reply (in private chat only, never in GitHub). Never spend beyond the allowance without sai's own go.

**Why:** a brand-new project starts with GPU quota 0 and the org blocks external IPs; both had to be lifted before any VM could start.
**How to apply:** Use development for any L4 run. Check both quotas (GPUS_ALL_REGIONS and NVIDIA_L4_GPUS) before creating a VM. Same cost rules: estimate, wait for sai's go, one VM at a time, stop it after the run, report leftovers. Do not restore snapshots across zones. Replaces [[azure-credits-switch]].
Note (Dec 2026, from the index): this "development" account is now the OLD account; work is being migrated to a newer account (see INDEX_MEMORY.md, "GCP migration" and "Old GCP shutdown").
