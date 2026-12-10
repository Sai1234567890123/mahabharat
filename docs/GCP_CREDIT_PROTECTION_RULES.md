# Google Cloud Platform — $300 Credit Protection & Optimization Rules

This document outlines mandatory cost-control protocols to maximize the longevity and output of the $300 GCP credit across Vertex AI, Compute Engine, and Cloud Storage.

---

## 1. Zero-Cost Interactive Layer
- **Rule**: **NEVER use Vertex AI API credits for interactive chat, code editing, or brainstorming.**
- **Enforcement**:
  - Interactive ideation and script generation run on your flat-rate **Google AI Pro (Gemini Web App)** subscription ($0 API cost).
  - Heavy code writing and debugging run on your flat-rate **Claude Pro** and **Antigravity Pro** subscriptions ($0 API cost).
  - GCP API calls are strictly reserved for batch production (Imagen 4 image generation, Veo 3.1 video generation, and GPU mesh extraction).

---

## 2. Gemini 4 Argon Token Governance
On the Vertex AI / Gemini API:
- Input tokens: **$2.00 / 1M tokens** ($0.10 / 1M tokens with Context Caching)
- Output tokens: **$10.00 / 1M tokens** (Thinking tokens are billed as output tokens)

### Mandatory Code Constraints:
1. **Always Cap `max_output_tokens`:**
   ```python
   # STRICT REQUIREMENT: Never execute API calls without max_output_tokens
   config = {
       "max_output_tokens": 8192,  # Maximum permitted in single call: prevents runaway $10 billing
       "temperature": 0.4,
   }
   ```
2. **Leverage Implicit Context Caching (95% Discount):**
   - Keep the system prompt prefix and `docs/CHARACTER_BIBLE.md` identical across calls.
   - When context exceeds 32k tokens, GCP automatically caches the prefix at **$0.10 / 1M tokens** instead of $2.00.
3. **Use Batch / Flex Processing for Overnight Jobs (50% Discount):**
   - Submit batch scene generation requests via the Batch API (`client.batches.create`) for non-urgent tasks to receive an immediate 50% pricing cut.

---

## 3. Compute Engine & L4 GPU Safety (Lessons from $38 Billing Incident)
1. **Permitted Accelerators**: Only NVIDIA L4 (`g2-standard-8`, 24GB VRAM) at ~$0.85/hr. A100 and RTX 6000 are quota 0 and will error out.
2. **Never Loop Snapshot Restores Across Zones**:
   - Do NOT write scripts that loop `gcloud compute disks create --source-snapshot` across multiple zones searching for capacity. A 37GB snapshot restore across regions bills heavy egress/download charges ($38 mistake).
3. **Zone Capacity Stockouts (`ZONE_RESOURCE_POOL_EXHAUSTED`)**:
   - If `us-central1-a` is full, do NOT automatically search 14 zones. Halt and wait 15–30 minutes or prompt the user.
4. **Immediate VM Termination**:
   - Always run with an automatic shutdown trap or timer:
     ```bash
     # Execute generation and immediately stop instance
     python run_mesh.py && gcloud compute instances stop trellis-l4-1024 --zone=us-central1-a --quiet
     ```
5. **Disk Hygiene**:
   - Delete unused non-boot disks and orphaned snapshots. A 150GB persistent disk costs ~$15/month even when the VM is powered down.
