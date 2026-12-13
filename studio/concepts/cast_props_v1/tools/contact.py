#!/usr/bin/env python3
"""Contact sheets, hero lineup and index pages for the cast and props concept sheets (v1).

Outputs (W = cast_props_v1/):
  W/contact/cast_contact_NN.jpg   every character's front view at one shared scale, sorted by name, 36 per page
  W/contact/props_contact_NN.jpg  every prop's main view fitted to its cell, sorted by name, 48 per page
  W/contact/heroes_lineup.jpg     principal cast side by side at one shared scale (those whose specs exist)
  W/contact/thumbs/*.jpg          small thumbnails of the built sheets for index.html
  W/INDEX.md, W/index.html        tables / gallery linking to the sheets (relative paths)

Usage: python3 tools/contact.py [--jobs 4]
"""
import argparse, html, json, math, pathlib, sys
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sheet as S  # noqa: E402
from PIL import Image  # noqa: E402

W = S.W
OUT = W / "contact"
THUMBS = OUT / "thumbs"

HEROES = ["yudhishthira", "bhima", "arjuna", "nakula", "sahadeva", "krishna", "karna", "duryodhana",
          "bhishma", "drona", "draupadi", "kunti", "gandhari"]

CAST_PPC = 1.5       # contact sheet shared scale: 230 cm = 345 px
CELL_W, CELL_H, COLS = 390, 470, 6
PROP_CELL, PCOLS = 288, 8


def char_specs():
    out = []
    for p in sorted(S.SPEC_C.glob("*.json")):
        try:
            out.append(json.loads(p.read_text()))
        except Exception as e:
            print(f"[contact] bad spec {p.name}: {e!r}", file=sys.stderr)
    out.sort(key=lambda s: (s.get("name") or s.get("tag", "")).lower())
    return out


def prop_specs():
    out = []
    for p in sorted(S.SPEC_P.glob("*.json")):
        try:
            out.append(json.loads(p.read_text()))
        except Exception as e:
            print(f"[contact] bad prop spec {p.name}: {e!r}", file=sys.stderr)
    out.sort(key=lambda s: (s.get("name") or s.get("id", "")).lower())
    return out


def _page_header(wpx, hpx, title, sub, uid):
    return (S.paper(wpx, hpx, uid) +
            S.T(50, 74, title, 44, "serif", True, S.INK) +
            S.T(wpx - 50, 62, "code-drawn · not final", 18, "sans", True, S.ACCENT, "end") +
            S.T(52, 108, sub, 19, "sans", False, S.INK_SOFT) +
            f'<line x1="40" y1="128" x2="{wpx-40}" y2="128" stroke="{S.RULE}" stroke-width="2"/>')


