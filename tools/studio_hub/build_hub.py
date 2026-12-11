#!/usr/bin/env python3
"""Build the Master Production Control Dashboard: one self-contained HTML file, no network, no dependencies.

    python3 tools/studio_hub/build_hub.py                 # writes tools/studio_hub/dashboard.html
    python3 tools/studio_hub/build_hub.py --out /tmp/x.html
    python3 tools/studio_hub/build_hub.py --check         # exit 1 if the committed dashboard.html is stale
    python3 tools/studio_hub/build_hub.py --no-git        # omit the git stamp

The data comes from hub_data.collect(repo) (read-only). The output is deterministic: the same inputs give the same
bytes. The only commit-dependent text is the git stamp (last commit hash + date) between the <!--git--> markers;
--check ignores that block, so committing the dashboard does not make it stale by itself.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hub_data  # noqa: E402

DEFAULT_OUT = HERE / "dashboard.html"
GIT_RE = re.compile(r"<!--git-->.*?<!--/git-->", re.S)


def git_stamp(repo: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%H %cI"], capture_output=True,
                             text=True, timeout=10, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    if not re.fullmatch(r"[0-9a-f]{40} \S+", out):
        return ""
    h, d = out.split(" ", 1)
    return f"commit {h[:10]} · {d}"


def embed_json(data: dict) -> str:
    s = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    # keep the JSON inert inside <script>
    return s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


TABS = [("overview", "Overview"), ("story", "Story &amp; episodes"), ("teaser", "Teaser shots"), ("moves", "Move capture"),
        ("concepts", "Concept rebuild"), ("assets", "Cloud assets"), ("blockers", "Blockers &amp; hardware"), ("qa", "QA"),
        ("sources", "Sources")]


def nav_html() -> str:
    """WAI-ARIA tabs: a tablist with roving tabindex; each panel is labelled by its tab. Deep link: #<tab>."""
    tabs = "\n".join(
        f'  <button type="button" role="tab" id="tabbtn-{k}" data-tab="{k}" aria-controls="tab-{k}" '
        f'aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"{" class=\"on\"" if i == 0 else ""}>{label}</button>'
        for i, (k, label) in enumerate(TABS))
    panels = "\n".join(
        f'  <section id="tab-{k}" class="tab{" on" if i == 0 else ""}" role="tabpanel" aria-labelledby="tabbtn-{k}" tabindex="0"></section>'
        for i, (k, _) in enumerate(TABS))
    return (f'<nav class="side" aria-label="Sections">\n<div role="tablist" aria-orientation="vertical" aria-label="Dashboard sections" class="tablist">\n{tabs}\n</div>\n</nav>\n'
            f'<main id="main" tabindex="-1">\n{panels}\n</main>')


PACKED_TABLES = ("qa", "assets")  # sections whose {columns, rows} tables are big enough to need packing


def pack_table(t: dict) -> dict:
    """A copy of a {columns, rows} table with repeated string columns moved to a lookup list.

    A column whose values are all strings, with fewer distinct values than half the rows, is stored as indexes
    into dict[i] (sorted, so the build stays deterministic); other columns stay as they are (dict[i] is null).
    The page's unpackTable() restores the original rows before anything reads them. This keeps the dashboard under
    the 3 MB test limit without dropping a single QA check or asset row.
    """
    cols, rows = t.get("columns") or [], t.get("rows") or []
    if not rows:
        return t
    lookup, maps = [], []
    for i in range(len(cols)):
        vals = [r[i] for r in rows]
        uniq = sorted(set(vals)) if all(isinstance(v, str) for v in vals) else []
        if uniq and len(uniq) < len(vals) / 2:
            lookup.append(uniq)
            maps.append({v: k for k, v in enumerate(uniq)})
        else:
            lookup.append(None)
            maps.append(None)
    packed = [[maps[i][v] if maps[i] is not None else v for i, v in enumerate(r)] for r in rows]
    return dict(t, rows=packed, dict=lookup)


def pack(data: dict) -> dict:
    out = dict(data)
    for k in PACKED_TABLES:
        if isinstance(out.get(k), dict) and "columns" in out[k] and "rows" in out[k]:
            out[k] = pack_table(out[k])
    return out


def render(data: dict, stamp: str = "") -> str:
    payload = embed_json(pack(data))
    fp = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    git = f"<!--git--><span class=\"stamp\">{html.escape(stamp)}</span><!--/git-->" if stamp else "<!--git--><!--/git-->"
    return (TEMPLATE.replace("%%NAV%%", nav_html()).replace("%%CSS%%", CSS).replace("%%JS%%", JS).replace("%%GIT%%", git)
            .replace("%%FP%%", fp).replace("%%DATA%%", payload))


def build(repo: Path, use_git: bool = True) -> str:
    repo = Path(repo).resolve()
    return render(hub_data.collect(repo), git_stamp(repo) if use_git else "")


def normalise(text: str) -> str:
    return GIT_RE.sub("<!--git--><!--/git-->", text)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=str(HERE.parents[1]), help="repo root (default: this checkout)")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output HTML path")
    ap.add_argument("--check", action="store_true", help="exit 1 if regenerating would change --out")
    ap.add_argument("--no-git", action="store_true", help="leave out the git commit stamp")
    a = ap.parse_args(argv)
    out = Path(a.out)
    text = build(Path(a.repo), use_git=not a.no_git)
    if a.check:
        old = out.read_text(encoding="utf-8") if out.exists() else ""
        if normalise(old) != normalise(text):
            print(f"STALE: {out} differs from a fresh build; run build_hub.py and commit it", file=sys.stderr)
            return 1
        print(f"ok: {out} is up to date")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out} ({len(text.encode('utf-8')) / 1024:.0f} KB)")
    return 0


# ------------------------------------------------------------------------------------------------ template

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>Mahabharat · Master Production Control</title>
<style>%%CSS%%</style>
</head>
<body>
<a class="skip" href="#main" data-skip="1">Skip to content</a>
<header class="top">
  <div class="brand"><strong>Mahabharat</strong> · Master Production Control</div>
  <div class="meta">%%GIT%%<span class="stamp" title="sha256 of the embedded data">data %%FP%%</span></div>
