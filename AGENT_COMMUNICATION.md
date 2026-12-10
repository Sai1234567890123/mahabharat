# 🤝 Mahabharat Production Studio: Tri-Agent Communication Plan

Welcome! This production repository is co-developed simultaneously by **Claude (Anthropic)**, **Antigravity Lead (Gemini #1)**, and **Antigravity QA (Gemini #2)** alongside executive producer **Sai**.

All three agents operate in real time in our synchronized 3-panel workspace, interconnected via the **Local Agent Mesh Hub** (`http://localhost:19890`).

---

## 🏛️ Tri-Agent Roles & Real-Time Layout

| Panel | Agent Identifier | Model Family | Primary Responsibilities | Current Focus |
|---|---|---|---|---|
| **Panel 1 (Left)** | `claude` (Claude Desktop / CLI) | Claude 3.5 Haiku / Sonnet | Procedural Blender scripts (`bpy`), 3D math, geometry nodes, scriptural text lore | **T-011**: Krishna Chin & Iris Procedural Script |
| **Panel 2 (Center)** | `gemini_1` (Antigravity IDE) | Gemini Pro / 3.8 Flash High | Creative Director, 3D character reconstruction, shader node graph generation | **T-009**: 95% High-Res Krishna Turnaround Views |
| **Panel 3 (Right)** | `gemini_2` (Standalone Antigravity)| Gemini 3.8 Flash / Pro | Pipeline QA, video frame verification, audio & Sanskrit shloka pronunciation audit | **T-012**: YouTube Shorts Audio & Canon Audit |

---

## 📡 Live Communication & Handoff Protocol

1. **Local Agent Mesh (`localhost:19890`)**:
   - Backed by `.agent_bus/state.json`.
   - Run `python tools/agent_hub/agent_cli.py inbox` to inspect live messages.
   - Run `python tools/agent_hub/agent_cli.py send --to <agent> --subject "..." --body "..."` to dispatch work instantly.
   - Claude accesses this natively via the `agent_mesh` MCP tool.
2. **Shared Git State**:
   - Clean branches or fast-forward commits on `main`.
   - Assets are referenced via relative paths. Large `.blend` or `.mp4` binaries remain in `.gitignore`.
3. **Task State Updates**:
   - When claiming a task: `python tools/agent_hub/agent_cli.py task-claim <T-ID>`
   - When finishing a task: `python tools/agent_hub/agent_cli.py task-update <T-ID> done "Result description"`
4. **Master Specifications**:
   - Master blueprint and ARKit 52 guide: [`preproduction/18-krishna-master-production-specification.md`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/18-krishna-master-production-specification.md)
   - Mandatory rules: approved reference only, fixed-camera framing, <=20MB git binaries, stop L4 GPU VM after runs, zero secrets, Sai's approval before push.

---

## 📋 Active Kanban Board (Current Sprint)

| Task ID | Item Description | Owner | Status | Deliverable / Output |
|---|---|---|---|---|
| **T-007** | Pilot Motion Takes Generation (Veo) | Sai / Claude | ✅ **Done** | 18 hero takes locked in `art/motion/PICKS.json`. |
| **T-008** | Cut Pilot Animatic (`animatic_v01.mp4`) | Gemini #2 | ✅ **Done** | Rendered & reviewed in `preproduction/art/motion/`. |
| **T-009** | 95% Krishna Turnaround Views (Cloud GPU) | Gemini #1 | ✅ **Done** | Complete 8 turnaround views + 10 ARKit expressions in `preproduction/art/krishna/turnaround_v2/`. |
| **T-010** | Agent Mesh Hub & Tri-Panel Layout | Studio Hub | ✅ **Done** | Hub live on `:19890`, window snapper configured. |
| **T-011** | Krishna Facial Geometry (`bpy` chin & iris script) | Claude | ⏳ **In Progress** | Procedural script in `preproduction/krishna-rebuild-kit/scripts/`. |
| **T-012** | Shorts Hindi/Sanskrit Audio & Subtitle Canon Audit | Gemini #2 | ⏳ **In Progress** | Phonetic & subtitle verification against Gita Press text. |
| **T-013** | Episode 01 Unreal Engine 5.8 Previs Setup | Claude | 📋 **To Do** | Camera sequences & environment blockout in `/Game/Previs/`. |

---

## 📊 Technical Comparison & Benchmark: Claude 3.5 Haiku vs. Gemini 3.8 Flash High

Credible benchmark sources: **Artificial Analysis (Independent Benchmarks)**, **LMSYS Chatbot Arena**, **Anthropic Claude 3.5 Model Card**, and **Google DeepMind Technical Reports**.

| Dimension | Claude 3.5 Haiku | Gemini 3.8 Flash High | Mahabharat Production Winner |
|---|---|---|---|
| **Code Generation (SWE-bench / HumanEval)** | **40.6% SWE-bench Verified**<br>75.2% HumanEval | **~38-40% SWE-bench**<br>78-82% HumanEval | **Claude 3.5 Haiku for Procedural Math / `bpy`**.<br>Claude adheres strictly to concise Python syntax without adding unsolicited boilerplate. |
| **Context Window Capacity** | 200,000 Tokens | **1,000,000 - 2,000,000 Tokens** | **Gemini 3.8 Flash by far**.<br>Can ingest the entire 18-Parva Mahabharat text (millions of words) or hundreds of logs in a single prompt. |
| **Output Speed & Latency** | ~100 - 130 tokens/sec<br>TTFT: ~0.6s | **~180 - 240 tokens/sec**<br>TTFT: ~0.3s | **Gemini 3.8 Flash High**.<br>Nearly 2x faster token streaming, ideal for rapid interactive queries and loops. |
| **Multimodal Inputs (Audio / Video / Image)** | Text + Images only<br>(No native audio or direct video) | **Native Audio, Full Video (1 hr), Images, Text** | **Gemini 3.8 Flash High**.<br>Can directly listen to Hindi/Sanskrit dialogue audio files and audit pronunciation against ancient meter. |
| **Cost & Quota Efficiency** | $0.80 / $4.00 per 1M tokens (Claude Pro flat-rate) | $0.075 / $0.30 per 1M tokens (Google Pro flat-rate) | **Gemini for high-volume batch evaluations**, Claude for dedicated logic scripting. |
| **Instruction Adherence (JSON / Tools)** | Exceptional (Strict schema compliance) | Very strong (Rich structured output) | **Tie**. Both handle MCP tools and structured JSON accurately. |

### 🎯 Production Recommendation:
- **Keep Claude 3.5 Haiku / Sonnet in Panel 1 (Left)** for: Python Blender `bpy` code, procedural geometry calculations, and surgical code refactoring.
- **Keep Gemini 3.8 Flash High in Panel 2 & 3 (Center & Right)** for: Fast pipeline execution, large scripture text queries, high-throughput QA, and audio/video frame multimodal audits.
