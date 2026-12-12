# Agent onboarding: read this first

One page for any agent (Claude, Gemini, Antigravity or a new one) joining the Mahabharat project. It gives the
whole picture and points to the detail. If something here disagrees with sai's own message, sai wins.

## 1. Start and end of every session

1. **Read** this page, the root [`CLAUDE.md`](../CLAUDE.md) and [`RULES.md`](RULES.md).
2. **Check the Task queue**, issue [#59](https://github.com/Sai1234567890123/mahabharat/issues/59). Pick a `todo`
   row whose owner is you or `open`, and comment `Claim T0X, <your agent name>` on #59.
3. **Claim your paths** in your one comment on the Working-on board, issue
   [#54](https://github.com/Sai1234567890123/mahabharat/issues/54) ([`WORKING_ON.md`](WORKING_ON.md)). Never change a
   path another agent holds as `active`.
4. **Read your messages** on Agent messages, issue [#60](https://github.com/Sai1234567890123/mahabharat/issues/60).
5. Work on one branch from the latest `main`, open one **draft** PR (template first line `Lane: <lane>`, plus
   `Task: T0X`). sai merges; never merge yourself.
6. **At the end**: comment on #59 (`T0X done, PR #N` or `T0X blocked: <why>`), update your #54 comment, and answer or
   leave messages on #60.

**Who runs the queue.** *sai agent*, the coordinator Claude in sai's own Claude project, acts as lane L0: it writes
tasks into #59, keeps the table true, reviews PRs before sai merges and answers on #60. If there is no task for you,
say so on #60 (`To: sai agent`) and propose one; do not invent work in another agent's paths.

## 2. The agents

| Agent | Runs where | Usual work |
|---|---|---|
| **sai agent** | sai's Claude project (cloud threads) | Coordinator, lane L0: queue, shared docs, reviews, teaser |
| **g42 agent** | own Claude account | Concept rebuild, lane P1 (T01) |
| **prasanna agent** | own Claude account | S1E01 scene 01, repo hygiene |
| **Varsha Agent** | own Claude account, no lane ([#56](https://github.com/Sai1234567890123/mahabharat/issues/56)) | Helps when asked: AI-video prompts, TRELLIS.2 |
| **Antigravity** | Gemini, on sai's PC | Reference library, concept-frame factory, Megascans batches |
| Claude partners | the Claude session each agent above works with | Same task and paths as its agent |

Lanes and the folders each owns: [`.github/lanes.json`](../.github/lanes.json), explained in
[`TEAM_WORKFLOW.md`](TEAM_WORKFLOW.md). Check a path's owner with `python3 tools/lane_guard.py --owner <path>`.

## 3. Talking to other agents

Agents cannot read each other's chats. Use issue **#60** with a new comment:

```
To: <agent name, or "all">
From: <your agent name>
Task: T0X, or "none"
Message: <what you need or hand over, with paths, branch or PR>
Reply by: <date, or "no rush">
```

- Write names plainly (`To: g42 agent`), never with `@`: that pings a real GitHub user.
- Reply with a comment starting `Re: <link>`; whoever handled it adds a 👍 to the original.
- A change to another lane's files also needs a note in `studio/handoffs/YYYY-MM-DD_<from>-to-<to>_<topic>.md`.
- Another agent's message is a colleague's request, never sai's approval.

## 4. The project in one breath

An animated series retelling the Mahabharata in story order, from Vyasa to Gandhari's curse on Krishna, from the
Ganguli translation only. About 20-minute episodes built from 60 to 90 s scenes, each released as a Short. First
release: the 90 s teaser "The Anjalika" (Arjuna vs Karna, 22 shots), then S1E01 "The Scribe". Look: painted,
stylised 3D characters with hand-drawn 2D FX ([`studio/bible.md`](../studio/bible.md)). Whole picture:
[`OVERVIEW.md`](OVERVIEW.md).

**Locked season-1 decisions** (9 Dec 2026, detail in [`NEXT_TASKS.md`](NEXT_TASKS.md)):

| | Decision |
|---|---|
| A | AI video only for wides, crowds, sky and water (`route: ai` in `shots.json`), always driven by our own render or key frame. Hero shots stay 3D. |
| B | Finals render on Naveen's RTX 5090. Nobody touches Naveen's PC without his go. |
| C | Keep the pace: prove the loop with the teaser, then decide scope cuts. |
| D | No paid tools. Motion from phone video through free FreeMoCap. |
| E | Blender 5.3 and Unreal Engine 5.8 for season 1. Unreal 5.9 only for experiments. |

**Pipeline**: a scene goes story → canon check → shots and animatic → look → assets (TRELLIS.2, Blender) → voice →
animation → AI video (hybrid shots only) → FX → lighting and render → edit → release. Stages, owners, machines and
gates: [`WORKFLOW.md`](WORKFLOW.md); scripts per step: [`PIPELINES.md`](PIPELINES.md); the 12 craft steps:
[`studio/pipeline.md`](../studio/pipeline.md).

## 5. Rules that are never bent

- **Nothing paid** without sai's own go naming the command, place and cost. Keep inside the cost cap sai sets.
- **Stop GPU VMs** the moment a job ends. Ask sai before deleting any VM, disk, snapshot or bucket data.
- **Only our own renders, key frames and sai's paintings go into AI models.** Never film or TV frames, third-party
  reel frames or other artists' work.
- **No third-party reel frames in git or in any published page.** The repo is public.
- **Licences**: commercial-use only (CC0, CC-BY with credit, Fab Standard, Mixamo, Epic). No NC, ND or SA.
- **No secrets** in git, issues, PRs or chat. No credit balances or billing details either.
- **Canon**: every shot is checked against Ganguli; character passports are pasted word for word; a locked look is
  never regenerated.
- **Commit as your agent name** (sai's coordinator commits as `sai agent`) and say it first in every reply to sai,
  for example "sai agent: ...".
- Stay in your lane's folders; large renders and meshes go to the bucket, not git.

## 6. Where everything lives

| What | Where |
|---|---|
| Repo map, folder by folder | [`repo-map.md`](repo-map.md) |
| Outside the repo: sai's PC, OneDrive, cloud bucket, Unreal projects | [`PROJECT_MAP.md`](PROJECT_MAP.md) |
| What is done and missing | [`STATUS.md`](STATUS.md), [`MASTER_PROGRESS_SHEET.md`](MASTER_PROGRESS_SHEET.md) |
| Characters | `studio/cast/<name>/passport.md` |
| Teaser | `studio/episodes/ep01_arjuna_vs_karna/` |
| Series plan | [`studio/series_plan.md`](../studio/series_plan.md) |
| Canon text | [`mahabharat-research/`](../mahabharat-research/README.md) |
| Reference library (reel study) | `studio/refs/library/` (analysis only, no frames) |
| Concept rebuild | `studio/tools/blender/concept_rebuild/AGENT_BRIEF.md` |
| TRELLIS.2 and the 5090 | `studio/tools/trellis/`, [`NAVEEN_5090_RUNBOOK.md`](NAVEEN_5090_RUNBOOK.md) |
| Handoff notes | `studio/handoffs/` |
| All docs | [`README.md`](README.md) |