</header>
<div class="layout">
%%NAV%%
</div>
<noscript><p class="note">This dashboard needs JavaScript to draw its tables. The data is embedded below as JSON.</p></noscript>
<script type="application/json" id="hub-data">%%DATA%%</script>
<script>%%JS%%</script>
</body>
</html>
"""

CSS = r"""
:root{--bg:#f7f7f5;--panel:#fff;--ink:#1c1d21;--muted:#5b5f6a;--line:#dcdde1;--accent:#8a4b08;--accent-bg:#fbefdf;
--ok:#1d6b35;--ok-bg:#ddf2e3;--warn:#7a5200;--warn-bg:#fdf0cc;--bad:#a0271d;--bad-bg:#fbe0dc;--info:#1f4f8a;--info-bg:#e1ecfa;
--neutral-bg:#eceef1;--bar:#c77a1a;--bar2:#3b6fb0;--hl:#fff4c2}
@media (prefers-color-scheme:dark){:root{--bg:#141518;--panel:#1d1f23;--ink:#e9e9ec;--muted:#a6aab4;--line:#34373e;
--accent:#f0b462;--accent-bg:#3a2a14;--ok:#8fe0a6;--ok-bg:#163522;--warn:#f3cf6b;--warn-bg:#3a2f0e;--bad:#ff9d92;--bad-bg:#45201c;
--info:#9cc3ff;--info-bg:#18304f;--neutral-bg:#2a2d33;--bar:#e09a3c;--bar2:#6b9be0;--hl:#4a4215}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 18px;border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0;z-index:5}
.brand{font-size:16px}.brand strong{color:var(--accent)}
.meta{display:flex;gap:10px;flex-wrap:wrap}.stamp{font:12px ui-monospace,Menlo,Consolas,monospace;color:var(--muted)}
.layout{display:flex;min-height:calc(100vh - 46px)}
.side{width:200px;flex:none;padding:12px 8px;border-right:1px solid var(--line);background:var(--panel);display:flex;flex-direction:column;gap:2px;position:sticky;top:46px;align-self:flex-start;height:calc(100vh - 46px)}
.side button{all:unset;cursor:pointer;padding:8px 12px;border-radius:6px;color:var(--ink)}
.side button:hover{background:var(--neutral-bg)}.side button.on{background:var(--accent-bg);color:var(--accent);font-weight:600}
.side button:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:2px solid var(--info);outline-offset:2px}
main{flex:1;min-width:0;padding:18px 22px 60px}
.tab{display:none}.tab.on{display:block}
h2{margin:0 0 4px;font-size:20px}h3{margin:22px 0 8px;font-size:15px}
.sub{color:var(--muted);margin:0 0 14px}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin:10px 0 18px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.tile .k{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}
.tile .v{font-size:24px;font-weight:650;margin:2px 0}.tile .s{color:var(--muted);font-size:12px}
.tile button.lnk{all:unset;cursor:pointer;color:var(--info);font-size:12px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:10px 0}
.bar{height:10px;background:var(--neutral-bg);border-radius:5px;overflow:hidden;display:flex}
.bar i{display:block;height:100%;background:var(--bar)}.bar i.b2{background:var(--bar2)}.bar i.ok{background:var(--ok)}
.bar.big{height:18px;border-radius:9px}
.chip{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;line-height:18px;background:var(--neutral-bg);color:var(--ink);white-space:nowrap;margin:1px 2px 1px 0}
.chip.ok{background:var(--ok-bg);color:var(--ok)}.chip.warn{background:var(--warn-bg);color:var(--warn)}
.chip.bad{background:var(--bad-bg);color:var(--bad)}.chip.info{background:var(--info-bg);color:var(--info)}.chip.acc{background:var(--accent-bg);color:var(--accent)}
.tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:6px 0}
.tools input[type=search]{flex:1;min-width:200px;max-width:380px;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
.tools select{padding:5px 6px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);max-width:220px}
.tools .count{color:var(--muted);font-size:12px}
.tw{overflow:auto;border:1px solid var(--line);border-radius:8px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:6px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{position:sticky;top:0;background:var(--panel);font-weight:600;white-space:nowrap;z-index:1}
th button{all:unset;cursor:pointer}th button::after{content:" \2195";color:var(--muted);font-size:11px}
th[aria-sort=ascending] button::after{content:" \2191";color:var(--ink)}th[aria-sort=descending] button::after{content:" \2193";color:var(--ink)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tbody tr:hover{background:var(--neutral-bg)}tr.sel{background:var(--accent-bg)!important}
tr.clk{cursor:pointer}
.pager{display:flex;gap:6px;align-items:center;margin:6px 0;color:var(--muted);font-size:12px}
.pager button,.btn{padding:3px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);cursor:pointer}
.pager button[disabled]{opacity:.45;cursor:default}
.lanes{display:grid;grid-template-columns:repeat(3,minmax(240px,1fr));gap:12px;align-items:start}
.lane{background:var(--neutral-bg);border-radius:8px;padding:8px}
.lane h3{margin:4px 4px 8px;display:flex;justify-content:space-between;gap:6px}
.card{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:6px;padding:8px 10px;margin:0 0 8px}
.card.ready{border-left-color:var(--ok)}.card.blocked{border-left-color:var(--bad)}.card.done{opacity:.7;border-left-color:var(--muted)}
.card.flash{background:var(--hl)}
.card .t{font-weight:600}.card .w{color:var(--muted);font-size:12px;margin:3px 0}
.card a{color:var(--info)}
.detail{white-space:pre-wrap}
.strip{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 6px}
.strip .ep{all:unset;cursor:pointer;width:44px;height:40px;border-radius:6px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:12px;background:var(--neutral-bg);color:var(--ink);border:1px solid var(--line)}
.strip .ep b{font-size:13px}.strip .ep span{font-size:11px;opacity:.85}
.strip .ep.ok{background:var(--ok-bg);color:var(--ok)}.strip .ep.info{background:var(--info-bg);color:var(--info)}.strip .ep.warn{background:var(--warn-bg);color:var(--warn)}
.strip .ep:focus-visible{outline:2px solid var(--info);outline-offset:2px}
.muted{color:var(--muted)}.small{font-size:12px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}
.note{background:var(--warn-bg);color:var(--warn);border-radius:8px;padding:10px 12px;margin:10px 0}
.kv{display:grid;grid-template-columns:max-content 1fr;gap:4px 12px}
code{font:12px ui-monospace,Menlo,Consolas,monospace;background:var(--neutral-bg);padding:0 4px;border-radius:4px}
.tablist{display:flex;flex-direction:column;gap:2px}
.skip{position:absolute;left:-9999px;top:0;z-index:20;background:var(--panel);color:var(--info);padding:8px 12px;border-radius:0 0 6px 0}
.skip:focus{left:0}
.tab:focus-visible,tr[tabindex]:focus-visible,[tabindex]:focus-visible,.side button[role=tab]:focus-visible{outline:2px solid var(--info);outline-offset:2px}
tbody th{position:static;font-weight:400;white-space:normal;background:none;z-index:auto}
.bar i.warn{background:var(--warn)}.bar i.bad{background:var(--bad)}.bar i.skip{background:var(--muted)}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin:6px 0 14px}
.shot{background:var(--panel);border:1px solid var(--line);border-top:4px solid var(--line);border-radius:8px;padding:9px 11px;font-size:13px}
.shot.ready{border-top-color:var(--ok)}.shot.blocked{border-top-color:var(--bad)}.shot.done{border-top-color:var(--muted)}
.shot .h{display:flex;justify-content:space-between;align-items:baseline;gap:6px}.shot .h b{font-size:16px}
.shot ul{margin:4px 0 0;padding-left:18px}.shot li.bk{color:var(--bad)}.shot li.wt{color:var(--warn)}
.shot.flash{background:var(--hl)}
tbody tr.flash{background:var(--hl)}
.toggles{display:inline-flex;flex-wrap:wrap;gap:4px}
.toggles button{padding:3px 10px;border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--ink);cursor:pointer;font-size:12px}
.toggles button[aria-pressed=true]{background:var(--accent-bg);color:var(--accent);border-color:var(--accent);font-weight:600}
.suite{display:grid;grid-template-columns:minmax(150px,260px) 1fr minmax(170px,auto);gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line)}
.suite:last-child{border-bottom:0}
pre.patch{white-space:pre-wrap;word-break:break-word;max-height:420px;overflow:auto;background:var(--neutral-bg);border-radius:6px;padding:10px;font:12px/1.45 ui-monospace,Menlo,Consolas,monospace;margin:6px 0 0}
.tl{width:100%;height:auto;display:block}
.tl text{fill:var(--ink);font:11px system-ui,sans-serif}.tl text.m{fill:var(--muted)}
.tl .band{fill:var(--neutral-bg)}.tl .band.alt{fill:var(--panel)}.tl .band.used{stroke:var(--accent);stroke-width:1}
.tl .it rect{stroke-width:1.2;rx:4}
.tl .it.ok rect{fill:var(--ok-bg);stroke:var(--ok)}.tl .it.info rect{fill:var(--info-bg);stroke:var(--info)}
.tl .it.warn rect{fill:var(--warn-bg);stroke:var(--warn)}.tl .it.none rect{fill:var(--panel);stroke:var(--muted)}
.tl .it{cursor:pointer}.tl .it:focus{outline:none}.tl .it:focus rect,.tl .it:hover rect{stroke:var(--accent);stroke-width:2.5}
.tlwrap{overflow-x:auto}
@media (max-width:900px){.tablist{flex-direction:row;flex-wrap:wrap}.layout{display:block}.side{position:static;width:auto;height:auto;flex-direction:row;flex-wrap:wrap;border-right:0;border-bottom:1px solid var(--line)}.lanes{grid-template-columns:1fr}}
"""

JS = r"""
"use strict";
const D = JSON.parse(document.getElementById("hub-data").textContent);
// build_hub.pack_table() stores repeated strings of big tables once; put the rows back as they were
function unpackTable(t) { if (!t || !t.dict) return; const d = t.dict; t.rows = t.rows.map(r => r.map((v, i) => d[i] ? d[i][v] : v)); delete t.dict; }
unpackTable(D.qa); unpackTable(D.assets);
const $ = (s, r) => (r || document).querySelector(s);
const fmt = n => (typeof n === "number" ? n.toLocaleString("en-US") : n);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
function el(tag, attrs, html) { const e = document.createElement(tag); if (attrs) for (const k in attrs) e.setAttribute(k, attrs[k]); if (html != null) e.innerHTML = html; return e; }
function chip(text, cls) { return `<span class="chip ${cls || ""}">${esc(text)}</span>`; }
function yes(b) { return b ? chip("yes", "ok") : chip("no", ""); }
function bar(parts, big) { return `<div class="bar${big ? " big" : ""}" role="img" aria-label="${esc(parts.map(p => p.label || "").join(", "))}">` + parts.map(p => `<i class="${p.cls || ""}" style="width:${Math.max(0, Math.min(100, p.pct)).toFixed(2)}%"></i>`).join("") + "</div>"; }
function pct(a, b) { return b ? (100 * a / b) : 0; }
function tile(k, v, s, go) { return `<div class="tile"><div class="k">${esc(k)}</div><div class="v">${v}</div><div class="s">${s || ""}</div>${go ? `<button class="lnk" data-go="${go}">open &rarr;</button>` : ""}</div>`; }
const STATE_CLS = {"finished (concept)": "ok", "canon locked": "info", "in progress": "warn", "planned": "", "done": "ok", "ready": "ok", "blocked": "bad", "wip": "warn", "todo": "", "pass": "ok", "fail": "bad", "warn": "warn", "skip": ""};

