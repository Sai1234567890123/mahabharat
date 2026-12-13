---
name: azure-credits-switch
description: Superseded 2026-11-14: GPU work moved to sai's new GCP account (see gcp-new-account-2026-11); Azure plan is no longer the route
metadata:
  type: project
  modified: 2026-11-14T17:14:22.015Z
---

Superseded on 2026-11-14 by [[gcp-new-account-2026-11]]: GPU work moved to a new GCP account, so Azure is no longer the GPU route.

On 2026-11-13 the old GCP allowance ran out and the plan moved to Azure for Students ([cost details removed]). Vertex Gemini (gemini-3.1-flash-image for concepts, gemini-4-argon for scoring) and the GCP L4 TRELLIS VMs were no longer funded at that point.

Known risk: Azure for Students subscriptions usually have 0 GPU VM quota and quota increases are often refused, so TRELLIS.2 may not run on Azure at all. Azure OpenAI is available on student subs but quota-limited. Check the Quotas page before planning any GPU run.

**Why:** all billed cloud steps in [[kurukshetra-world-build]] depended on GCP.
**How to apply:** Same cost rules as before: estimate first, wait for sai's go, one job at a time, stop VMs when idle.
