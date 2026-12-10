# Mahabharat 3D Animation Web Series — Master Production & Multi-Agent Architecture

## 1. Multi-Agent Mesh Architecture (Claude Code + Dual Gemini Pro)
This workspace operates under a collaborative 3-agent orchestration inside Google Antigravity IDE:

```
+--------------------------------------------------------------------------------------------------------+
|                                    MAHABHARAT AGENT MESH CONTROL ROOM                                  |
+------------------------------------+-----------------------------------+-------------------------------+
| AGENT 1: CLAUDE CODE (ORIGINAL CLI)| AGENT 2: GEMINI PRO #1            | AGENT 3: GEMINI PRO #2        |
| (Left Editor Terminal Pane)        | (Right Panel - Account #1)        | (Standalone App - Account #2) |
| Role: Lead Executor & Scripting    | Role: Creative Director & 3D Lead | Role: Production & QA         |
| Focus: 3D Layout, bpy, shaders,    | Focus: Vision audit, character    | Focus: Motion checks, animatic|
| scene assemblies, code pipeline.   | consistency, multi-view geometry. | cut, pipeline verification.   |
+------------------------------------+-----------------------------------+-------------------------------+
| INTER-AGENT PROTOCOL: Live Hub on http://localhost:19890 | MCP: agent_mesh | Bus: .agent_bus/state.json|
+--------------------------------------------------------------------------------------------------------+
```

