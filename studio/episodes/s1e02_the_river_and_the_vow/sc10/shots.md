# The River and the Vow: The River Runs Shallow (Scene 10): shot cards (85 s, 13 shots)

Source: Ganguli, Adi Parva (mahabharat-research/source/B01-adi.txt) lines 12161-12232. Aspect 16:9 with 2.39:1 letterbox; subject inside the 9:16 centre band for Shorts.

Location: Montage of Santanu's reign (Hastinapura sacrifice, the peaceful kingdom); then, years later, a narrower stretch of the Ganga in the royal forest at midday, the river suddenly low over pale stones, and upstream a young archer on a rock before the held water. World GNG (Ganga riverbank (Yamuna landing is a re-dress)), UE level `/Game/Unbuilt/L_Ganga`.

Screen direction: The river flows RIGHT to LEFT. Santanu LEFT, downstream, facing right; Devavrata RIGHT, upstream, facing left. Santanu moves LEFT to RIGHT along the bank.

Rules: one action per shot; hook readable with the sound off in the first 3 s; no text in frame; no gore; no crowds in close shots; newborns only as cloth, light and water; the last shot holds its pose to the last frame.

Grade (S/A/B/C) sets how much hand work a shot gets; Route is 3d (built and animated) or ai (painted key frame driven by our own layout render, decision A); Canon gives the Ganguli lines and the verdict (see canon_check.md). Staging is the layout blockout: set, zone, pose (read by `_series_layout/blockout.py`).

- **I. The just king:** S01 to S02
- **II. The held river:** S03 to S09
- **III. The son who hides:** S10 to S13

| Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Route | Canon |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 8 s | C | transition | @shantanu | Medium, 35mm, slow track (painted montage) | @shantanu, king of kings, pours an offering at a sacrifice in Hastinapura. | Warm drone, distant chant (FS-553453), Vyasa VO. | 3d | 12161-12205 dramatised |
| S02 | 0:08 | 7 s | C | transition | none | Extreme wide, 24mm, slow lateral drift (painted montage) | The kingdom at peace: deer graze unafraid by the river road; a village sleeps under the stars. | Birdsong, then night insects; the drone. | ai | 12177-12202 dramatised |
| S03 | 0:15 | 6 s | B | setup | @shantanu | Wide, 35mm, tracking | Years later, @shantanu runs along the riverbank after a deer he has struck. | Footsteps on stones (FS-252802); his breath. | 3d | 12217-12218 canon |
| S04 | 0:21 | 6 s | B | accident | @shantanu | Medium, 35mm, locked | @shantanu stops: the great river has gone shallow over pale stones. | The river's sound oddly faint (FS-132048). | 3d | 12218-12219 canon |
| S05 | 0:27 | 5 s | B | setup | @shantanu | Close-up, 85mm, locked | @shantanu wonders why the first of rivers runs so low. | A low roar begins far upstream. | 3d | 12219-12221 canon |
| S06 | 0:32 | 9 s | A | twist | @devavrata | Extreme wide, 24mm, slow push-in upstream | Upstream, the river is held back where a celestial weapon stands across the flow; a youth stands on a rock beside it. | Roar of held water (FS-760050); a humming tone in the barrier. | ai | 12221-12226 dramatised |
| S07 | 0:41 | 8 s | S | payoff | @devavrata | Medium close, 50mm, slow quarter orbit | @devavrata holds the river with his weapon, bow drawn, calm. | Bowstring creak (FS-141580), release (FS-534940), thrum. | 3d | 12222-12224 dramatised |
| S08 | 0:49 | 6 s | A | payoff | none | Insert, 100mm, locked | The arrow joins the barrier; the light pulses along it and the held water shudders. | Thrum; the humming tone rises a step. | 3d | 12223-12226 dramatised |
| S09 | 0:55 | 6 s | A | reaction | @shantanu | Close-up, 85mm, locked | @shantanu stares at the held river and the youth, astonished. | Held-water roar. | 3d | 12224-12226 canon |
| S10 | 1:01 | 6 s | A | twist | @devavrata, @shantanu | Over-the-shoulder from Devavrata onto Shantanu, 85mm, rack focus | The youth sees his father and knows him at once; the king does not know his son. | The roar softens. | 3d | 12226-12230 canon |
| S11 | 1:07 | 5 s | A | reaction | @devavrata | Close-up, 85mm, locked | @devavrata's face: recognition, a breath, and a choice not to call out. | Silence under the roar. | 3d | 12229-12231 canon |
| S12 | 1:12 | 6 s | A | twist | @devavrata | Medium, 50mm, locked | @devavrata lifts a hand and a veil of shimmering mist rolls over him and the rock. | A whisper of wind (FS-711106). | 3d | 12230-12232 canon |
| S13 | 1:18 | 7 s | A | payoff | @shantanu | Wide, 35mm, locked | The mist clears: the rock is empty and the river runs again; @shantanu stands alone. | The river's full roar returns (FS-251655); the drone drops. | 3d | 12231-12232 dramatised |

