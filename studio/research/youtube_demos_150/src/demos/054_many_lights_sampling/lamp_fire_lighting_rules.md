# Lamp and fire lighting rules (from study 054)

1. Keep the Cycles light tree on for any shot with more than a handful of lights (diyas, torches, embers).
2. Fewer, bigger emitters beat many tiny ones: one emissive kunda plane plus 3 to 5 key embers, not 60.
3. Fix noise in this order: light setup, light tree, light-path clamps, then samples. Never start with samples.
4. Flickering fire: animate light strength on twos (bible: 2D FX on twos) so frame-to-frame noise is not
   mistaken for flicker; check a held shot (S11, S12) for crawling speckle before paper grain goes on.
5. Albedo of repainted gold and white cloth stays below about 0.9 (energy conservation) so they never glow
   without a light.
6. Unreal plates (Kurukshetra camp at night): test the engine's many-light path before placing lights by hand;
   on the GTX 1650 expect software paths only.