def cast_page(args):
    idx, npages, specs = args
    rows = math.ceil(len(specs) / COLS)
    wpx = COLS * CELL_W + 60
    hpx = 150 + rows * CELL_H + 40
    uid = f"cc{idx}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wpx}" height="{hpx}" viewBox="0 0 {wpx} {hpx}">',
           f'<rect width="{wpx}" height="{hpx}" fill="{S.PAPER}"/>',
           _page_header(wpx, hpx, f"Cast contact sheet {idx}/{npages}",
                        f"Front views at one shared scale (1 m = {CAST_PPC*100:.0f} px); figures over {S.MAX_TRUE_CM} cm "
                        f"are shrunk and marked 1:N. Dotted lines every 50 cm.", uid)]
    for i, sp in enumerate(specs):
        r, c = divmod(i, COLS)
        x0, y0 = 30 + c * CELL_W, 150 + r * CELL_H
        ground = y0 + CELL_H - 74
        h = float(sp.get("height_cm", 172))
        ppc, n = S.cast_scale(h, CAST_PPC)
        cid = f"{uid}_{i}"
        out.append(f'<rect x="{x0+4}" y="{y0+4}" width="{CELL_W-8}" height="{CELL_H-8}" rx="8" fill="#FFFFFF" '
                   f'fill-opacity="0.22" stroke="{S.RULE}" stroke-width="1"/>')
        for cm in range(50, 251, 50):
            yy = ground - cm * CAST_PPC
            if yy > y0 + 8:
                out.append(f'<line x1="{x0+10}" y1="{yy:.1f}" x2="{x0+CELL_W-10}" y2="{yy:.1f}" stroke="{S.RULE}" '
                           f'stroke-width="0.7" stroke-dasharray="2,6"/>')
                out.append(S.T(x0 + 12, yy - 3, f"{cm}", 11, "sans", False, S.INK_FAINT))
        out.append(f'<line x1="{x0+10}" y1="{ground}" x2="{x0+CELL_W-10}" y2="{ground}" stroke="{S.INK_SOFT}" stroke-width="1.2"/>')
        out.append(f'<clipPath id="cl{cid}"><rect x="{x0+4}" y="{y0+4}" width="{CELL_W-8}" height="{ground - y0 + 6}"/></clipPath>')
        out.append(f'<g clip-path="url(#cl{cid})">{S.figure_group(sp, "front", cid, x0 + CELL_W/2, ground, ppc)}</g>')
        out.append(S.T(x0 + CELL_W / 2, ground + 28, S.fit_line(sp.get("name", sp.get("tag")), CELL_W - 20, 20, "serif", True),
                       20, "serif", True, S.INK, "middle"))
        sub = f'{h:g} cm' + (f' · {S.ratio_label(n)}' if n else "") + f' · {sp.get("title","")}'
        out.append(S.T(x0 + CELL_W / 2, ground + 52, S.fit_line(sub, CELL_W - 20, 14), 14, "sans", False,
                       S.ACCENT if n else S.INK_SOFT, "middle"))
    out.append("</svg>")
    path = OUT / f"cast_contact_{idx:02d}.jpg"
    return S.rasterise("".join(out), wpx, hpx, path, quality=84, max_kb=1600, light=0.5)


def props_page(args):
    idx, npages, specs = args
    rows = math.ceil(len(specs) / PCOLS)
    wpx = PCOLS * PROP_CELL + 60
    hpx = 150 + rows * PROP_CELL + 40
    uid = f"pc{idx}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wpx}" height="{hpx}" viewBox="0 0 {wpx} {hpx}">',
           f'<rect width="{wpx}" height="{hpx}" fill="{S.PAPER}"/>',
           _page_header(wpx, hpx, f"Props contact sheet {idx}/{npages}",
                        "Main views, each fitted to its cell (not to scale; real length under the name).", uid)]
    for i, ps in enumerate(specs):
        r, c = divmod(i, PCOLS)
        x0, y0 = 30 + c * PROP_CELL, 150 + r * PROP_CELL
        out.append(S.prop_thumb(ps, x0 + 5, y0 + 5, PROP_CELL - 10, PROP_CELL - 10, f"{uid}_{i}", size=15))
    out.append("</svg>")
    path = OUT / f"props_contact_{idx:02d}.jpg"
    return S.rasterise("".join(out), wpx, hpx, path, quality=84, max_kb=1600, light=0.5)


def heroes_lineup():
    specs = []
    for t in HEROES:
        p = S.SPEC_C / f"{t}.json"
        if p.exists():
            specs.append(json.loads(p.read_text()))
    if not specs:
        return None
    ppc = 3.0
    step = 250
    wpx = 200 + step * len(specs) + 40
    hpx = 1080
    ground = 940
    uid = "hl"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wpx}" height="{hpx}" viewBox="0 0 {wpx} {hpx}">',
           f'<rect width="{wpx}" height="{hpx}" fill="{S.PAPER}"/>',
           _page_header(wpx, hpx, "Principal cast lineup", f"Front views at one shared scale (1 m = {ppc*100:.0f} px); heights from passport rig specs.", uid)]
    for cm in range(50, 301, 50):
        yy = ground - cm * ppc
        if yy < 150:
            break
        out.append(f'<line x1="150" y1="{yy}" x2="{wpx-30}" y2="{yy}" stroke="{S.RULE}" stroke-width="0.8" stroke-dasharray="3,8"/>')
    out.append(f'<line x1="60" y1="{ground}" x2="{wpx-30}" y2="{ground}" stroke="{S.INK_SOFT}" stroke-width="2"/>')
    out.append(S.ruler(120, ground, ppc, 0, top_cm=250, label=False))
    out.append(f'<clipPath id="hlclip"><rect x="140" y="136" width="{wpx-170}" height="{hpx-150}"/></clipPath>')
    for i, sp in enumerate(specs):
        cx = 200 + step * (i + 0.5)
        h = float(sp.get("height_cm", 172))
        p, n = S.cast_scale(h, ppc)
        out.append(f'<g clip-path="url(#hlclip)">{S.figure_group(sp, "front", f"{uid}_{i}", cx, ground, p)}</g>')
        out.append(S.T(cx, ground + 36, S.fit_line(sp.get("name", ""), step - 12, 22, "serif", True), 22, "serif", True, S.INK, "middle"))
        out.append(S.T(cx, ground + 62, f"{h:g} cm" + (f" ({S.ratio_label(n)})" if n else ""), 16, "sans", False, S.INK_SOFT, "middle"))
    out.append("</svg>")
    return S.rasterise("".join(out), wpx, hpx, OUT / "heroes_lineup.jpg", quality=86, max_kb=1600, light=0.6)