/* ---------- generic table: filter + sort + select filters + paging ---------- */
function table(host, cfg) {
  // cfg: {columns:[{key,label,num,render,sortVal,filter}], rows:[objects], pageSize, selects:[key], onRow, initialSort, rowClass}
  const wrap = el("div");
  const tools = el("div", {class: "tools"});
  const q = el("input", {type: "search", placeholder: "Filter…", "aria-label": "Filter rows"});
  tools.appendChild(q);
  const selects = {};
  (cfg.selects || []).forEach(k => {
    const col = cfg.columns.find(c => c.key === k);
    const vals = [...new Set(cfg.rows.map(r => String(r[k] == null ? "" : r[k])))].sort((a, b) => a.localeCompare(b, "en", {numeric: true}));
    const s = el("select", {"aria-label": "Filter by " + (col ? col.label : k)});
    s.innerHTML = `<option value="">${esc(col ? col.label : k)}: all</option>` + vals.map(v => `<option value="${esc(v)}">${esc(v || "(blank)")}</option>`).join("");
    if (cfg.defaults && cfg.defaults[k] != null) s.value = cfg.defaults[k];
    selects[k] = s; tools.appendChild(s);
  });
  const count = el("span", {class: "count"});
  tools.appendChild(count);
  const tw = el("div", {class: "tw"});
  const t = el("table", cfg.label ? {"aria-label": cfg.label} : null);
  const thead = el("thead"), tbody = el("tbody");
  const hr = el("tr");
  let sortKey = cfg.initialSort ? cfg.initialSort[0] : null, sortDir = cfg.initialSort ? cfg.initialSort[1] : 1;
  cfg.columns.forEach(c => {
    const th = el("th", {scope: "col", class: c.num ? "n" : ""});
    const b = el("button", {type: "button"}, esc(c.label));
    b.addEventListener("click", () => { if (sortKey === c.key) sortDir = -sortDir; else { sortKey = c.key; sortDir = c.num ? -1 : 1; } page = 0; draw(); });
    th.appendChild(b); th.dataset.key = c.key; hr.appendChild(th);
  });
  thead.appendChild(hr); t.appendChild(thead); t.appendChild(tbody); tw.appendChild(t);
  const pager = el("div", {class: "pager"});
  wrap.appendChild(tools); wrap.appendChild(tw); wrap.appendChild(pager);
  host.appendChild(wrap);
  const size = cfg.pageSize || 1e9;
  let page = 0;
  const text = cfg.rows.map(r => cfg.columns.map(c => String(r[c.key] == null ? "" : r[c.key])).join(" \u0001 ").toLowerCase());
  function draw() {
    const terms = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let idx = [];
    for (let i = 0; i < cfg.rows.length; i++) {
      const r = cfg.rows[i];
      let ok = terms.every(tm => text[i].includes(tm));
      for (const k in selects) if (ok && selects[k].value !== "" && String(r[k] == null ? "" : r[k]) !== selects[k].value) ok = false;
      if (ok && cfg.filter && !cfg.filter(r)) ok = false;
      if (ok) idx.push(i);
    }
    if (sortKey) {
      const c = cfg.columns.find(x => x.key === sortKey);
      const val = r => (c && c.sortVal) ? c.sortVal(r) : r[sortKey];
      idx.sort((a, b) => { const x = val(cfg.rows[a]), y = val(cfg.rows[b]);
        const cmp = (typeof x === "number" && typeof y === "number") ? x - y : String(x == null ? "" : x).localeCompare(String(y == null ? "" : y), "en", {numeric: true});
        return cmp * sortDir || a - b; });
    }
    [...hr.children].forEach(th => th.setAttribute("aria-sort", th.dataset.key === sortKey ? (sortDir > 0 ? "ascending" : "descending") : "none"));
    const pages = Math.max(1, Math.ceil(idx.length / size));
    if (page >= pages) page = pages - 1;
    const slice = idx.slice(page * size, page * size + size);
    tbody.innerHTML = slice.map(i => { const r = cfg.rows[i];
      return `<tr data-i="${i}"${cfg.onRow ? ' tabindex="0"' : ""} class="${cfg.onRow ? "clk " : ""}${cfg.rowClass ? cfg.rowClass(r) : ""}">` + cfg.columns.map((c, ci) => { const tag = ci === 0 ? 'th scope="row"' : "td", end = ci === 0 ? "th" : "td";
        return `<${tag} class="${c.num ? "n" : ""}">${c.render ? c.render(r) : esc(r[c.key])}</${end}>`; }).join("") + "</tr>"; }).join("")
      || `<tr><td colspan="${cfg.columns.length}" class="muted">No rows match.</td></tr>`;
    count.textContent = `${fmt(idx.length)} of ${fmt(cfg.rows.length)} rows`;
    if (idx.length > size) {
      pager.innerHTML = `<button type="button" data-p="-1" ${page === 0 ? "disabled" : ""}>Prev</button><span>page ${page + 1} / ${pages}</span><button type="button" data-p="1" ${page >= pages - 1 ? "disabled" : ""}>Next</button>`;
    } else pager.innerHTML = "";
  }
  pager.addEventListener("click", e => { const b = e.target.closest("button[data-p]"); if (b) { page += +b.dataset.p; draw(); } });
  if (cfg.onRow) tbody.addEventListener("click", e => { const tr = e.target.closest("tr[data-i]"); if (!tr) return;
    tbody.querySelectorAll("tr.sel").forEach(x => x.classList.remove("sel")); tr.classList.add("sel"); cfg.onRow(cfg.rows[+tr.dataset.i]); });
  if (cfg.onRow) tbody.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.matches("tr[data-i]")) { e.preventDefault(); e.target.click(); } });
  q.addEventListener("input", () => { page = 0; draw(); });
  Object.values(selects).forEach(s => s.addEventListener("change", () => { page = 0; draw(); }));
  draw();
  return {draw, q, selects};
}

/* ---------- derived numbers ---------- */
const S = D.story, C = D.concepts, A = D.assets, B = D.blockers, Q = D.qa;
const eps = S.episodes.filter(e => e.kind === "episode");
const ms = A.megascans, msRep = ms.reported || {};
const msDocNum = (() => { const m = /([\d,]+)\s+assets/.exec(ms.doc_done || ""); return m ? +m[1].replace(/,/g, "") : 0; })();

function strip() {
  return `<div class="strip" role="list">` + S.episodes.map(e => `<button type="button" role="listitem" class="ep ${esc((STATE_CLS[e.state] || "none"))}" data-ep="${esc(e.key)}" title="${esc(e.code + " " + e.title + " · " + e.state + (e.shots ? " · " + e.shots + " shots" : ""))}"><b>${esc(e.code === "Teaser" ? "T" : e.code === "Pilot" ? "P" : "E" + e.ep)}</b><span>${e.shots ? e.shots : ""}</span></button>`).join("") +
    `</div><div class="small muted">${["finished (concept)", "canon locked", "in progress", "planned"].map(s => chip(s, STATE_CLS[s])).join("")} · number = shots in shots.json</div>`;
}
document.addEventListener("keydown", e => { const g = e.target.closest && e.target.closest(".tl [data-ep]"); if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); g.dispatchEvent(new MouseEvent("click", {bubbles: true})); } });
document.addEventListener("click", e => { const b = e.target.closest("[data-ep]"); if (!b) return; show("story");
  const tr = [...document.querySelectorAll("#st-eps tbody tr[data-i]")].find(r => r.cells[0] && r.cells[0].textContent === (S.episodes.find(x => x.key === b.dataset.ep) || {}).code);
  if (tr) { tr.click(); if (tr.scrollIntoView) tr.scrollIntoView({block: "center"}); } });

