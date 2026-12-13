# L_Arena: the Hastinapura tournament ground (NB3 World 6, ARN; S1E05 "The Tournament")

Drona's measured ground (Ganguli, Adi Parva CXXXVI) on a 3.2 km Ganga-plain terrain tile, with a flat plain skirt to 30 km.
- Layout origin: centre of the field. Metres, Z up, Y north, kit fronts face -Y.
- Field: a 3:2 measured oval (324 x 216 m) of raked earth with a darker chariot track, 40 track markers, 35 archery
  targets (west half and along the track), a bunded mace-fight ring at centre, 8 weapon racks before the king.
- Stands: 52 timber bays (8 lime-plastered tiers, cloth canopies in saffron/red/white) holding 1,664 bench instances
  (about 6,600 seats); Kuru banners on alternate bays.
- North: the king's pavilion (gilded columns, gold stepped canopy and domes, lapis frieze, pearl strings).
  North-east: the screened queens' hall. South: the competitors' timber gate.
- Outside: 40 raised citizens' platforms, 312 tents in three rings, banner-lined processional ways.
- City (north, from y = 640 m): earthen rampart with lime-washed brick parapet, 25 bastions, gatehouse, terraced palace,
  1,504 houses. Ganga runs north-south about 1.25 km east. 1,227 trees (sal, kadamba, banyan).
- No bird tree (the bird test is private, per canon_check). No stone amphitheatre; timber, lime and cloth.
- Totals: 5,120 instances, 121,908 unique tris, 3.21 M instanced tris (world_index.json).
- Cameras: `wide` (high south-west establishing, 24 mm) and `hero` (eye level on the field toward the royal pavilion, 30 mm).
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_arena.py -- <out_dir> [--no-render] [--samples N]`
  (.blend saved to /mnt/project-files/megaworlds/arena/arena.blend; renders to <out_dir>/renders/).
