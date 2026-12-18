# Before any render longer than one hour (from study 022)

1. GPU driver: NVIDIA Studio driver on the GTX 1650, not the Game Ready one. Watch GPU use in Task Manager for the first frame; under 70 percent means something is wrong.
2. Device: Cycles set to GPU (CUDA). EEVEE finals are our default (`studio/pipeline.md` step 10).
3. Run `scene_budget_audit.py`; fix every HEAVY and EMIT warning or write why it stays.
4. Lights: one gold key, one blue fill (bible look). No extra panel lights to "fix" a dark area; move the key instead.
5. Imported assets: check scale and apply it before import; recreate broken materials instead of patching UVs.
6. Test frame first: one frame at 960x540, time it, multiply by the frame count. Over budget: lower samples or split passes.
7. Render to an image sequence (PNG/EXR), never straight to video, so a crash loses one frame.
8. Save and copy the .blend to the bucket before the long run.