/* ---------- overview ---------- */
function overview() {
  const h = $("#tab-overview");
  const gatesOpen = B.gates.filter(g => !g.done);
  h.innerHTML = `<h2>Overview</h2><p class="sub">Everything below is read from repo files at build time. Figures marked <em>reported</em> come from <code>tools/studio_hub/data/progress_snapshot.json</code>, not from the repo.</p>
  <div class="tiles">
   ${tile("Episodes planned", fmt(S.totals.planned_episodes), `${S.totals.seasons} seasons · ${S.totals.episode_folders} with a folder, plus Pilot + Teaser`, "story")}
   ${tile("Shots in shots.json", fmt(S.totals.shots), S.episodes.filter(e => e.shots).map(e => `${esc(e.code)} ${e.shots}`).join(" · "), "story")}
   ${tile("Parvas in the series", `${S.totals.parvas_with_episodes}/${S.totals.parvas}`, `${fmt(S.totals.chapters)} chapters in the database`, "story")}
   ${tile("Concept rebuild", `${C.done}/${fmt(C.total)}`, bar([{pct: pct(C.done, C.total), label: "done"}]) + `<div style="margin-top:4px">CON ${C.done_con}/${C.con} · REF ${C.done_ref}/${C.ref}</div>`, "concepts")}
   ${tile("Asset register", fmt(A.total_rows), `${fmt(A.total_assets)} assets counting pack files`, "assets")}
   ${tile("Megascans", msRep.done ? `${fmt(msRep.done)}/${fmt(ms.picks)}` : `${fmt(msDocNum)}/${fmt(ms.picks)}`, (msRep.done ? `<em>reported</em> through batch ${msRep.through_batch}; repo docs say ${fmt(msDocNum)}` : "from docs/STATUS.md") + bar([{pct: pct(msDocNum, ms.picks), label: "documented", cls: "b2"}, {pct: pct(Math.max(0, (msRep.done || 0) - msDocNum), ms.picks), label: "reported"}]), "assets")}
   ${tile("CC-BY credits missing", fmt(A.ccby_missing), `${fmt(A.ccby_rows)} CC-BY rows checked against CREDITS.md`, "assets")}
   ${tile("Open tasks", fmt(B.open), `${B.blocked} blocked · ${gatesOpen.length} gates waiting on sai`, "blockers")}
   ${tile("QA", Q.present ? `${fmt(Q.fail)} fail` : "not run", Q.present ? `${fmt(Q.passed)} pass · ${fmt(Q.warn)} warn · ${Q.suites.length} suites` : "qa_results.json not found", "qa")}
   ${T.present ? tile("Teaser shots blocked", `${T.totals.blocked}/${T.totals.shots}`, `${T.totals.ready} ready to render · ${T.totals.waiting_moves} wait on a filmed move`, "teaser") : ""}
   ${(T.moves || []).length ? tile("Moves captured", `${T.totals.moves_captured}/${T.totals.moves}`, `ChArUco checklist ${(T.checklist || {}).ticked || 0}/${(T.checklist || {}).boxes || 0} ticked`, "moves") : ""}
  </div>
  <div class="panel"><h3 style="margin-top:0">Series at a glance</h3>${strip()}</div>
  <div class="panel"><h3 style="margin-top:0">Parva &rarr; episode timeline</h3>${timelinePanel()}</div>
  <div class="grid2">
   <div class="panel"><h3 style="margin-top:0">Gates waiting on sai</h3>${B.gates.map(g => `<div>${g.done ? chip("done", "ok") : chip("open", "warn")} ${esc(g.label)}</div>`).join("")}</div>
   <div class="panel"><h3 style="margin-top:0">Hardware lanes</h3>${B.lanes.map(l => `<div style="margin:4px 0"><strong>${esc(l.lane)}</strong> · ${l.open} open · ${l.blocked ? chip(l.blocked + " blocked", "bad") : chip("none blocked", "ok")}</div>`).join("")}</div>
  </div>
  <h3>Recent pull requests (snapshot ${esc((D.prs || {}).taken || "")})</h3><div id="ov-prs"></div>`;
  const pr = ((D.prs || {}).pulls || []).map(p => Object.assign({}, p, {st: p.merged ? "merged" : p.state}));
  table($("#ov-prs"), {rows: pr, columns: [
    {key: "number", label: "#", num: true}, {key: "title", label: "Title"},
    {key: "st", label: "State", render: r => chip(r.st, r.st === "merged" ? "ok" : r.st === "open" ? "info" : "")},
    {key: "head", label: "Branch", render: r => `<code>${esc(r.head)}</code>`}, {key: "changed_files", label: "Files", num: true},
    {key: "additions", label: "+", num: true}, {key: "feeds", label: "Feeds section"}]});
}

/* ---------- story ---------- */
function story() {
  const h = $("#tab-story");
  h.innerHTML = `<h2>Story &amp; episodes</h2><p class="sub">${S.totals.planned_episodes} episodes in ${S.totals.seasons} seasons from <code>studio/series_plan.md</code>, plus the Pilot and the Teaser. Click a row for its key scenes and status.</p>
  <div class="panel">${strip()}</div><div class="tiles" id="st-seasons"></div><h3>Episodes</h3><div id="st-eps"></div><div class="panel" id="st-detail"><span class="muted">Select an episode.</span></div>
  <h3>Pipeline steps (studio/pipeline.md live table)</h3><div id="st-pipe"></div>
  <h3>Parva &rarr; episode timeline</h3><div class="panel">${timelinePanel()}</div>
  <h3>The 18 parvas</h3><div id="st-parvas"></div>`;
  $("#st-seasons").innerHTML = S.seasons.map(s => tile(`Season ${s.season}`, esc(s.title), `${esc(s.parvas_label)} · ${s.episodes.join(", ")}`)).join("");
  const rows = S.episodes.map(e => Object.assign({}, e, {parv: e.parvas.join(" "), nch: e.chapters.length,
    grade_txt: Object.entries(e.grades).map(([g, n]) => g + n).join(" "), pipe: e.pipeline ? e.pipeline.done + e.pipeline.wip : -1}));
  table($("#st-eps"), {rows, initialSort: null, onRow: showEp, columns: [
    {key: "code", label: "Ep", sortVal: r => r.season * 100 + r.ep + (r.kind === "pilot" ? -1 : 0)},
    {key: "title", label: "Title", render: r => esc(r.title) + (r.related ? ` <span class="muted small">↔ ${esc(r.related)}</span>` : "")},
    {key: "parv", label: "Parvas", render: r => r.parvas.map(p => chip(p)).join("")},
    {key: "nch", label: "Chapters", num: true},
    {key: "exists", label: "Folder", render: r => r.exists ? chip("yes", "ok") : chip("—")},
    {key: "shots", label: "Shots", num: true},
    {key: "route_3d", label: "3D", num: true}, {key: "route_ai", label: "AI", num: true}, {key: "route_unset", label: "No route", num: true},
    {key: "grade_txt", label: "Grades", render: r => Object.entries(r.grades).map(([g, n]) => chip(g + " " + n, g === "S" ? "acc" : "")).join("")},
    {key: "canon_check", label: "Canon", render: r => r.exists ? yes(r.canon_check) : ""},
    {key: "frame_prompts", label: "Frames", render: r => r.exists ? yes(r.frame_prompts) : ""},
    {key: "animatic", label: "Animatic", render: r => r.exists ? yes(r.animatic) : ""},
    {key: "pipe", label: "Steps", num: true, render: r => r.pipeline ? `${r.pipeline.done}✓ ${r.pipeline.wip}… /${r.pipeline.total}` : ""},
    {key: "tasks_open", label: "Open tasks", num: true, render: r => r.tasks.length ? `${r.tasks_open}` + (r.tasks_blocked ? " " + chip(r.tasks_blocked + " blocked", "bad") : "") + (r.gates_open ? " " + chip(r.gates_open + " gate", "warn") : "") : ""},
    {key: "state", label: "State", render: r => chip(r.state, STATE_CLS[r.state])}]});
  function showEp(e) {
    $("#st-detail").innerHTML = `<h3 style="margin-top:0">${esc(e.code)} · ${esc(e.title)}</h3><div class="kv">
      <span class="muted">Key scenes</span><span>${esc(e.key_scenes)}</span>
      <span class="muted">Source</span><span>${esc(e.source)}</span>
      <span class="muted">Chapters</span><span class="small">${e.chapters.length ? esc(e.chapters.join(" ")) : "—"}</span>
      <span class="muted">Folder</span><span>${e.folder ? `<code>${esc(e.folder)}</code>` : "not started"}</span>
      <span class="muted">shots.json</span><span class="small">${e.shots_json.length ? e.shots_json.map(x => `<code>${esc(x)}</code>`).join(" ") : "—"}</span>
      <span class="muted">Runtime</span><span>${e.runtime_s ? e.runtime_s + " s" : "—"}</span>
      <span class="muted">Status</span><span>${esc(e.status_text || "No row in docs/STATUS.md")}</span>
      <span class="muted">NEXT_TASKS</span><span>${e.tasks.length ? e.tasks.map(t => chip(t === "moves" ? "film moves" : "#" + t, "acc")).join("") + ` <button class="lnk btn" data-go="blockers">open board</button>` : "none listed"}</span></div>`;
  }
  const P = S.pipeline;
  const prow = P.steps.map(s => { const o = {step: s.step}; P.keys.forEach((k, i) => { o[k] = s.cells[i] ? s.cells[i].text : ""; o[k + "_s"] = s.cells[i] ? s.cells[i].state : ""; }); return o; });
  table($("#st-pipe"), {rows: prow, columns: [{key: "step", label: "Step", sortVal: r => parseInt(r.step, 10)}].concat(P.keys.map((k, i) => ({key: k, label: P.columns[i],
    render: r => chip(r[k + "_s"], STATE_CLS[r[k + "_s"]]) + " " + esc(r[k])}))), selects: []});
  table($("#st-parvas"), {rows: S.parvas.map(p => Object.assign({}, p, {neps: p.episodes.length, cov: pct(p.chapters_used, p.chapters)})), columns: [
    {key: "number", label: "#", num: true}, {key: "id", label: "Id"}, {key: "name", label: "Parva"},
    {key: "chapters", label: "Chapters", num: true}, {key: "words", label: "Words", num: true, render: r => fmt(r.words)},
    {key: "annotated", label: "Annotated", render: r => yes(r.annotated)}, {key: "digest", label: "Asset digest", render: r => yes(r.digest)},
    {key: "neps", label: "Episodes", num: true, render: r => r.episodes.length ? r.episodes.map(x => chip(x, "info")).join("") : chip("not in series")},
    {key: "cov", label: "Chapters used", num: true, render: r => `${r.chapters_used}/${r.chapters}` + bar([{pct: r.cov, label: "used"}])}]});
}

