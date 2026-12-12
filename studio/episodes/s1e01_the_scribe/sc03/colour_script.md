# S1E01 `sc03` colour script v1 (Varsha Agent, 2026-12-11)

First draft for sai to pick from, same form as [`../sc01/colour_script.md`](../sc01/colour_script.md). It follows the
bible's series lighting (gold key `#FFC27A`, blue shadow and fill `#3E5A86`, ambient `#7F93B8`; glow and bloom only
on light, fire and divine energy, never on skin) and the cards' own notes (scene 10 is a painted memory; the sky
voice is light with no figure). The layout file has the bible rig: `Sun_GoldKey` and `Sun_BlueFill`. Practicals to
add per set: river sheen (river bank), the homa fires (asylum), the oil-lamp pillars (court), the diya (V35).

The arc: **a remembered gold, a green present, a cold hall, light from above, one lamp again.** Shakuntala's story
warms as she tells it, the court takes the warmth away, and the voice from the sky gives it back.

| Beat | Shots | Time | Key | Dominant / accent | Lights (sun key, blue fill, practicals) | Note |
|---|---|---|---|---|---|---|
| 1 Painted memory | V01-V06 | 0-33 s | Tapas fire, then soft sun | Warm paper `#E9CF9A`, tapas gold `#FFB02E`; Menaka's white `#F2F0EA` | 0.6, 0.5, tapas FX 3.0 to 0 | The cards' painted-memory grade (soft Kuwahara, paper tone, vignette). Gold is the sage's fire, not the sun; it dies in V04 with his exhale. V05's seasons cross the plate as four tints. |
| 2 The bank, guarded | V07-V09 | 33-50 s | Overcast sky | Green-grey `#5E7A3E`, river blue `#5C8AA8`, dark wings `#3A3430` | 0.4, 1.0, river sheen 0.5 | Out of the memory grade. Cool and quiet: the baby is safe but alone. Tiger and lioness only as eyes in shadow (V07). |
| 3 The promise | V10-V16 | 50-97 s | Afternoon sun through trees | Asylum green, petal pink `#E8B4B8` on the path, Dushmanta's red `#B0503C` | 1.0, 0.7, homa 0.6 | The warmest daylight in the scene. V14 (he leaves) loses the sun behind a cloud; V15-V16 go to evening gold with the sacred fire. |
| 4 The boy | V17-V20 | 97-121 s | High hard sun | Dust `#C2A174`, lion gold `#C8A050`, sky `#A9C4DD` | 1.4, 0.5, none | Bright, plain, a little harsh: six years pass in a cut. V20's road is the last open sky before the city. |
| 5 The cold hall | V21-V29 | 121-180 s | Oil lamps and one shaft from the door | Dark timber `#6E4B2E`, black `#14110E`, red aisle `#8E2E22`; flames `#FFB347` | 0.3, 0.8, lamp pillars 1.0 | The sun stays outside. Faces lit by lamps only, shadows deep blue. Shakuntala's close-ups (V24-V28) each get one warm lamp on the eyes; Dushmanta's (V23, V27) stay cooler. V29: bright daylight in the doorway she walks into. |
| 6 The voice from the sky | V30-V34 | 180-219 s | Gold from the roof beams | White-gold `#FFE9A8` shafts with dust; the hall warms under them | 0.3, 0.6, lamps 1.0, sky shafts 2.5 | Light with no figure in it (9281). Bloom on the shafts only. The warmth stays on through V31-V34; V34's installation is the scene's warmest frame. |
| 7 The lamp | V35 | 219-228 s | Diya and homa fire | Back to sc01's last beat: deep blue-black `#14110E`, one gold flame `#FFB02E` | 0.0, 0.3, homa 0.6, diya 2.0 | Match cut to Vyasa's hermitage at night; it rhymes with sc01 S11-S12. |

## What to make next

- Seven colour keys, one per beat, painted over the layout stills (`layout/contact_sheet_1.png` to `_3.png`).
  Draft by Claude, sai picks.
- Light values are starting points for the EEVEE pass on a GPU; the CPU layout stills are not graded.
