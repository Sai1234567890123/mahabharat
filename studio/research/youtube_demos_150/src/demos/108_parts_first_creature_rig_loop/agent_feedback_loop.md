# Creature action loop for a crew agent (study 108, adapted: no paid video, no paid model)

The video's loop: logical parts -> rig -> one action at a time against a reference -> two short feedback rounds per
action. Ours, run by a Claude crew agent with Blender scripts (no MCP needed, no computer use):

1. **Reference** (free only): Muybridge "The Horse in Motion" plates (1878, public domain) or sai's own phone video
   of a real horse. Never film or TV frames. Store under `studio/refs/` with a licence line.
2. **One action per round**: `trot`, `walk`, `rear`, `stand_idle`, `stumble` (Kurukshetra). Ask for each at a
   readable length; retime later (the video generates at half speed and speeds up; we key on twos and scale with
   the NLA strip).
3. **Contact sheet** after every round: frames on twos side by side with the reference plate at the same phase.
4. **Feedback in one or two sentences**, written to `round_log.md`:
   - "round 1 trot: hind legs too symmetrical; offset HL by 1 drawing" (video 10:37: break symmetry)
   - "round 2: hoof contact too soft; 2-frame accent on contact" (video 10:11: exaggerate at impact)
5. Stop at two rounds unless sai asks for more; then hand the action to the shot (teaser chariot shots, Kurukshetra).

Done when: no foot slides on contact frames, diagonal pairs land on the same drawing, the body drops twice a stride.