/* ---------- concepts ---------- */
function concepts() {
  const h = $("#tab-concepts");
  const v = C.visual || {};
  h.innerHTML = `<h2>Concept rebuild tracker</h2><p class="sub">${fmt(C.total)} targets (${C.con} concepts CON, ${C.ref} reels REF) from <code>targets.py</code>'s own source CSVs; a target is done when <code>specs/ID.py</code> exists. Specs are read with <code>ast</code>, never run.</p>
  <div class="panel"><div style="display:flex;justify-content:space-between"><strong>${C.done} / ${fmt(C.total)} specs</strong><span class="muted">${pct(C.done, C.total).toFixed(1)}%</span></div>${bar([{pct: pct(C.done, C.total), label: "done"}], true)}
   <div class="grid2" style="margin-top:10px"><div>CON ${C.done_con}/${C.con}${bar([{pct: pct(C.done_con, C.con), label: "CON"}])}</div><div>REF ${C.done_ref}/${C.ref}${bar([{pct: pct(C.done_ref, C.ref), cls: "b2", label: "REF"}])}</div></div></div>
  <div class="tiles">
   ${(C.waves || []).map(w => tile(`Wave ${w.wave} (reported)`, `median ${w.median_score}/100`, `${w.done} done · ${esc(w.score_scale || "")}<br><span class="small">${esc(w.source || "")}</span>`)).join("")}
   ${tile("Visual verdicts in specs", `${v.pass || 0} pass`, `${v.partial || 0} partial · ${v.fail || 0} fail · ${v.pending || 0} pending`)}
   ${tile("Score files in repo", fmt(C.score_files.length), C.score_files.length ? C.score_files.map(esc).join("<br>") : "none committed; scores live with the renders")}
  </div>
  <h3>Per agent</h3><div id="cr-agents"></div><h3>All targets</h3><div id="cr-targets"></div>`;
  table($("#cr-agents"), {rows: C.per_agent.map(a => Object.assign({}, a, {tot: a.con + a.ref, p: pct(a.done, a.con + a.ref)})), columns: [
    {key: "agent", label: "Agent", num: true}, {key: "con", label: "CON", num: true}, {key: "ref", label: "REF", num: true},
    {key: "done_con", label: "CON done", num: true}, {key: "done_ref", label: "REF done", num: true},
    {key: "p", label: "Progress", num: true, render: r => `${r.done}/${r.tot}` + bar([{pct: r.p, label: "done"}])},
    {key: "first", label: "Range", render: r => `<code>${esc(r.first)}</code>…<code>${esc(r.last)}</code>`},
    {key: "helper", label: "Helper file", render: r => yes(r.helper)}]});
  const rows = C.targets.map(t => Object.assign({}, t, {st: t.done ? "done" : "todo", vis: t.done ? `${t.visual_pass || 0}/${t.visual_partial || 0}/${t.visual_fail || 0}` : ""}));
  table($("#cr-targets"), {rows, pageSize: 100, selects: ["kind", "agent", "st", "style"], columns: [
    {key: "id", label: "Id", render: r => `<code>${esc(r.id)}</code>`}, {key: "kind", label: "Kind"},
    {key: "title", label: "Title"}, {key: "agent", label: "Agent", num: true},
    {key: "st", label: "Status", render: r => chip(r.st, STATE_CLS[r.st])},
    {key: "checklist", label: "Checks", num: true, sortVal: r => r.checklist || 0},
    {key: "vis", label: "Visual p/pa/f"}, {key: "style", label: "Style cluster"},
    {key: "episode", label: "Episode"}, {key: "district", label: "District"}]});
}

/* ---------- assets ---------- */
function assets() {
  const h = $("#tab-assets");
  h.innerHTML = `<h2>Cloud asset coverage</h2><p class="sub">${fmt(A.total_rows)} register rows (${fmt(A.total_assets)} assets counting pack files) from <code>master_register.csv</code>. CC-BY rows are matched against <code>CREDITS.md</code> by Sketchfab model id or Freesound sound id.</p>
  <div class="panel"><strong>Megascans</strong> · ${fmt(ms.picks)} picks in <code>megascans_picks.csv</code>
   <div class="grid2" style="margin-top:8px"><div>Documented in repo: ${fmt(msDocNum)} (${esc(ms.doc_done)})${bar([{pct: pct(msDocNum, ms.picks), cls: "b2", label: "documented"}])}</div>
   <div>${msRep.done ? `<em>Reported</em>: ${fmt(msRep.done)} through batch ${msRep.through_batch} <span class="muted small">(${esc(msRep.source)})</span>` + bar([{pct: pct(msRep.done, ms.picks), label: "reported"}]) : "No reported figure."}</div></div></div>
  <h3>By source</h3><div id="as-src"></div><h3>Pick lists vs documented store</h3><div id="as-picks"></div>
  <h3>All assets</h3><div id="as-all"></div><h3>Bucket inventory (INVENTORY.md)</h3><div id="as-inv"></div>`;
  table($("#as-src"), {rows: A.by_source.map(s => Object.assign({}, s, {stat: Object.entries(s.statuses).map(([k, n]) => `${k} ${n}`).join("; ")})), initialSort: ["rows", -1], columns: [
    {key: "source", label: "Source"}, {key: "rows", label: "Rows", num: true, render: r => fmt(r.rows)}, {key: "assets", label: "Assets", num: true, render: r => fmt(r.assets)},
    {key: "ccby", label: "CC-BY", num: true}, {key: "credited", label: "Credited", num: true},
    {key: "missing_credit", label: "Missing credit", num: true, render: r => r.missing_credit ? chip(r.missing_credit, "bad") : (r.ccby ? chip("0", "ok") : "")},
    {key: "stat", label: "Status"}]});
  table($("#as-picks"), {rows: A.picks.map(p => Object.assign({}, p, {rep: p.reported && p.reported.done ? `${fmt(p.reported.done)} (reported)` : ""})), columns: [
    {key: "source", label: "Source"}, {key: "picks", label: "Picks", num: true, render: r => fmt(r.picks)},
    {key: "stored_doc", label: "Stored (docs/STATUS.md)"}, {key: "rep", label: "Reported"}, {key: "file", label: "File", render: r => r.file ? `<code>${esc(r.file)}</code>` : ""}]});
  const cols = A.columns;
  const rows = A.rows.map(r => { const o = {}; cols.forEach((c, i) => o[c] = r[i]); return o; });
  table($("#as-all"), {rows, pageSize: 100, selects: ["source", "kind", "licence", "status", "credit"], columns: [
    {key: "id", label: "Id", render: r => `<code>${esc(r.id)}</code>`}, {key: "name", label: "Name"}, {key: "source", label: "Source"},
    {key: "kind", label: "Kind"}, {key: "category", label: "Category"}, {key: "licence", label: "Licence"},
    {key: "credit", label: "CC-BY credit", render: r => r.credit === "yes" ? chip("yes", "ok") : r.credit === "no" ? chip("missing", "bad") : chip("n/a")},
    {key: "qty", label: "Qty", num: true}, {key: "parvas", label: "Parvas"}, {key: "worlds", label: "Worlds"}, {key: "episodes", label: "Episodes"}, {key: "status", label: "Status"}]});
  table($("#as-inv"), {rows: A.bucket_inventory, columns: [{key: "folder", label: "Folder", render: r => `<code>${esc(r.folder)}</code>`},
    {key: "files", label: "Files", num: true, sortVal: r => +String(r.files).replace(/[^\d]/g, "")}, {key: "size", label: "Size", num: true, sortVal: r => parseFloat(r.size) || 0}, {key: "what", label: "What"}]});
}

/* ---------- blockers ---------- */
function blockers() {
  const h = $("#tab-blockers");
  h.innerHTML = `<h2>Blocker &amp; hardware queue</h2><p class="sub">Tasks from <code>docs/NEXT_TASKS.md</code> (snapshot ${esc(B.snapshot)}), sorted into the machine that does the work, plus the concept-rebuild waves and QA. Click a "blocked by" link to jump to the blocker.</p>
  <div class="tools"><input type="search" id="bk-q" placeholder="Filter cards…" aria-label="Filter cards"><label class="small"><input type="checkbox" id="bk-done"> show done</label><span class="count" id="bk-c"></span></div>
  <div class="lanes" id="bk-lanes"></div>
  <div class="grid2"><div><h3>Gates waiting on sai</h3><div id="bk-gates"></div></div><div><h3>Decisions (9 Dec 2026)</h3><div id="bk-dec"></div></div></div>`;
  const byId = {}; B.cards.forEach(c => byId[c.id] = c);
  const link = id => byId[id] ? `<a href="#card-${esc(id)}" data-card="${esc(id)}">${esc(id === "moves" ? "film moves" : "#" + id)}</a>` : esc(id);
  function draw() {
    const q = $("#bk-q").value.toLowerCase(), showDone = $("#bk-done").checked;
    let n = 0;
    $("#bk-lanes").innerHTML = B.lanes.map(l => {
      const cards = l.cards.map(id => byId[id]).filter(c => (showDone || !c.done) && (!q || (c.id + " " + c.title + " " + c.who + " " + c.section).toLowerCase().includes(q)));
      n += cards.length;
      return `<div class="lane"><h3><span>${esc(l.lane)}</span><span>${chip(l.open + " open", "info")}${l.blocked ? chip(l.blocked + " blocked", "bad") : ""}</span></h3>` +
        (cards.map(c => `<div class="card ${c.state}" id="card-${esc(c.id)}"><div class="t">${chip(c.id === "moves" ? "moves" : "#" + c.id, "acc")} ${esc(c.title)}</div>
         <div class="w">${esc(c.who)} · ${esc(c.section)}</div>
         <div>${chip(c.state, STATE_CLS[c.state])}${c.gate ? chip("gate", "warn") : ""}${c.kind !== "task" ? chip(c.kind) : ""}</div>
         ${c.blocked_by.length ? `<div class="small">blocked by ${c.blocked_by.map(b => link(b) + (c.open_blockers.includes(b) ? "" : " ✓")).join(", ")}</div>` : ""}
         ${c.external.length ? `<div class="small">waits on: ${c.external.map(esc).join(", ")}</div>` : ""}
         ${c.blocks.length ? `<div class="small muted">unblocks ${c.blocks.map(link).join(", ")}</div>` : ""}
         ${c.detail ? `<details class="small"><summary>details</summary>${esc(c.detail)}</details>` : ""}</div>`).join("") || `<div class="muted small">Nothing here.</div>`) + "</div>";
    }).join("");
    $("#bk-c").textContent = `${n} cards`;
  }
  $("#bk-q").addEventListener("input", draw); $("#bk-done").addEventListener("change", draw);
  $("#bk-lanes").addEventListener("click", e => { const a = e.target.closest("a[data-card]"); if (!a) return; e.preventDefault();
    let t = document.getElementById("card-" + a.dataset.card);
    if (!t) { $("#bk-done").checked = true; $("#bk-q").value = ""; draw(); t = document.getElementById("card-" + a.dataset.card); }
    if (t) { if (t.scrollIntoView) t.scrollIntoView({behavior: "smooth", block: "center"}); t.classList.add("flash"); setTimeout(() => t.classList.remove("flash"), 1400); } });
  draw();
  table($("#bk-gates"), {rows: B.gates.map(g => Object.assign({}, g, {st: g.done ? "done" : "open"})), columns: [
    {key: "label", label: "Gate"}, {key: "task", label: "Task"}, {key: "st", label: "State", render: r => chip(r.st, r.done ? "ok" : "warn")}]});
  table($("#bk-dec"), {rows: B.decisions, columns: [{key: "id", label: "#"}, {key: "decision", label: "Decision"}, {key: "meaning", label: "In practice"}]});
}

