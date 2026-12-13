# Mahabharat project map (as of 30 Oct 2026)

This map covers everything built so far in this thread, from the start to now.

## 1. Tools and pipeline

| Stage | Tool | Notes |
|---|---|---|
| Concept images | Nano Banana 2 (`gemini-3.1-flash-image`) on Vertex AI, project `aiautomationplatform`, via ADC | Earlier rounds used `gemini-2.5-flash-image` |
| Scoring and research | gemini-4-argon, with Google Search grounding for research | Every image and Unreal view is scored 0–100 |
| Image to 3D | TRELLIS.2-4B on a GCP L4 | `trellis-l4-1024` in us-central1-a, plus a snapshot copy `trellis-l4-x` in asia-southeast1-a |
| Clean-up and export | Blender 5.2 through the native MCP | Real-world scale, FBX export |
| World | Unreal Engine 5.8.3 through the Python MCP | Project `MahabharataWorld`, Nanite on all models |

**Known limits:**
- L4s are often sold out (all US zones were full on 30 Oct).
- The 4 GB GTX 1650 can't render full-size EEVEE frames.
- Unreal screenshots only work while the editor window is in front.

## 2. Timeline

1. **Krishna head (phase 1):** a TRELLIS.2 1024 head (74%), then MPFB face versions v27 and v35. Open item: the upper lip still hides the teeth. See `art/krishna/KRISHNA_BLENDER_PIPELINE.md`.
2. **First Hastinapur (deleted):**
   - red sandstone GCP concepts
   - a Blender block city, which matched the concept 32% (overview) and 26% (gate)
   - a Kurukshetra blockout

   These were deleted at sai's request (files to the Recycle Bin, Unreal assets removed).
3. **Concept study:** 52 of sai's own concept images analysed; image 27 (a book cover reference) was removed. Nine worlds were identified, listed in `world/MAHABHARAT_WORLD_BIBLE.md`.
4. **Palace painting:**
   - **gemini-4-argon review:** image B (gold domes, green columns) is the palace, image A is a temple.
   - **Regenerations:** several Nano Banana 2 versions; the pick is **new_b** (72). Files are in `world/concepts`.
5. **First 3D kit, 16 asset images (each 80–90):** TRELLIS.2 produced 15 models. The throne hall failed.
6. **Second 3D kit, 6 assets:**
   - new_b palace (83)
   - Hanuman (95)
   - Hindu torana (88)
   - fountain terrace (88)
   - river boat (88)
   - throne hall (85)

   Five were built. The throne hall is still being fixed (see 4).
7. **Unreal `L_Hastinapur`:** assembled to match new_b. The match score went 21 → 35 → 39 → 49 → 54 → **58%** (two scorings of the same final view, 59 and 57).
8. **City plan:** researched online (Mahabharata, Arthashastra, Vastu, plus sai's video notes) and written to `world/HASTINAPUR_CITY_PLAN.md`.
9. **District paintings:** 16 made (HAST-01 to HAST-16), in `world/concepts/districts`. They score 58–68 and fresh regeneration rounds are running.

## 3. 3D models and where they are used in Unreal

| Model | Height | Used in `L_Hastinapur` |
|---|---|---|
| new_b palace | 120 m | Centre |
| Garuda statue | 50 m | Left of the palace stairs |
| Hanuman statue | 50 m | Right of the palace stairs |
| Hindu torana | 30 m (×1.6) | 2, over the processional avenue |
| Fountain terrace | 17 m | 2, flanking the avenue |
| River boat | 12 m | 28, on the Ganga channels |
| Mansion | 16 m | About 500, city and palace wings |
| Temple | 40 m | About 95, city |
| Chhatri | 10 m | About 100, plaza and rooftops |
| Wall section and bastion tower | 18 m and 26 m | About 210, river walls |
| Ghat steps | 10 m | 16, riverbanks |
| Lamp pillar | 12 m | 18, avenue |
| Market stall | 4.5 m | About 30, city |
| Royal elephant and royal chariot | 4.5 m and 5 m | Procession |
| Victory column | 35 m | Foreground |
| Ganesha statue | 25 m | Unused (Hanuman replaced it) |
| Gate arch, old palace | — | Unused (replaced by the torana and the new_b palace) |

## 4. In progress right now

- **Throne hall:** generation at 1536 now works, after a memory-safe hole-fill fix. The GLB export's simplify step ran out of GPU memory. The fix (pre-simplify, no remesh pass, 4K texture) is queued on `trellis-l4-x`.
- **City building kit:** six buildings, each scoring 82–88, are building on `trellis-l4-x`:
  - chatushala courtyard house
  - merchant townhouse
  - guild workshop row
  - neighbourhood shrine
  - treasury
  - commoner's house
- **District paintings:** fresh regeneration of anything below 80.
- **Palace materials:** splitting the palace into gold, malachite and marble materials in Blender (not started).

## 5. Still to build (from the city plan)

- Gates: the Indra gate and the elephant kill-box gatehouse
- The citadel's Lion Gate
- Interiors: the dice hall, the throne hall interior and the hanging gardens
- Utility buildings: the elephant stables, the theatre and arena, the stepwell, the hospital and the gurukula
- Street props: drains, wells and stalls
- **Other worlds:** Kurukshetra, Dwaraka, Maya Sabha, the hill kingdoms, the forest, Vrindavan, Mathura, and Vishvarupa (effects)

## 6. Costs and resources to watch

- **VMs:** `trellis-l4-x` (asia-southeast1-a) is running for the current batch and must be stopped when it finishes. `trellis-l4-1024` (us-central1-a) is stopped.
- **Snapshot:** `trellis-l4-snap` exists. Deleting it needs sai's go.
