# S1E01 `sc01` hermitage colour script v1 (prasanna agent, 2026-12-11)

NEXT_TASKS task 14, first draft for sai to pick from. It follows the bible's series lighting (gold key `#FFC27A`,
blue shadow and fill `#3E5A86`, ambient `#7F93B8`; glow and bloom only on light, fire and divine energy, never on
skin) and the episode checklist (Brahma appears in light). The set already has these four lights: `Sun_DawnGoldRim`,
`Fill_BlueDawnSky`, `Key_HomaFire`, `Key_DiyaFlame`. The script below says how strong each is, beat by beat.

The arc: **blue dawn, gold visitation, firelight work, one lamp.** The scene gets warmer and smaller as it goes,
from a whole sky to one flame.

| Beat | Shots | Time | Key | Dominant / accent | Lights (sun, sky fill, homa, diya) | Note |
|---|---|---|---|---|---|---|
| 1 Blue dawn | S01-S02 | 0-11 s | Sun low, rim only | Blue-grey `#7F93B8` mist, pale gold rim `#FFC27A`; fire a small orange point `#E8792E` | 0.4, 1.0, 0.6, 0.2 | Before the poem has a writer the world is cool and still. Vyasa lit mostly by sky fill, fire on one cheek. |
| 2 Gold visitation | S03-S05 | 11-31 s | Brahma is the key | White-gold `#FFE9A8` from above centre; the sky drops a stop; shadows go deep blue `#3E5A86` | 0.3, 0.6, 0.4, 0.2, plus Brahma area light 2.0 | Light comes from him, not the sun. Symmetrical frames, glow on the lotus and halo only. S04's three flashes are painted, each one colour: star blue `#A9C4DD`, ocean teal, war orange `#E8792E`. |
| 3 Brahma leaves | end of S05 | 30-31 s | Back to dawn | Gold fades out over 12 frames; blue returns | as beat 1 | A single bell; the frame looks emptier than before. |
| 4 Ganesha arrives | S06-S07 | 31-43 s | Homa fire | Warm orange `#E8792E` on faces, saffron-red on Ganesha `#D88A3A`, cool blue backs | 0.5, 0.7, 1.4, 0.4 | Warmth comes with the writer. A soft chime-flash of warm white on his arrival (4 frames, not a glow on his skin). |
| 5 The work | S08-S10 | 43-60 s | Fire and diya, close | Palm-leaf cream `#E9CF9A`, bronze stylus, ivory `#F2EAD6` | 0.5, 0.6, 1.4, 0.8 | S09's impact: 2 frames flat white-gold `#FFF1C2` (bible: 1-3 flat-colour impact frames), then back. S10 is the episode's one light, warm beat: keep it soft. |
| 6 The lamp | S11-S12 | 60-72 s | Diya only | Everything falls to deep blue-black `#14110E`; one gold flame `#FFB02E` spreading a warm circle | 0.0, 0.6 to 0.1, 1.4 to 0.3, 0.8 to 2.5 | "Like a lamp dispelling darkness": the world dims first, then the lamp fills the frame. The title is an edit overlay. |

## What to make next

- Six colour keys, one per beat, as painted frames over the layout stills (`layout/contact_sheet.png` gives the
  framing). Draft by Claude, sai picks (same loop as the teaser's colour script, task 4).
- Light values above are starting points for the 5090 EEVEE pass; the CPU layout stills are not graded.