### Studio Workspace Layout
- **Left Panel (Original Claude Code CLI)**: Run `claude` inside Antigravity's integrated editor terminal (`Terminal ➔ Move Terminal into Editor Area`). Eliminates webview proxy disconnects and gives maximum streaming speed.
- **Right Panel (Antigravity Gemini #1)**: Creative Director & 3D Lead running on Google Pro Account #1.
- **Standalone Antigravity Window (Gemini #2)**: Production QA & Motion Specialist running on Google Pro Account #2 via `.\launch_antigravity_app2.bat`.

### Communication Protocol & Tool Calling
- **MCP Server (`agent_mesh`)**: Claude and Gemini agents can directly invoke:
  - `mesh_send_message(from_agent, to_agent, message, task_id)`
  - `mesh_read_inbox(agent, mark_read)`
  - `mesh_claim_task(task_id, agent)`
  - `mesh_update_task(task_id, agent, status, result)`
  - `mesh_push_progress(agent, summary)`
- **CLI Commands (`tools/agent_hub/agent_cli.py`)**:
  - Check Mesh status: `python tools/agent_hub/agent_cli.py status`
  - Send message: `python tools/agent_hub/agent_cli.py send --from claude --to gemini_1 --msg "..."`
  - Check inbox: `python tools/agent_hub/agent_cli.py inbox --agent claude --ack`
  - Claim task: `python tools/agent_hub/agent_cli.py task-claim --task-id T-008 --agent gemini_2`
  - Update task: `python tools/agent_hub/agent_cli.py task-update --task-id T-008 --agent gemini_2 --status done --result "..."`
  - Push results: `python tools/agent_hub/agent_cli.py push --agent claude --summary "..."`
- **Control Room UI**: Live visual dashboard running at `http://localhost:19890` (served by `python tools/agent_hub/hub_server.py 19890`).
- **Dual Gemini Pro Launcher**: Run `.\launch_gemini_agent2.bat` (or `launch_gemini_agent2.ps1`) to launch the secondary isolated Antigravity window for Account #2.

---

## 2. Shared Workspace & Synchronized Memory
- **Canonical Instruction Files**: Both agents read from the unified project instructions (`CLAUDE.md` <==> `AGENTS.md`). Any updates to one file automatically reflect across both agents.
- **Shared Skills**: Custom skills are unified across `.claude/skills/` and `.agents/skills/`.
- **Git Worktree Isolation**: When running two agents simultaneously on separate features, use Git worktrees to prevent conflicting file edits:
  ```bash
  git worktree add ../mahabharat-web-frontend feat/web-player
  git worktree add ../mahabharat-3d-pipeline feat/blender-rigging
  ```

---

## 3. Production Stage Breakdown & Tool Roles

| Stage | Responsible Tool & Model | Key Deliverables & Responsibilities |
| :--- | :--- | :--- |
| **Stage 1: Scripture & Script** | **Gemini Pro Chat**<br>*(Gemini 4 Argon / Tasks Mode)* | Research authentic Vyasa Mahabharata Parvas. Draft 45–60s Hindi hooks, dialogue, and structured `episode_XX_shots.json` (camera angles, mood, props). **$0 GCP credit spent.** |
| **Stage 2: Lore & Architecture** | **Claude Code**<br>*(Claude Opus / Sonnet 5.5)* | Maintain master JSON/Markdown Lore & Continuity Bible (`docs/CHARACTER_BIBLE.md`). Architect technical automation, Blender scripts, and GLB asset structures. |
| **Stage 3: Scene Batching** | **Antigravity Sub #1 & #2**<br>*(Sonnet 5.5 Thinking / Flash)* | In Right Panel (Plan Mode), parse episode JSON, generate `PLAN.md`, expand scenes into 10-shot batches, and maintain local Three.js/WebGL web preview dashboard. |
| **Stage 4: Cloud Media Factory** | **GCP Agent Studio / Vertex AI**<br>*(Imagen 4 + Veo 3.1 + L4 GPU)* | Generate high-res orthogonal turnaround sheets, PBR skyboxes, and cinematic video animatics. Run TRELLIS.2 multi-view on NVIDIA L4 GPU. |
| **Stage 5: QA & Video Review** | **Claude Code + Antigravity CLI**<br>*(Multimodal Analysis)* | Verify lip-sync timing, audio cue sheets, pacing, and 3D mesh silhouette IoU against approved reference portraits. |

---

## 4. Critical Rules to Protect $300 GCP Credit with Gemini 4 Argon
1. **Never Spend GCP Credits on Interactive Chat or Coding:** All interactive ideation, scripting, and coding run on your flat-rate subscriptions (Antigravity Pro & Claude Pro).
2. **Strict Output Token Caps:** On Vertex AI API, Gemini 4 Argon costs $2.00/1M input and $10.00/1M output tokens (thinking tokens bill as output). **Always set `max_output_tokens` to `8192` or `16384`** in API calls to prevent runaway loops.
3. **Implicit Context Caching & Batch Mode:** Prefix system prompts and the Character Bible to leverage GCP's 95% input discount ($0.10/1M tokens) and use Batch/Flex mode (50% off) for overnight generation.
4. **Strict GPU Resource Rules (from `GCP_GPU_GUIDE.md`):**
   - **Allowed GPU**: Only NVIDIA L4 (`g2-standard-8`) in `us-central1-a` (or user-approved zones). A100 and RTX 6000 have 0 quota.
   - **No Automated Zone-Hopping**: Never loop snapshot restores across zones (prevented previous $38 billing incident).
   - **Immediate Shutdown**: Stop the VM (`gcloud compute instances stop trellis-l4-1024`) immediately once mesh export finishes.

---

## 5. 3D Asset & Blender Production Standards
- **Blender Path**: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`
- **Headless Execution**: Always execute CLI scripts with `--python-exit-code 1`:
  ```bash
  & "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python script.py -- ARGS
  ```
- **Krishna Character Geometric Locks**:
  - Head Height Offset: `HEAD_Z_SHIFT = -0.038m` (natural athletic neck height).
  - Head Alignment: `HEAD_Y_SHIFT = +0.008m` (aligned with cervical spine).
  - Neck Boundary Width: `hw_top = 0.088m`, `hw_bot = 0.082m`, `overlap = 0.035m`.
  - Rigging: 404-bone Rigify control rig with inverse-distance smooth weighting.
  - Mouth: Separated interior teeth (upper/lower dental arches) and tongue driven by `KRISHNA_expr_jaw_open`.
- **Git Hygiene**:
  - **NEVER** commit 80 MB `.blend` files to Git. Store `.blend` in local `work/` or Cloud Storage.
  - Keep internal production docs 10 and 12 strictly out of public repositories.
  - No code or assets pushed to GitHub without Sai's explicit approval.