def make_thumb(args):
    src, dst, w = args
    try:
        im = Image.open(src)
        im.thumbnail((w, w))
        pathlib.Path(dst).parent.mkdir(parents=True, exist_ok=True)
        im.convert("RGB").save(dst, "JPEG", quality=78, optimize=True)
        return dst
    except Exception:
        return None


def write_indexes(chars, props):
    pnames = {p.get("id"): p.get("name", p.get("id")) for p in props}
    cdir, pdir = W / "sheets" / "characters", W / "sheets" / "props"
    md = ["# Cast and props concept sheets v1", "",
          "Code-drawn concept sheets, not final. Built from `specs/` by `tools/build_all.py`; contact sheets in `contact/`.", "",
          "Contact sheets: " + ", ".join(f"[{p.name}](contact/{p.name})" for p in sorted(OUT.glob("*_contact_*.jpg")))
          + (", [heroes lineup](contact/heroes_lineup.jpg)" if (OUT / "heroes_lineup.jpg").exists() else ""), "",
          f"## Characters ({len(chars)})", "", "| Character | Title | Sheet | Props |", "|---|---|---|---|"]
    for c in chars:
        tag = c.get("tag")
        sheet = f"[sheet](sheets/characters/{tag}.jpg)" if (cdir / f"{tag}.jpg").exists() else "not built"
        pl = []
        for pid in c.get("props") or []:
            nm = pnames.get(pid, pid).replace("|", "/")
            pl.append(f"[{nm}](sheets/props/{pid}.jpg)" if (pdir / f"{pid}.jpg").exists() else f"{nm} (no sheet)")
        md.append(f"| {c.get('name', tag)} | {str(c.get('title','')).replace('|','/')} | {sheet} | {', '.join(pl) or '-'} |")
    md += ["", f"## Props ({len(props)})", "", "| Prop | Type | Length | Owners | Sheet |", "|---|---|---|---|---|"]
    for p in props:
        pid = p.get("id")
        sheet = f"[sheet](sheets/props/{pid}.jpg)" if (pdir / f"{pid}.jpg").exists() else "not built"
        lm = p.get("length_m")
        md.append(f"| {str(p.get('name', pid)).replace('|','/')} | {p.get('type','')} | {f'{lm:g} m' if isinstance(lm,(int,float)) else '-'} "
                  f"| {', '.join(p.get('owners') or [])} | {sheet} |")
    (W / "INDEX.md").write_text("\n".join(md) + "\n")

    e = html.escape
    cards_c, cards_p = [], []
    for c in chars:
        tag = c.get("tag")
        if not (cdir / f"{tag}.jpg").exists():
            continue
        th = f"contact/thumbs/c_{tag}.jpg"
        img = th if (W / th).exists() else f"sheets/characters/{tag}.jpg"
        props_links = " · ".join(f'<a href="sheets/props/{e(pid)}.jpg">{e(pnames.get(pid, pid))}</a>'
                                 for pid in (c.get("props") or []) if (pdir / f"{pid}.jpg").exists())
        cards_c.append(f'<figure><a href="sheets/characters/{e(tag)}.jpg"><img loading="lazy" src="{e(img)}" alt="{e(c.get("name", tag))}"></a>'
                       f'<figcaption><b>{e(c.get("name", tag))}</b><br><span>{e(str(c.get("title","")))}</span>'
                       f'{"<br><small>" + props_links + "</small>" if props_links else ""}</figcaption></figure>')
    for p in props:
        pid = p.get("id")
        if not (pdir / f"{pid}.jpg").exists():
            continue
        th = f"contact/thumbs/p_{pid}.jpg"
        img = th if (W / th).exists() else f"sheets/props/{pid}.jpg"
        cards_p.append(f'<figure class="p"><a href="sheets/props/{e(pid)}.jpg"><img loading="lazy" src="{e(img)}" alt="{e(p.get("name", pid))}"></a>'
                       f'<figcaption><b>{e(p.get("name", pid))}</b><br><span>{e(p.get("type",""))} · {e(", ".join(p.get("owners") or []))}</span></figcaption></figure>')
    contacts = "".join(f'<a href="contact/{e(q.name)}">{e(q.stem.replace("_", " "))}</a> '
                       for q in sorted(OUT.glob("*.jpg")))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Mahabharat cast and props concept sheets v1</title>