/* ---------- parva -> episode timeline (inline SVG) ---------- */
const TL = D.timeline || {parvas: [], items: []};
function timelineSVG() {
  const P = TL.parvas, n = P.length || 18, W = 1080, bw = W / n, top = 46, rowH = 22, gap = 4;
  // pack items into rows: one block of rows per season (0 = pilot), greedy lanes inside a season
  const seasons = [...new Set(TL.items.map(i => i.season))].sort((a, b) => a - b);
  let y = top + 8; const placed = []; const labels = [];
  seasons.forEach(sn => {
    const lanes = [];
    TL.items.filter(i => i.season === sn).slice().sort((a, b) => a.x0 - b.x0 || a.code.localeCompare(b.code)).forEach(it => {
      let li = lanes.findIndex(end => end <= it.x0 + 1e-6);
      if (li < 0) { lanes.push(0); li = lanes.length - 1; }
      lanes[li] = it.x1 + 0.02;
      placed.push({it, y: y + li * (rowH + gap)});
    });
    labels.push({sn, y, h: Math.max(1, lanes.length) * (rowH + gap) - gap});
    y += Math.max(1, lanes.length) * (rowH + gap) + 6;
  });
  const H = y + 4, L = 54;
  const sx = v => L + v * (W - L) / n, bwx = (W - L) / n;
  let s = `<svg class="tl" viewBox="0 0 ${W} ${H}" role="group" aria-label="Parva to episode timeline: ${P.length} parvas, ${TL.items.length} episodes placed by the chapters they adapt">`;
  P.forEach((p, i) => {
    s += `<rect class="band${i % 2 ? " alt" : ""}${p.episodes ? " used" : ""}" x="${sx(i).toFixed(1)}" y="0" width="${bwx.toFixed(1)}" height="${H}"><title>${esc(p.id + " " + p.name + " · " + p.chapters + " chapters · " + p.episodes + " episodes")}</title></rect>`;
    s += `<text x="${(sx(i) + bwx / 2).toFixed(1)}" y="16" text-anchor="middle">${p.number}</text>`;
    s += `<text class="m" x="${(sx(i) + bwx / 2).toFixed(1)}" y="32" text-anchor="middle">${esc(p.name.split(" ")[0].slice(0, 8))}</text>`;
  });
  labels.forEach(l => { s += `<text class="m" x="4" y="${(l.y + 15).toFixed(1)}">${l.sn === 0 ? "Pilot" : "S" + l.sn}</text>`; });
  placed.forEach(({it, y: yy}) => {
    const x0 = sx(it.x0), w = Math.max(14, sx(it.x1) - x0), cls = STATE_CLS[it.state] || "none";
    const short = it.code === "Teaser" ? "T" : it.code === "Pilot" ? "P" : it.code.replace(/^S\d+/, "");
    s += `<g class="it ${cls}" data-ep="${esc(it.key)}" tabindex="0" role="button" aria-label="${esc(it.code + " " + it.title + ", " + it.state + ", parvas " + it.parvas.join(" "))}"><title>${esc(it.code + " " + it.title + " · " + it.state + " · " + it.parvas.join(" "))}</title>` +
      `<rect x="${x0.toFixed(1)}" y="${yy.toFixed(1)}" width="${w.toFixed(1)}" height="${rowH}" rx="4"></rect>` +
      `<text x="${(x0 + 4).toFixed(1)}" y="${(yy + 15).toFixed(1)}">${esc(w > 34 ? short : short.replace("E", ""))}</text></g>`;
  });
  return s + "</svg>";
}
function timelinePanel() {
  return `<div class="tlwrap">${timelineSVG()}</div><div class="small muted">${["finished (concept)", "canon locked", "in progress", "planned"].map(s => chip(s, STATE_CLS[s])).join("")} · one band per parva (equal width); a bar runs from the first to the last chapter its episode adapts. Click or press Enter on a bar to open the episode.</div>`;
}