Total: 85 s.

## Frames and staging

- **S01 `the_just_king`** (medium, 35 mm, track; HST centre; @shantanu centre): Medium, warm painted light: @shantanu at frame centre before a square brick fire-altar, facing right, pouring ghee from a wooden ladle; priests soft behind him. Grey begins at his temples.
  - @vyasa: “While Santanu ruled the earth, no deer, boars, birds, or other animals were needlessly slain.”
- **S02 `the_peaceful_kingdom`** (establishing_wide, 24 mm, track; GNG background): Painted extreme wide: a river road at dawn with deer grazing unafraid at centre, dissolving to a thatched river village asleep under stars.
  - Route note: Landscape plate only: Wan 2.2 image-to-video driven by our own painted key frame from the L_Ganga layout render; deer and village huts are 3D kit elements composited on top.
- **S03 `chasing_the_deer`** (wide, 35 mm, track; GNG left; @shantanu left): Wide, midday forest light: @shantanu on foot moving LEFT to RIGHT along a narrow stretch of the Ganga, horn bow in his left hand, eyes on the deer's tracks; the deer is out of frame ahead.
- **S04 `river_shallow`** (medium, 35 mm, locked; GNG left; @shantanu left): Medium: @shantanu at left of centre facing right, stopped on the bank; at his feet the water strangely low over pale stones, small fish flapping in thin pools.
- **S05 `why_so_low`** (close_up, 85 mm, locked; GNG left; @shantanu left): Close-up of @shantanu at frame centre facing right, brows drawn, squinting upstream into the light.
- **S06 `the_held_river`** (water, 24 mm, slow_push; GNG water; @devavrata right): Narrow river gorge: a curved barrier of white-gold light across the water, the river piled up behind it in a glassy bulge, spray in the sun; @devavrata small on a rock at the RIGHT bank, inside the centre band.
  - Route note: River and spray plate (water): image-to-video from our Unreal render of the arrow-dam set. The barrier glow is our 2D FX and Devavrata is 3D, both composited on top.
- **S07 `devavrata_holds_the_river`** (medium, 50 mm, orbit; GNG right; @devavrata right): Medium close of @devavrata on the rock at frame centre, facing left, the tall black silver-banded bow at full draw, a last arrow glowing white-gold; high hair knot and white uttariya lifted by the spray-wind; the held water towering behind him.
- **S08 `the_weapon_holds`** (insert, 100 mm, locked; GNG water): Insert at frame centre: the glowing barrier where the new arrow strikes in, white-gold light running along it in both directions, water pressing glassy behind it.
- **S09 `the_king_wonders`** (close_up, 85 mm, locked; GNG left; @shantanu left): Close-up of @shantanu at left of centre facing right, spray light flickering on his face, mouth slightly open.
- **S10 `son_knows_father`** (over_the_shoulder, 85 mm, locked; GNG two_shot; @devavrata right, @shantanu left): Over @devavrata's shoulder and high knot (frame right, soft) onto @shantanu far down the bank at left of centre, shading his eyes.
- **S11 `he_does_not_call`** (close_up, 85 mm, locked; GNG right; @devavrata right): Close-up of @devavrata at right of centre facing left, clear dark eyes on his father; the barrier light on one side of his face.
- **S12 `the_illusion`** (medium, 50 mm, locked; GNG right; @devavrata right): Medium of @devavrata on the rock at frame centre, facing left, one hand raised; a veil of shimmering mist rolls in from the water and covers him.
- **S13 `the_vanishing`** (wide, 35 mm, locked; GNG left; @shantanu left): Wide: @shantanu at left of centre on the bank, small, facing right toward the empty rock; the barrier gone; the river surging back over the pale stones from right to left.
