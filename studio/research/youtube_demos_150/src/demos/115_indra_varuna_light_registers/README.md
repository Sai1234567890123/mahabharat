Demonstrates two visual registers for the gods of S2E08 "Khandava", from the Vedic Indra/Varuna contrast in India in Pixels' Rigveda video: Indra the storm king for sc14 "Indra's Rain" (lightning on ones, white-gold rim, wind-drifted key) and Varuna the still keeper of order for sc12 "Gandiva" (teal top light with a slow caustic gobo, nothing flickers).

# 115 Indra and Varuna light registers

## Files
- `deity_light_registers.py` Blender 5.x. `--register indra` builds a blue-grey storm world, a hard white-gold rim from
  high behind, a key that drifts on twos like wind, and a sun keyed as 2-frame lightning flashes on ones at irregular
  intervals. `--register varuna` builds a teal ambient, a top spot whose light nodes multiply its strength by slowly
  moving noise (caustics; shows in Cycles), and a soft fill, with no rim and no flicker.
- `indra_staging_note.md` three staging choices for S2E08 drawn from the video's argument, checked against our canon.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b scratch\khandava_sc14.blend -P youtube-study\demos\115_indra_varuna_light_registers\deity_light_registers.py ^
  -- --register indra --target Indra_Standin --frames 1-240 --save scratch\khandava_sc14_lit.blend
%B% -b scratch\e08_sc12_gandiva_layout.blend -P youtube-study\demos\115_indra_varuna_light_registers\deity_light_registers.py ^
  -- --register varuna --target Varuna_Standin --save scratch\e08_sc12_lit.blend
```
(sc12 layout from demo 114's `gandiva_from_the_water.py`; add a 2 m stand-in named `Varuna_Standin`.) Expected: sc14
renders read cold and restless with sudden white-gold frames; sc12 reads calm and teal with light moving slowly on him.

## Not done here
Not run (no Blender here). Light node trees (the caustic gobo) render in Cycles only; in EEVEE the spot is plain.
No images from the video are used as reference (house rule); the registers come from the passports and the bible.