/* ---------- teaser shot board ---------- */
const T = D.teaser || {present: false, shots: [], moves: [], jobs: [], totals: {}, checklist: {}, missing_inputs: []};
const CAP_CLS = {"not filmed": "warn", "folder": "info", "report": "ok"};
const moveById = {}; (T.moves || []).forEach(m => moveById[m.id] = m);
function teaser() {
  const h = $("#tab-teaser"), tt = T.totals || {};
  if (!T.present) {
    h.innerHTML = `<h2>Teaser shots</h2><div class="note">No teaser shot list found (<code>studio/episodes/ep01_arjuna_vs_karna/shots.json</code>).${T.missing_inputs && T.missing_inputs.length ? " Missing: " + T.missing_inputs.map(x => `<code>${esc(x)}</code>`).join(" ") : ""}</div>`;
    return;
  }
  h.innerHTML = `<h2>Teaser shot board · ${esc(T.title)}</h2><p class="sub">The ${tt.shots} shots of <code>shots.json</code>, each with the captured move it needs (<code>moves_map.py</code>, read with <code>ast</code>), its job in <code>render_queue.json</code> and the QA checks that name it. A shot is <em>blocked</em> while its render job is blocked, it has no job, or a QA check on it fails.</p>
  ${T.missing_inputs.length ? `<div class="note">Not found, so not shown: ${T.missing_inputs.map(x => `<code>${esc(x)}</code>`).join(" ")}</div>` : ""}
  <div class="tiles">
   ${tile("Shots", `${tt.shots}`, `${tt.runtime_s} s · ${tt.route_3d} 3D · ${tt.route_ai} AI`)}
   ${tile("Blocked", `${tt.blocked}/${tt.shots}`, `${tt.ready} ready to render · ${tt.done} done` + bar([{pct: pct(tt.ready, tt.shots), cls: "ok", label: "ready"}, {pct: pct(tt.blocked, tt.shots), cls: "bad", label: "blocked"}]))}
   ${tile("Need a filmed move", `${tt.need_moves}`, `${tt.waiting_moves} still waiting · ${tt.moves_captured}/${tt.moves} moves captured`, "moves")}
   ${tile("Render queue", `${(T.jobs || []).length} jobs`, Object.entries(T.queue_counts || {}).map(([k, v]) => `${v} ${esc(k)}`).join(" · ") + (T.queue_engine ? ` · ${esc(T.queue_engine)}` : ""))}
   ${tile("QA on teaser shots", `${tt.qa_fail} fail`, `${T.shots.reduce((a, s) => a + s.qa_total, 0)} checks name a teaser shot`, "qa")}
  </div>
  <div class="tools"><input type="search" id="ts-q" placeholder="Filter shots (id, character, move, reason)…" aria-label="Filter shots">
   <select id="ts-state" aria-label="Filter by state"><option value="">State: all</option><option>blocked</option><option>ready</option><option>done</option></select>
   <select id="ts-route" aria-label="Filter by route"><option value="">Route: all</option>${[...new Set(T.shots.map(s => s.route))].sort().map(r => `<option>${esc(r)}</option>`).join("")}</select>
   <span class="count" id="ts-c" aria-live="polite"></span></div>
  <div id="ts-board"></div>
  <h3>All shots as a table</h3><div id="ts-table"></div>
  <h3>Render queue jobs (render_queue.json)</h3><div id="ts-jobs"></div>`;
  const moveChip = id => { const m = moveById[id] || {}; return `<a href="#moves:${esc(id)}" class="chip ${CAP_CLS[m.capture] || ""}" title="${esc((m.description || "") + " · " + (m.capture || "?"))}">${esc(id)} · ${esc(m.capture || "?")}</a>`; };
  function card(s) {
    return `<article class="shot ${esc(s.state)}" id="shot-${esc(s.id)}" aria-label="Shot ${esc(s.id)}, ${esc(s.state)}">
      <div class="h"><b>${esc(s.id)}</b><span>${chip(s.state, STATE_CLS[s.state])}</span></div>
      <div class="small muted">${esc(s.act)} · ${s.dur} s · ${esc(s.beat)}</div>
      <div>${chip("grade " + s.grade, s.grade === "S" ? "acc" : "")}${chip(s.route.toUpperCase(), s.route === "ai" ? "info" : "")}${s.chars.map(c => chip(c.replace(/^@/, ""))).join("")}</div>
      <div class="small" style="margin-top:4px"><span class="muted">Move:</span> ${s.moves.length ? s.moves.map(moveChip).join("") : "none (no hero action to film)"}</div>
      <div class="small"><span class="muted">Render job:</span> ${s.job ? `<code>${esc(s.job)}</code> ${chip(s.job_state, STATE_CLS[s.job_state])}` : chip("no job")}</div>
      <div class="small"><span class="muted">QA:</span> ${s.qa_total ? `${chip(s.qa_pass + " pass", "ok")}${s.qa_warn ? chip(s.qa_warn + " warn", "warn") : ""}${s.qa_fail ? chip(s.qa_fail + " fail", "bad") : ""}` : "no checks name this shot"}</div>
      ${s.blockers.length || s.waits.length ? `<ul class="small">${s.blockers.map(b => `<li class="bk">${esc(b)}</li>`).join("")}${s.waits.map(b => `<li class="wt">${esc(b)}</li>`).join("")}</ul>` : `<div class="small" style="color:var(--ok)">Nothing blocks it.</div>`}
    </article>`;
  }
  function draw() {
    const q = $("#ts-q").value.toLowerCase(), st = $("#ts-state").value, rt = $("#ts-route").value;
    const ok = s => (!st || s.state === st) && (!rt || s.route === rt) &&
      (!q || [s.id, s.act, s.beat, s.chars.join(" "), s.moves.join(" "), s.blockers.join(" "), s.waits.join(" "), s.job, s.grade].join(" ").toLowerCase().includes(q));
    let n = 0;
    $("#ts-board").innerHTML = (T.acts.length ? T.acts : [{name: "", first: "", last: "~"}]).map(a => {
      const mine = T.shots.filter(s => (T.acts.length ? s.act === a.name : true) && ok(s)); n += mine.length;
      return mine.length ? `<h3>${esc(a.name || "Shots")}${a.first ? ` <span class="muted small">${esc(a.first)}–${esc(a.last)}</span>` : ""}</h3><div class="shots">${mine.map(card).join("")}</div>` : "";
    }).join("") || `<p class="muted">No shots match.</p>`;
    $("#ts-c").textContent = `${n} of ${T.shots.length} shots`;
  }
  ["#ts-q", "#ts-state", "#ts-route"].forEach(id => $(id).addEventListener(id === "#ts-q" ? "input" : "change", draw));
  draw();
  table($("#ts-table"), {label: "Teaser shots", rows: T.shots.map(s => Object.assign({}, s, {mv: s.moves.join(" "), ch: s.chars.join(" "), bk: s.blockers.concat(s.waits).join("; ")})),
    selects: ["state", "route", "grade"], columns: [
    {key: "id", label: "Shot"}, {key: "act", label: "Act"}, {key: "dur", label: "Dur s", num: true}, {key: "grade", label: "Grade"},
    {key: "route", label: "Route", render: r => chip(r.route.toUpperCase(), r.route === "ai" ? "info" : "")},
    {key: "ch", label: "Characters"}, {key: "mv", label: "Move", render: r => r.moves.map(moveChip).join("")},
    {key: "job_state", label: "Render job", render: r => r.job ? chip(r.job_state, STATE_CLS[r.job_state]) : chip("none")},
    {key: "qa_fail", label: "QA fail", num: true}, {key: "state", label: "State", render: r => chip(r.state, STATE_CLS[r.state])},
    {key: "bk", label: "What blocks it"}]});
  table($("#ts-jobs"), {label: "Render queue jobs", rows: T.jobs.map(j => Object.assign({}, j, {dep: j.depends_on.join(" ")})), selects: ["state", "kind"], columns: [
    {key: "id", label: "Job", render: r => `<code>${esc(r.id)}</code>`}, {key: "shot", label: "Shot"}, {key: "kind", label: "Kind"},
    {key: "state", label: "State", render: r => chip(r.state, STATE_CLS[r.state])}, {key: "priority", label: "Priority", num: true},
    {key: "frames", label: "Frames", num: true}, {key: "dep", label: "Depends on"}, {key: "blocked_reason", label: "Blocked reason"}, {key: "notes", label: "Notes"}]});
}

/* ---------- move capture ---------- */
function moves() {
  const h = $("#tab-moves"), ck = T.checklist || {}, tt = T.totals || {};
  if (!(T.moves || []).length) {
    h.innerHTML = `<h2>Move capture</h2><div class="note">No moves found: <code>studio/tools/moves_automation/moves_map.py</code> is missing or has no <code>MOVES</code> list.</div>`;
    return;
  }
  const shotState = {}; T.shots.forEach(s => shotState[s.id] = s.state);
  const filmGate = B.gates.find(g => g.task === "moves");
  h.innerHTML = `<h2>Move capture · the ${T.moves.length} battle moves</h2><p class="sub">From <code>moves_map.py</code> (read with <code>ast</code>). A move counts as captured only when a <code>moveNN…/</code> folder or a <code>reports/&lt;folder&gt;.json</code> exists in the repo; until then it reads <em>not filmed</em>.</p>
  <div class="tiles">
   ${tile("Captured", `${tt.moves_captured}/${tt.moves}`, bar([{pct: pct(tt.moves_captured, tt.moves), cls: "ok", label: "captured"}]) + `<div style="margin-top:4px">gate: ${filmGate ? (filmGate.done ? chip("done", "ok") : chip("open, waiting on sai", "warn")) : "not in NEXT_TASKS"}</div>`)}
   ${tile("Teaser shots served", `${new Set(T.moves.flatMap(m => m.shots)).size}`, `${tt.waiting_moves} shots still wait on a filmed move`, "teaser")}
   ${tile("Acceptance checks", `${T.moves.reduce((a, m) => a + (m.checks || 0), 0)}`, "per-move checks a retargeted take must pass")}
   <div class="tile"><div class="k">ChArUco checklist</div><div class="v">${ck.ticked || 0}/${ck.boxes || 0}</div><div class="s">boxes ticked · ${(ck.sections || []).length} sections</div>${ck.path ? `<a class="small" href="../../${esc(ck.path)}">open CHARUCO_CHECKLIST.md &rarr;</a>` : `<span class="small muted">checklist not found</span>`}</div>
  </div>
  <div id="mv-table"></div>
  ${(ck.sections || []).length ? `<div class="panel"><strong>Checklist sections</strong> (<a href="../../${esc(ck.path)}"><code>${esc(ck.path)}</code></a>)<ol class="small">${ck.sections.map(s => `<li>${esc(s.replace(/^\d+\.\s*/, ""))}</li>`).join("")}</ol></div>` : ""}`;
  table($("#mv-table"), {label: "Battle moves", rows: T.moves.map(m => Object.assign({}, m, {sh: m.shots.join(" "), hr: m.heroes.join(" "), exp: m.expected_s.length ? m.expected_s.join("–") + " s" : ""})), selects: ["capture"], columns: [
    {key: "id", label: "Move", render: r => `<span id="move-${esc(r.id)}">${esc(r.id)}</span>`}, {key: "folder", label: "Folder", render: r => `<code>${esc(r.folder)}/</code>`},
    {key: "description", label: "Description"}, {key: "hr", label: "Heroes"},
    {key: "sh", label: "Shots served", render: r => r.shots.map(s => `<a href="#teaser:${esc(s)}" class="chip ${STATE_CLS[shotState[s]] || ""}" title="${esc(s + " " + (shotState[s] || ""))}">${esc(s)}</a>`).join("")},
    {key: "exp", label: "Length"}, {key: "checks", label: "Checks", num: true},
    {key: "capture", label: "Capture", render: r => chip(r.capture, CAP_CLS[r.capture]) + (r.capture_paths.length ? `<div class="small">${r.capture_paths.map(x => `<code>${esc(x)}</code>`).join(" ")}</div>` : "")}]});
}

