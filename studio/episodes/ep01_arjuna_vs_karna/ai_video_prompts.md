# The Anjalika: AI-video prompts for A02, A08 and A21

These are the three teaser shots proposed as `route: ai` (decision A in [`docs/NEXT_TASKS.md`](../../../docs/NEXT_TASKS.md),
task 10). The route is still waiting on sai's approval (task 5). This page gives the full image-to-video setup for each
shot, so the test on the RTX 5090 can start as soon as that machine is online.

The general motion prompts in [`motion_prompts.md`](motion_prompts.md) stay as they are. This page goes further for the
three AI shots only: it names the driving images, the control passes, what the model may and may not move, and how the
result goes back into the 3D cut.

## Rules for all three shots

- **Driven only by our own images.** Every input is one of ours: a Blender layout render from
  [`layout/cameras.json`](layout/cameras.json), its depth pass, or a key frame in
  [`keyframes_nb3/best/`](keyframes_nb3/best/). Those key frames were painted over our layout renders, with sai's own
  concept paintings (`refs/concept/`) as the style reference. Never a frame from sai's reference reels, a film, TV or
  another artist (house rules in [`docs/RULES.md`](../../../docs/RULES.md), and the Never rules in
  [`studio/bible.md`](../../bible.md)).
- **No hero performance.** No hero face or hero action is generated. Arjuna, Karna and Krishna are either 3D
  composites over the plate (A02, A08) or not on screen as people (A21: only a still dark shape).
- **Open models with clear commercial licences only.** First choice: Wan 2.2 (Apache 2.0). For the depth-driven
  shots, the Wan 2.2 VACE Fun A14B control model. LTX is the fallback only after its weights licence has been read
  and okayed for a monetised series, because the house rules forbid models whose licence is unclear.
- **Runs on the RTX 5090 only**, never on a rented GPU or a paid API without sai's go (decision B and the money
  gates in the bible).
- **Every take is logged** in the studio `log.md` (model, prompt version, seed, cost, verdict), as the bible asks.

### Settings (all three)

| Setting | Value |
|---|---|
| Model | Wan 2.2 A14B, image-to-video (A21) or VACE Fun with depth control (A02, A08) |
| Size | 1280 x 720 (16:9; keep the subject inside the centre 9:16 band for the vertical cut) |
| Length | 81 frames at 16 fps (about 5 s), then interpolate and conform to 24 fps in the edit |
| Takes | 3 per shot, seeds 101, 202, 303, so a take can be re-run exactly |
| Steps / CFG | the workflow defaults first; change one thing at a time and write it in the take note |
| Out | `renders/ai/<shot>_t<nn>.mp4` on the PC, not in git (large files go to the bucket) |

### Negative prompt (all three)

```
text, letters, captions, subtitles, watermark, logo, signature, border, split screen, cartoon, anime, cel shading,
vector art, flat colours, plastic 3D render look, CGI look, video game look, mannequins, photo of real people, real
actor likeness, modern objects, gore, blood, wounds, extra limbs, deformed horses, extra horses, horses merging,
parasol, canopy, awning on chariots, flicker, strobing, colour shift, frame jitter, warping ground, morphing banners,
fast camera, shaky camera, zoom blur
```

---

## A02: the two armies (5 s, setup)

**Card:** Extreme wide, 24mm, eye level, slow push-in. Two chariots face each other across a cleared ring of red earth
while two halted armies watch. Sound: wind, a far drum heartbeat, banners snapping.

**What the AI makes:** the plate only. Land, sky, dust, the two halted armies, the far banners, the low sun. The two
chariots stay 3D and are composited on top (route note in `shots.json`).

**Inputs**

| Input | File | Status |
|---|---|---|
| First frame | `keyframes_nb3/best/A02.jpg` (take 2, score 76) | exists |
| Depth control | depth pass of the layout camera pushing in from `pos [0, -27, 1.7]` to `pos [0, -23, 1.7]`, `look_at [0, 0, 4.2]` fixed, 24 mm, 120 frames, ease in and out | to render in Blender from `layout/cameras.json` |
| Chariot matte | the two chariots and their horses as a white matte from the same camera move | to render with the depth pass |

The best key frame paints the chariots larger than the card's 5 percent of frame height. That does not matter here,
because the 3D chariots replace them, but the 3D chariots must be framed from the layout camera, not from the painting.

**Prompt**

```
Classical academic oil painting come to life, visible oil brushwork and canvas weave, warm gold light from a huge low
late-afternoon sun on the right. Extreme wide view of an ancient Indian battlefield: a broad cleared ring of trampled
red-brown earth, two halted armies standing still as dark silhouettes along the left and right horizon, tall banners
on poles above them.
The camera pushes in very slowly and steadily at eye level toward the empty gap in the centre of the ring.
Pale gold dust drifts slowly from left to right across the ground in soft layers. The banners ripple and snap in the
wind. The soldiers stand still, only a slight sway in the crowd. The sun stays fixed, the light does not change.
The two chariots in the ring stay completely still. No new people, no new chariots, nobody walks into the ring.
Painted look of the first frame kept on every frame. No text.
```

**Comp:** hold out the chariot matte, put the 3D chariots (white horses and green ape banner left, dun horses and
gold banner right, no canopies) over the plate, then a dust pass over everything so the chariots sit in the same air.

**Check before keeping a take:** the push-in has no jitter; the horizon stays level; the army silhouettes do not melt
or multiply; dust moves left to right only; no figure walks in.

---

## A08: the arrow sky (5 s, twist)

