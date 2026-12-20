# 1,234-Concept Pre-Production Plan — Concept Art → Motion Storyboard → Unreal & Blender → Final 15-Min Trailer

> **Rule (locked by sai, 20 Dec 2026):** Do **NOT** jump straight into final trailer renders until every concept in the **1,234 unique library** (`BALANCED_1234_10ACTS_STORYBOARD.json`) has:
> 1. **Concept art reference** (locked frame / palette / silhouette)
> 2. **Video motion storyboard (animatic)** (camera move, lens, timing on 2s, screen direction)
> 3. **Asset & scene built in Blender 5.3 + Unreal Engine 5.8**
> 4. **Approved by sai** → THEN final 4K 15-minute trailer render.

## Honest Scale Reality Check
- Generating **1,234 separate AI paintings + 1,234 AI videos** one-by-one hits rate limits fast (`image-generator` quota resets every ~5 hrs, and AI video costs money or RTX 5090 hours).
- **How real studios (*Fury Road*, *Ne Zha 2*, *MAPPA*, *Baahubali: The Eternal War*) handle 1,234 items cleanly:**
  1. **Batch by Shot (`360` shots across `10` Acts, not 1,234 isolated clips):** each shot combines **3–4 related concepts** (e.g., 1 lighting recipe + 1 camera move + 1 IG composition + 1 world/prop asset).
  2. **Separate "Look" items from "Motion" items:**
     - **Visual/Asset items** (`NB3_ASSETS` 176 + `WORLD_22_PROMPTS` 176 + `ACT_KEYFRAMES_10` 10): need **concept sheet / reference image** + **TRELLIS.2 / Blender / UE mesh**.
     - **Technical/Pipeline items** (`YOUTUBE_150` 150 + `CONCEPT_REBUILD_722` 722): implemented as **reusable Blender 5.3 / UE 5.8 shaders, camera rigs, lighting presets, compositor nodes, and Grease Pencil FX**.
  3. **Grade every shot `S / A / B / C` before animating:**
     - **`S` (~15–20 shots):** bespoke animation + hand-drawn GP FX + impact frames.
     - **`A` (~60 shots):** full 3D animation + library FX.
     - **`B` (~140 shots):** 3D on 2s + simple/no FX.
     - **`C` (~140 shots):** held frame / camera drift / matte projection.

## 4-Phase Execution Order

| Phase | Deliverable | Tool / Machine | Status |
|---|---|---|---|
| **Phase 1 — Master 1,234 Catalog & Storyboard** | Deduplicated `1,234` concepts balanced `123–124 / Act`, full 16 ZIP fields + 330-reel metadata, 10-Act Concept Art v2 (`9/10` new + `act08` fallback) | Repo scripts + Nano Banana 3 | **DONE (`1044929`, `9b67788`)** |
| **Phase 2 — Per-Shot Concept & Motion Storyboard (Animatic)** | Build **Blender 5.3 grey-box camera-move animatic (`MP4`)** per Act (`10` motion-storyboard clips, real lenses `24/35/50/85/135mm`, locked LEFT→/RIGHT← screen direction, temp conch/score) + finish **`act08` v2 concept art** | Blender 5.3 (headless) + ffmpeg | **Next** |
| **Phase 3 — Unreal 5.8 & Blender 5.3 World/Asset Build** | Lock **UE 5.8** environment plates (22 worlds, Megascans) + **Blender 5.3** hero rigs/sets + fix 31 `Needs fix` YT demos + finish remaining **12 TRELLIS.2 1536** assets (`A005`, `A048`, `A061`, etc.) | Naveen's RTX 5090 + Colab L4 (`185.21` units left) | Pending Phase 2 approval |
| **Phase 4 — Final Animated 4K 15-Min Trailer** | Replace animatic shots Act-by-Act with approved 3D renders (`S` shots on 1s/2s + GP FX + `Audio2Face-3D-v3.0` + Kuwahara photography grade) → final `3840×2160` H.264 + `-14 LUFS` mix | Blender 5.3 EEVEE/Cycles OPTIX + Resolve/ffmpeg | Pending Phase 3 approval |

## Ready Assets Right Now
- **4K Look-Dev Animatic (15:00):** `studio/episodes/trailer_15min/mahabharat_15min_master_trailer_v4_4k.mp4` (`443.34 MB`, `3840×2160 @ 24 fps`, `900 s`)
- **Side-by-Side Visual Storyboard:** `studio/episodes/trailer_15min/mahabharat_15min_storyboard_with_images.html`
- **Balanced 1,234-Concept Data:** `studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD.{json,csv,html}`
- **10/10 Native 4K Cycles OptiX V2 Renders:** `studio/episodes/trailer_15min/COLAB_L4_4K_10_ACTS_V2_SHEET.png`
