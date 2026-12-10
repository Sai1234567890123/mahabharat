#!/usr/bin/env python3
"""Build the copy-paste Gemini chat prompt pack (one prompt per image, in paste order).

Reads gemini_pack_data.json and writes an HTML page with a copy button per prompt.
  python world/concepts_nb3/build_gemini_pack.py [OUT.html]
Only our own references are listed (sai's concept paintings, our renders and sheets). No third-party frames.
"""
import html, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / "gemini_pack_data.json").read_text(encoding="utf-8"))
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "gemini_pack.html"

STYLE = ("Finished studio concept art for a major animated epic series, matte-painting quality. Painted as a single "
         "edge-to-edge image: no border, no frame, no vignette, no paper edge, no white margin. Composition built like a film frame: "
         "one clear focal point placed on a third, a strong foreground silhouette, a mid ground with clear value steps, and far layers "
         "dissolving into atmospheric haze. Virtual 35mm anamorphic lens, atmospheric perspective, soft god rays through dust and mist. "
         "Light: a low warm key (#FFC27A) from one side with rim light on edges, cool blue shadow fill (#3E5A86), shadows lean blue, never flat. "
         "Painterly finish: visible but controlled brushwork, layered glazes, crisp silhouettes, soft interiors. Colour: warm earth and deep greens, "
         "cream marble (#EFE6D2), gold leaf (#D9A532) on the highlights only, saffron (#E8871E) accents. Ancient India. 16:9 landscape.")
RULES = ("Original design. No text, letters, logos, watermarks, signatures or captions. No real people or actor likeness. No gore. "
         "No border, frame, vignette or margin. No Western fantasy castles, no Mughal minarets, no glass, no electric lights, no concrete. "
         "No flat cartoon, no cel shading, no vector look, no plastic 3D look, no HDR glow, no lens flare, no oversaturated neon.")

ORDER = [("W1", "Establishing wide (the locked look)"), ("W2", "Numbered plan (for the level layout)"),
         ("W3", "Eye-level mid"), ("W4", "Hero detail"), ("W5", "Interior or second location"),
         ("W6", "Lighting variant (paste W1 as an attachment first)"), ("W7", "Kit sheet (for 3D modelling)"),
         ("W8", "Far background plate (matte, no foreground)")]


def prompt_for(w, code):
    if code == "W1":
        return w["w1"]
    if code == "W2":
        return ("Top-down painted production map of this location, as a painting and not a diagram. Number each zone with a clean "
                f"numeral inside a white circle and a short label: {w['zones']}. Keep the same palette and light.")
    if code == "W3":
        return w["w3"]
    if code == "W4":
        return w["w4"]
    if code == "W5":
        return w["w5"]
    if code == "W6":
        return ("Keep the composition, every building, object and figure of the attached image exactly. Change only the light and sky to: "
                f"{w['light']}. Same palette rules as before.")
    if code == "W7":
        return ("A production kit sheet for 3D modellers on a plain warm-grey background (#B9B4AA). Show each piece whole in a neat grid, "
                "three-quarter view from slightly above, same light from the upper left, and a small human silhouette 1.8 m tall beside "
                f"each piece for scale. Pieces: {w['kit']}. Small numbered labels only, no other text.")
    if code == "W8":
        return (f"The far painted background only, as a matte plate behind a 3D set: {w['sky']}, the far landscape in haze, no foreground, "
                "no trees, huts or altar in the front half. Soft painted brushwork. No figures.")
    raise KeyError(code)


def card(w, code, label):
    text = f"{STYLE}\n\n{prompt_for(w, code)}\n\n{RULES}"
    attach = ""
    if code in ("W2", "W3", "W4", "W5", "W7", "W8"):
        attach = "Attach: W1 of this world (if you have it) and the reference images listed at the top of the section."
    if code == "W6":
        attach = "Attach: the W1 image you chose for this world first, then paste this prompt."
    return (f'<article class="card"><header><b>{code}</b> <span>{html.escape(label)}</span></header>'
            f'<p class="att">{html.escape(attach)}</p>'
            f'<pre id="p-{w["id"]}-{code}">{html.escape(text)}</pre>'
            f'<button onclick="copy(\'p-{w["id"]}-{code}\', this)">Copy prompt</button></article>')