<style>
body{{background:#F4ECDB;color:#2B2118;font-family:"DejaVu Sans",sans-serif;margin:24px}}
h1,h2{{font-family:"DejaVu Serif",serif}} a{{color:#8A3B1E}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
figure{{margin:0;background:#fffaf0;border:1px solid #C9B48A;border-radius:8px;padding:8px}}
figure img{{width:100%;height:auto;display:block;border-radius:4px}}
figcaption{{font-size:14px;margin-top:6px}} figcaption span{{color:#5E4E3C}} small{{font-size:12px}}
.note{{color:#5E4E3C}}
</style></head><body>
<h1>Mahabharat: cast and props concept sheets v1</h1>
<p class="note">Code-drawn concept sheets, not final. {len(cards_c)} characters, {len(cards_p)} props. Contact sheets: {contacts}</p>
<h2>Characters</h2><div class="grid">{"".join(cards_c)}</div>
<h2>Props</h2><div class="grid">{"".join(cards_p)}</div>
</body></html>
"""
    (W / "index.html").write_text(page)


def chunks(lst, n):
    return [lst[i:i + n] for i in range(0, len(lst), n)]


def main(jobs=4):
    OUT.mkdir(parents=True, exist_ok=True)
    for old in list(OUT.glob("cast_contact_*.jpg")) + list(OUT.glob("props_contact_*.jpg")):
        old.unlink()
    chars, props = char_specs(), prop_specs()
    cpages = chunks(chars, 36)
    ppages = chunks(props, 48)
    tasks_c = [(i + 1, len(cpages), ch) for i, ch in enumerate(cpages)]
    tasks_p = [(i + 1, len(ppages), ch) for i, ch in enumerate(ppages)]
    thumbs = []
    for c in chars:
        src = W / "sheets" / "characters" / f"{c.get('tag')}.jpg"
        if src.exists():
            thumbs.append((str(src), str(THUMBS / f"c_{c.get('tag')}.jpg"), 600))
    for p in props:
        src = W / "sheets" / "props" / f"{p.get('id')}.jpg"
        if src.exists():
            thumbs.append((str(src), str(THUMBS / f"p_{p.get('id')}.jpg"), 500))
    results = []
    with Pool(jobs) as pool:
        r1 = pool.map_async(cast_page, tasks_c)
        r2 = pool.map_async(props_page, tasks_p)
        r3 = pool.apply_async(heroes_lineup)
        r4 = pool.map_async(make_thumb, thumbs)
        results = r1.get() + r2.get() + [r3.get()]
        r4.get()
    write_indexes(chars, props)
    results = [r for r in results if r]
    for r in results:
        print("wrote", r)
    print(f"wrote {W/'INDEX.md'} and {W/'index.html'}")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    main(a.jobs)