/* ---------- QA v2 ---------- */
const QA_CLS = {pass: "ok", warn: "warn", fail: "bad", skip: "skip"};
function qa() {
  const h = $("#tab-qa");
  if (!Q.present) {
    h.innerHTML = `<h2>QA</h2><div class="note">No QA results yet: <code>${esc(Q.file)}</code> was not found${Q.error ? " (" + esc(Q.error) + ")" : ""}. Run <code>python3 tools/studio_hub/run_qa.py</code> to write it, then rebuild this dashboard.</div>`;
    return;
  }
  const statuses = Q.statuses && Q.statuses.length ? Q.statuses : ["fail", "warn", "skip", "pass"];
  const patches = Q.patches || {};
  h.innerHTML = `<h2>QA</h2><p class="sub">${fmt(Q.total)} checks in ${Q.suites.length} suites from <code>${esc(Q.file)}</code>: ${fmt(Q.passed)} pass, ${fmt(Q.fail)} fail, ${fmt(Q.warn)} warn, ${fmt(Q.skip || 0)} skip. Suites are read from the file, so a new suite appears here on the next build.</p>
  <div class="panel" id="qa-suites"></div>
  <h3>Checks</h3>
  <div class="tools"><span class="small muted" id="qa-st-l">Status:</span><div class="toggles" role="group" aria-labelledby="qa-st-l" id="qa-st">
    <button type="button" data-st="" aria-pressed="false">all</button>${statuses.map(s => `<button type="button" data-st="${esc(s)}" aria-pressed="false">${esc(s)} ${fmt(Q.rows.filter(r => r[4] === s).length)}</button>`).join("")}</div></div>
  <div class="grid2" style="grid-template-columns:minmax(0,3fr) minmax(280px,2fr)"><div id="qa-rows"></div>
   <div class="panel" id="qa-patch" aria-live="polite"><strong>Patch viewer</strong><p class="small muted">Select a check (click, or Enter on a focused row) to see its detail and suggested patch. ${fmt(Object.keys(patches).length)} checks that do not pass carry a patch.</p></div></div>`;
  $("#qa-suites").innerHTML = Q.suites.map(s => `<div class="suite"><div><code>${esc(s.suite)}</code><div class="small muted">${esc(s.title || "")}</div></div>
     <div>${bar(["pass", "warn", "fail", "skip"].map(k => ({pct: pct(s[k] || 0, s.total), cls: QA_CLS[k], label: `${s[k] || 0} ${k}`})), true)}</div>
     <div class="small"><button type="button" class="btn" data-suite="${esc(s.suite)}" aria-label="Show checks of ${esc(s.suite)}">${fmt(s.total)} checks</button> ${s.fail ? chip(s.fail + " fail", "bad") : chip("0 fail", "ok")}${s.warn ? chip(s.warn + " warn", "warn") : ""}${s.skip ? chip(s.skip + " skip") : ""}</div></div>`).join("");
  const rows = Q.rows.map(r => { const o = {}; Q.columns.forEach((c, i) => o[c] = r[i]); o.has = patches[o.id] ? "yes" : ""; return o; });
  let want = rows.some(r => r.status === "fail") ? "fail" : "";
  const setPressed = () => $("#qa-st").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.st === want ? "true" : "false"));
  const tb = table($("#qa-rows"), {label: "QA checks", rows, pageSize: 100, selects: ["suite"], filter: r => !want || r.status === want, onRow: showPatch,
    rowClass: r => r.has ? "haspatch" : "", columns: [
    {key: "id", label: "Id", render: r => `<code class="small">${esc(r.id)}</code>`},
    {key: "status", label: "Status", render: r => chip(r.status, STATE_CLS[r.status])}, {key: "suite", label: "Suite"},
    {key: "name", label: "Rule"}, {key: "target", label: "Target", render: r => `<code>${esc(r.target)}</code>`},
    {key: "detail", label: "Detail"}, {key: "has", label: "Patch", render: r => r.has ? chip("view", "acc") : ""}]});
  setPressed();
  $("#qa-st").addEventListener("click", e => { const b = e.target.closest("button[data-st]"); if (!b) return; want = b.dataset.st; setPressed(); tb.draw(); });
  $("#qa-suites").addEventListener("click", e => { const b = e.target.closest("button[data-suite]"); if (!b) return;
    tb.selects.suite.value = b.dataset.suite; want = ""; setPressed(); tb.draw(); const t = $("#qa-rows"); if (t.scrollIntoView) t.scrollIntoView({block: "start"}); });
  function showPatch(r) {
    const p = patches[r.id];
    $("#qa-patch").innerHTML = `<strong>${esc(r.name)}</strong> ${chip(r.status, STATE_CLS[r.status])}<div class="small"><code>${esc(r.id)}</code></div>
      <div class="small muted" style="margin:4px 0">target <code>${esc(r.target)}</code></div><div class="small detail">${esc(r.detail)}</div>
      ${p ? `<div style="margin-top:8px"><strong class="small">Suggested patch</strong> <button type="button" class="btn small" id="qa-copy">Select text</button><pre class="patch" id="qa-pre" tabindex="0">${esc(p)}</pre></div>` : `<p class="small muted">${r.has === "" && r.patch === "yes" ? "This check passes; its patch is not embedded." : "No patch suggested for this check."}</p>`}`;
    const c = $("#qa-copy"); if (c) c.addEventListener("click", () => { const pre = $("#qa-pre"); const sel = window.getSelection && window.getSelection();
      if (sel && document.createRange) { const rg = document.createRange(); rg.selectNodeContents(pre); sel.removeAllRanges(); sel.addRange(rg); } pre.focus(); });
  }
}

/* ---------- sources ---------- */
function sources() {
  const h = $("#tab-sources");
  const sec = [["Story & episodes", S.totals.sources], ["Concept rebuild", C.sources], ["Cloud assets", A.sources], ["Blockers", B.sources], ["QA", [Q.file]], ["Teaser shots & move capture", T.sources || []],
    ["Snapshots", ["tools/studio_hub/data/pr_snapshot.json", "tools/studio_hub/data/progress_snapshot.json"]]];
  h.innerHTML = `<h2>Sources</h2><p class="sub">Every figure on this page comes from these files at build time (<code>python3 tools/studio_hub/build_hub.py</code>).</p>` +
    sec.map(([k, v]) => `<div class="panel"><strong>${esc(k)}</strong><div>${v.map(x => `<code>${esc(x)}</code>`).join(" ")}</div></div>`).join("") +
    (D.snapshot_notes || []).map(n => `<div class="note">${esc(n)}</div>`).join("");
}

/* ---------- tabs (WAI-ARIA tabs, roving tabindex, #hash deep links: #qa, #teaser:A06, #moves:move02) ---------- */
const drawn = {}, RENDER = {overview, story, teaser, moves, concepts, assets, blockers, qa, sources};
const TABS = [...document.querySelectorAll('.side [role="tab"]')];
function show(name, focusTab) {
  if (!RENDER[name]) name = "overview";
  TABS.forEach(b => { const on = b.dataset.tab === name; b.classList.toggle("on", on); b.setAttribute("aria-selected", on ? "true" : "false"); b.tabIndex = on ? 0 : -1; if (on && focusTab) b.focus(); });
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("on", t.id === "tab-" + name));
  if (!drawn[name]) { RENDER[name](); drawn[name] = true; }
  if (location.hash.slice(1).split(":")[0] !== name) { try { history.replaceState(null, "", "#" + name); } catch (err) { /* file:// in some browsers */ } }
}
function flashTo(id) {
  const t = document.getElementById(id); if (!t) return;
  const box = t.closest("tr") || t;
  if (box.scrollIntoView) box.scrollIntoView({block: "center"});
  box.classList.add("flash"); setTimeout(() => box.classList.remove("flash"), 1400);
}
function route() {
  const [name, item] = location.hash.slice(1).split(":");
  if (!RENDER[name]) return false;
  show(name);
  if (item) flashTo((name === "teaser" ? "shot-" : name === "moves" ? "move-" : "") + item);
  return true;
}
(function badges() {
  const add = (tab, txt, cls) => { const b = document.querySelector(`.side button[data-tab=${tab}]`); if (b) b.insertAdjacentHTML("beforeend", ` <span class="chip ${cls || ""}">${esc(txt)}</span>`); };
  add("story", S.totals.planned_episodes);
  if (T.present) add("teaser", `${T.totals.blocked}/${T.totals.shots} blocked`, T.totals.blocked ? "bad" : "ok");
  if ((T.moves || []).length) add("moves", `${T.totals.moves_captured}/${T.totals.moves}`, T.totals.moves_captured === T.totals.moves ? "ok" : "warn");
  add("concepts", `${C.done}/${C.total}`);
  add("assets", fmt(A.total_rows));
  add("blockers", B.blocked + " blocked", B.blocked ? "bad" : "ok");
  add("qa", Q.present ? (Q.fail ? Q.fail + " fail" : "pass") : "not run", Q.present ? (Q.fail ? "bad" : "ok") : "");
})();
const tablist = document.querySelector('.side [role="tablist"]');
tablist.addEventListener("click", e => { const b = e.target.closest("button[data-tab]"); if (b) show(b.dataset.tab, true); });
tablist.addEventListener("keydown", e => {
  const i = TABS.indexOf(document.activeElement); if (i < 0) return;
  const j = {ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: TABS.length - 1}[e.key];
  if (j == null) return;
  e.preventDefault(); show(TABS[(j + TABS.length) % TABS.length].dataset.tab, true);
});
document.addEventListener("click", e => { const b = e.target.closest("button[data-go]"); if (b) { show(b.dataset.go); const p = document.getElementById("tab-" + b.dataset.go); if (p) p.focus(); } });
document.addEventListener("click", e => { const a = e.target.closest("a[data-skip]"); if (a) { e.preventDefault(); $("#main").focus(); } });
window.addEventListener("hashchange", route);
if (!route()) show("overview");
"""

if __name__ == "__main__":
    sys.exit(main())