**Card:** Crane up from ground to high top-down, 24mm. The sky fills with so many arrows that they blot out the sun,
and the frame drops into blue dusk. Sound: a rising roar of wind and shafts, then sudden quiet.

**What the AI makes:** the light change and the crowd: the field seen from the rising crane, the armies below raising
shields, and the shadow of the arrow dome sweeping over the field as the gold light drops into blue dusk. The hero
arrows (blue from Arjuna, orange from Karna) come from the FX library (`arrow_streak` in
[`studio/fx/`](../../fx/README.md)) and the two chariots stay 3D, as the route note says.

**Two things to settle first**

1. **A top-down camera cannot see the sun.** The card ends top-down, so the sun going out has to read as light on the
   ground: the gold field goes into the dome's moving shadow and turns blue. The prompt below is written that way.
   The other reading is to end the crane looking up at the dome against the sun, which means a new camera in the
   layout. I went with the card as written.
2. **In the best key frame the arrows lie on the ground.** `keyframes_nb3/best/A08.jpg` (take 2, score 87) paints the
   arrows as streaks flat on the earth, not as a dome in the air. For the AI pass this is safer anyway, because the
   arrows come from the FX library, but the key frame needs a fix note for the next take: "the arrows are in the air
   between the camera and the ground, with their shadows on the ground".

**Inputs**

| Input | File | Status |
|---|---|---|
| Last frame | `keyframes_nb3/best/A08.jpg` with the ground arrows painted out, or the next take with the fix above | to make |
| First frame | a key frame from the low start of the crane, painted over a layout render the same way as the other key frames | to make (new layout camera) |
| Depth control | depth pass of the crane from about `pos [0, -20, 2]` looking at the duel ring, rising and tilting down to the layout camera `pos [0, -9, 44]`, `look_at [0, 1.5, 0]`, 24 mm, 120 frames | to render in Blender |
| Chariot matte | the two chariots along the same move | to render with the depth pass |

Without the first frame, run A08 as plain image-to-video from the last frame with a slow pull up (the camera rises
further from the top-down frame). That loses the start of the crane but needs nothing new.

**Prompt**

```
Classical academic oil painting come to life, visible oil brushwork and canvas weave. A vast ancient Indian
battlefield seen from a camera that rises smoothly from near the ground to high above, ending looking straight down on
a ring of pale trampled earth with two small chariots facing each other in the centre, armies packed around the edge
of the ring.
As the camera rises, a huge soft shadow spreads across the field from the edges toward the centre, as if something
vast has covered the sky. The warm gold sunlight on the ground fades and the whole field sinks into cool blue dusk.
Around the ring the soldiers lift their round shields above their heads, a ripple of shields moving through the
crowd. Dust hangs in the air. The two chariots stay still.
Smooth, slow, steady crane move, no shake. Painted look kept on every frame. No text.
```

**Comp:** chariots in 3D; the arrow dome from `arrow_streak` in two layers (far: dense thin streaks, near: a few big
blurred shafts across the lens), blue from the left and orange from the right; then the sudden quiet on the last
second is a hold with the dome complete and the field in blue.

**Check:** the shields rise once and stay up; no soldier walks into the ring; the light change is one smooth fade, not a
flicker; the ring and the chariot positions match the layout at the end.

---

## A21: the light into the sun (5 s, reaction)

**Card:** Wide, 24mm, crane up. A column of light rises from where Karna fell and enters the sun. Sound: a low choir,
wind.

**What the AI makes:** the whole shot, from the locked key frame. No hero is on screen as a person: Karna is only a
still dark shape on the ground by the sunken wheel, and it must not move.

**Inputs**

| Input | File | Status |
|---|---|---|
| First frame | `keyframes_nb3/best/A21.jpg` (take 3, score 84) | exists |
| Camera reference | layout camera `pos [-7.5, -30, 5.5]`, `look_at [5, 0, 13.5]`, 24 mm | in `layout/cameras.json` |

**One thing to settle:** the bible's style notes say the sacred moments, the light column included, are locked,
symmetrical frames, while the card says crane up. The prompt keeps the move small (a gentle rise and tilt up, under a
tenth of the frame), so it still reads as a held, sacred frame. If sai prefers it fully locked, drop the camera line.

**Prompt**

```
Classical academic oil painting come to life, visible oil brushwork and canvas weave. A wide view of an ancient Indian
battlefield at dusk, armies standing still along the horizon, a deep blue and rose sky, a dim red sun high in the sky.
A thin column of soft gold light rises from a still dark shape lying on the sand beside a sunken chariot wheel. The
light climbs slowly and steadily up into the sun. As it reaches the sun, the sun warms from dim red to bright gold and
a soft gold glow spreads through the sky and over the dust.
A chariot without a banner slowly turns away to the right. The dark shape on the ground does not move at all.
The camera rises very gently and tilts up a little, slow and smooth. Calm, still, reverent. Painted look of the first
frame kept on every frame. No text.
```

Add to the negative prompt for this shot only: `body moving, person standing up, face, blood, spirit figure, ghost,
angel, glowing person`.

**Check:** the light is one clean column from the shape to the sun (no branching, no figure inside it); the shape on
the ground never moves; the sun changes colour once, smoothly; no gore. Karna's banner, if visible, stays gold, and
nothing appears that the canon does not have (`canon_check.md`, lines 12130 to 12133: "From that body of the fallen
Karna a light passing through the welkin penetrated the sun").

---

## After the test (task 10)

For each shot, put the best AI take beside the 3D version of the same shot in the animatic and let sai choose. Record
the result here in a short table (shot, take, seed, score, sai's pick), so the route in `shots.json` can be confirmed
or moved back to `3d`.
