Demonstrates the video's Hyperframes idea (write the graphic as HTML/CSS, render frames locally to video) for our edit-only text: the S1E01 S12 title card "THE SCRIBE" and the S05 Brahma subtitle, rendered as PNG sequences with alpha in our palette, 16:9 and 9:16.

# 143 HTML title and subtitle cards (from study 143, Claude repos round-up)

The bible keeps text out of every rendered or generated frame; titles and subtitles are added in the edit. This
makes those overlays reproducible from text, free and offline.

## Files
- `title_card.html` S12 title: "THE SCRIBE" in carved-gold serif on transparent background, slow 2 s fade and
  0.4% scale drift, a thin gold rule; Hindi line "लेखक" under it (sai to confirm the Hindi title).
- `subtitle_card.html` S05 subtitle: the English line from `sc01/dialogue_cues.md` (Ganguli 456-457), cream
  text with a soft umber shadow, lower third, kept inside the centre 9:16 band.
- `render_cards.py` Python + Playwright (Chromium) + ffmpeg. Steps the CSS animation frame by frame
  (24 fps) by pausing each CSS animation and setting its currentTime, screenshots with transparent background, then encodes
  ProRes 4444 `.mov` (alpha) for the edit and a preview `.mp4` on black. `--aspect 9x16` for the vertical cut.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild\youtube-study\demos\143_html_title_subtitle_cards
pip install playwright && python -m playwright install chromium
python render_cards.py --card title_card.html --seconds 6 --out ..\..\..\renders\cards\S12_title
python render_cards.py --card subtitle_card.html --seconds 4 --aspect 9x16 --out ..\..\..\renders\cards\S05_sub_v
```
No network after install, no paid service. ffmpeg must be on PATH.

## What the result should look like
`S12_title.mov`: 6 s, 1920x1080, transparent; the gold title fades up over 2 s and drifts very slightly larger;
lay it over the lamp flame in S12. `S05_sub_v.mov`: 1080x1920 with the subtitle in the lower third of the centre band.