def section(w):
    refs = "".join(f"<li>{html.escape(r)}</li>" for r in w["refs"])
    cards = "".join(card(w, c, l) for c, l in ORDER)
    return (f'<section id="{w["id"]}"><h2>{html.escape(w["id"])}. {html.escape(w["name"])} '
            f'<small>{html.escape(w["ep"])}</small></h2>'
            f'<div class="refs"><b>Attach these of our own images:</b><ul>{refs}</ul></div>{cards}</section>')


nav = "".join(f'<a href="#{w["id"]}">{html.escape(w["id"])}</a>' for w in D["worlds"])
body = "".join(section(w) for w in D["worlds"])
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mahabharat world concept prompts for Gemini chat</title>
<meta name="claude:search" content="Copy-paste prompt pack for generating all Mahabharat world concept art in the Gemini chat with Nano Banana 3. One prompt per image, with the full-bleed style lock, numbered plans, kit sheets and far-background plates, and the list of our own reference images to attach for each world.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F8F5EE,#15130F);--card:light-dark(#fff,#1E1B16);--ink:light-dark(#1D1A16,#EEE8DC);--mute:light-dark(#6B6356,#A79F90);--line:light-dark(#E4DCCB,#3A342A);--gold:#B8841C}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}}
main{{max-width:980px;margin:auto;padding:28px 16px 80px}}
h1{{font:400 34px/1.1 Georgia,serif;margin:0 0 10px}} h2{{font:400 26px Georgia,serif;margin:44px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}}
h2 small{{font:14px system-ui;color:var(--mute);margin-left:8px}}
.lede{{color:var(--mute);max-width:72ch}}
nav{{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0}} nav a{{color:var(--gold);text-decoration:none;border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:14px}}
.lock{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}
.refs{{background:var(--card);border-radius:10px;padding:10px 14px;font-size:14px}} .refs ul{{margin:6px 0 0;padding-left:20px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:12px 0}}
.card header span{{color:var(--mute)}} .att{{margin:4px 0 8px;font-size:13px;color:var(--mute)}}
pre{{white-space:pre-wrap;word-break:break-word;font:13.5px/1.5 ui-monospace,Consolas,monospace;margin:0 0 10px;background:light-dark(#F3EEE2,#110F0C);padding:10px;border-radius:8px}}
button{{font:14px system-ui;min-height:40px;padding:0 14px;border-radius:8px;border:1px solid var(--gold);background:transparent;color:var(--ink);cursor:pointer}}
button.ok{{background:var(--gold);color:#fff}}
</style></head><body><main>
<h1>Mahabharat world concept prompts, for Gemini chat</h1>
<p class="lede">Paste each prompt into Gemini chat with Nano Banana 3 (free with your Gemini Pro), one prompt per image. For each world, do W1 first, keep the best one, then attach it for W2 to W8. Only attach our own images: sai's concept paintings and our renders and sheets. Never attach film or TV frames.</p>
<div class="lock"><b>Style lock</b> is already inside every prompt, so you only paste one block per image. Ask for 4 variations on W1 of each world, keep the best.</div>
<nav>{nav}</nav>
{body}
</main>
<script>
function copy(id, btn){{
  const t=document.getElementById(id).textContent;
  const done=()=>{{btn.textContent='Copied';btn.classList.add('ok');setTimeout(()=>{{btn.textContent='Copy prompt';btn.classList.remove('ok')}},1500)}};
  if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(t).then(done).catch(()=>{{sel(id);}})}} else sel(id);
}}
function sel(id){{const r=document.createRange();r.selectNodeContents(document.getElementById(id));const s=getSelection();s.removeAllRanges();s.addRange(r);}}
</script></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print(f"{OUT}: {len(D['worlds'])} worlds, {len(D['worlds']) * len(ORDER)} prompts, {len(page) // 1024} KB")
