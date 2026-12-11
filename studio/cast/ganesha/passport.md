# @ganesha · passport v2 (S1E01 "The Scribe")

Ganesa (Ganesha), "obviator of obstacles" and "guide of the Ganas", whom Vyasa calls to mind on Brahma's counsel to write down the Bharata. He sets his condition (the pen must never stop), accepts Vyasa's counter-condition with "Om", and writes (sc01 S06-S11, sc03 V18).

Changes from v1: the tusk timing now points at the actual shot ("from sc01 S09"; v1 said "scene 04 onward", which is the canon-check scene number, not a shot) and the break is made precise (right tusk snapped off at half its length, the snapped piece becomes the stylus), matching the S09 action "snaps off his right tusk"; "luminous" skin becomes a satin sheen, because the web-series rule allows glow only on energy, sun and fire, never on skin (`bible.md`); the four hands are now assigned so the sheet and every shot agree. The rest of the design is kept.

## Descriptor (paste verbatim, never shorten)

Ganesha, divine four-armed elephant-headed scribe, warm vermilion-terracotta skin with a soft satin sheen, broad serene brow with a pale sandalwood and red tilak, calm dark eyes, curved trunk resting toward the left, large ears, short curved ivory tusks (from sc01 S09 onward the right tusk is snapped off at half its length and the broken piece is his stylus), a simple tiered gold Vedic crown with lotus carving, bare upper torso adorned with a sacred white upavita thread and a carved gold necklace, four arms wearing plain gold armlets and bracers, the upper right hand raised in calm blessing, the upper left holding a closed pink lotus bud, the lower left steadying palm-leaf sheets and the lower right holding a writing stylus, dressed in a rich saffron-gold silk dhoti, seated cross-legged opposite Vyasa.

## Signature items

- The right tusk: intact until S08, broken at half length from S09, forever after.
- The stylus in the lower right hand (bronze pen in S07-S08, the tusk-piece from S09).
- Trunk curled toward his own left.

## Tell

The writing hand never stops. Only two things halt it: a dense knot of Vyasa's verse (S10, Ganguli 484-486), when he tilts his head and the stylus hovers; and the instant of the break (S09), which is cut so fast it reads as one continuous stroke.

## Drift check

Count the tusks every shot: two whole tusks before S09, one whole (left) and one half-length jagged stub (right) from S09. Trunk toward his left. Four arms, two of them writing hands. Sandalwood-and-red tilak. No mouse vahana, no modak, no axe or noose in S1E01.

## Costume by stage

| Stage | Shots | Look |
|---|---|---|
| Tusk-intact | sc01 S06, S07, S08 | As descriptor with both tusks whole; bronze stylus in the lower right hand. Variant tag for prompts: `@ganesha (tusk intact)`. |
| The break | sc01 S09 | Lower right hand grips the right tusk at its middle and snaps it; 2-frame white-gold impact frame in 2D; the piece goes straight onto the leaf. No blood, no crack of bone, no pain on the face. |
| Tusk-broken | sc01 S10, S11, sc03 V18 and every later episode | Right tusk a jagged half-length stub; the snapped piece (about 14 cm of ivory, the broken end worn to a point as he writes) is his stylus. Variant tag: `@ganesha (tusk broken)`. |

The descriptor's bracket already names both states: for S06-S08 frame prompts, add "both tusks whole" after the descriptor; for S09 onward, add "right tusk broken at half length".

## Props and weapons (canon names)

- **Lekhani**, the "pen" of Ganguli 472: a slim bronze stylus in S07-S08 (design), which fails in S08.
- **Danta-lekhani**, the broken tusk used as the pen from S09 (added beat; see canon note).
- **Tala-patra** palm-leaf sheets, incised; finished leaves slide aside into a growing stack.
- **Padma**, a closed lotus bud in the upper left hand (design).
- No weapons in S1E01.

## Voice

- **Hindi VO casting:** a warm, rounded mid-baritone of indeterminate age (sounds 35-45), light and quick, with a smile in it; pace a touch faster than Vyasa's, matching a pen that never stops. Never cartoonish, never booming.
- **Shloka delivery:** he does not recite; he writes. His one sacred sound is the "Om" of assent (Ganguli 475): a single unhurried Om of about three seconds, open "O" moving to a closed humming "m", recorded dry and then given a short warm room tail, no chorus. His condition line is spoken plainly in Hindi.
- **Phonetics:** Ganesa / Ganesha = guh-NAY-shuh; Ganapati = GUH-nuh-puh-tee; Ganas = GUH-nuhs; Om = OHM (long O, closed m); Vyasa = VYAA-suh.

## Rig spec

- Height 195 cm standing (taller than Vyasa, design), heavy rounded belly and broad shoulders, head-to-body ratio 1:5.5. Seated for all S1E01 shots.
- Rigify human body with two extra arm chains rooted at upper shoulder bones (`shoulder_upper.L/R`), each with its own IK/FK switch; the lower pair carries the writing.
- Head: trunk as a 14-bone spline-IK chain with a tip curl control and a squash-stretch-free setting; ears as 3-bone chains with a slow secondary-motion (jiggle) layer; eyelids and brow on shape keys.
- **Tusk switch:** a custom property `tusk_state` (0 = intact, 1 = broken) drives visibility between `GEO_tusk_R_intact` and `GEO_tusk_R_stub`; the snapped piece is a separate prop `SM_ganesha_tusk_stylus` parented to the lower right hand from S09. Never animate the break as a mesh fracture; it is a cut on the impact frame.
- Lip-sync: the mouth sits under the trunk; Rhubarb shapes `vis_A` to `vis_H` and `vis_X` drive the lower lip and the corners only, at about 40% strength, with a small trunk-base lift on `vis_D` and `vis_E`. Expression lives in the eyes and brow.
- Cloth sim on the dhoti hem and upavita thread only; no hair.

## Age variants

None. He is the same in every episode; only the tusk state changes.

## Canon sources (Ganguli, `mahabharat-research/source/B01-adi.txt`)

- Brahma: "Let Ganesa be thought of, O Muni, for the purpose of writing the poem": 456-457.
- Vyasa calls him to mind; "Ganesa, obviator of obstacles, ready to fulfil the desires of his votaries" comes at once: 462-464.
- Saluted and seated; "O guide of the Ganas! be thou the writer of the Bharata": 465-467.
- "I will become the writer of thy work, provided my pen do not for a moment cease writing": 471-472.
- Assents with "Om!" and begins to write: 474-475.
- "Even the omniscient Ganesa took a moment to consider": 484-485.
- Ganguli gives no physical description of Ganesha. Elephant head, four arms, colour, crown, lotus, tilak and stylus material are all iconographic or design choices.
- **Added:** the tusk-breaking. Not in Ganguli; from later retellings. Kept on purpose by sai's decision of 2026-11-26 (`episodes/s1e01_the_scribe/canon_check.md`). Always label S09 `added`.

## Period rules

Writes on incised palm leaves (or birch bark) with a stylus; never paper, ink pen, book or bound codex. Gold only on crown, necklace, armlets and bracers. Glow only as the divine light around him when he appears (S06) and on the S09 impact frame, never on skin. Always in a locked, symmetrical sacred frame for his arrival and the break (`bible.md`).

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
