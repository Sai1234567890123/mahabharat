"""Tests for the Master Production Control Dashboard (collect() on the real repo, determinism, HTML sanity).

    python3 -m pytest tools/studio_hub/tests/test_build_hub.py -q
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[1]
REPO = HUB.parents[1]
sys.path.insert(0, str(HUB))

import build_hub  # noqa: E402
import hub_data  # noqa: E402


@pytest.fixture(scope="module")
def data():
    return hub_data.collect(REPO)


@pytest.fixture(scope="module")
def html_text():
    return build_hub.build(REPO)


def test_sections_present(data):
    for k in ("story", "concepts", "assets", "blockers", "qa", "prs", "teaser", "timeline"):
        assert k in data, k
    json.dumps(data)  # serialisable


def test_story_24_episodes_and_specials(data):
    eps = data["story"]["episodes"]
    planned = [e for e in eps if e["kind"] == "episode"]
    assert len(planned) == 24
    assert [e["code"] for e in planned][:2] == ["S1E01", "S1E02"]
    assert planned[-1]["code"] == "S7E24"
    assert {e["key"] for e in eps if e["kind"] != "episode"} == {"pilot", "teaser"}
    assert data["story"]["totals"]["seasons"] == 7
    assert len(data["story"]["parvas"]) == 18
    teaser = next(e for e in eps if e["key"] == "teaser")
    assert teaser["exists"] and teaser["shots"] > 0
    assert teaser["route_3d"] + teaser["route_ai"] + teaser["route_unset"] == teaser["shots"]
    s1e01 = next(e for e in planned if e["code"] == "S1E01")
    assert s1e01["exists"] and s1e01["scenes"] >= 1
    # every planned episode maps to at least one parva, and parva->episodes is the inverse
    for e in planned:
        assert e["parvas"], e["code"]
    by_parva = {p["id"]: set(p["episodes"]) for p in data["story"]["parvas"]}
    for e in planned:
        for p in e["parvas"]:
            assert e["code"] in by_parva[p]


def test_concept_targets_722(data):
    c = data["concepts"]
    assert c["total"] == 722
    assert c["con"] == 392 and c["ref"] == 330
    assert len(c["targets"]) == 722
    assert len({t["id"] for t in c["targets"]}) == 722
    specs = [p for p in (REPO / "studio/tools/blender/concept_rebuild/specs").glob("*.py") if not p.stem.startswith("_")]
    assert c["done"] == len([p for p in specs if p.stem in {t["id"] for t in c["targets"]}])
    assert sum(a["con"] + a["ref"] for a in c["per_agent"]) == 722
    assert sum(a["done"] for a in c["per_agent"]) == c["done"]


def test_assets(data):
    a = data["assets"]
    assert a["total_rows"] == len(a["rows"]) > 1000
    assert all(len(r) == len(a["columns"]) for r in a["rows"])
    assert a["megascans"]["picks"] > 2000
    assert {r[11] for r in a["rows"]} <= {"yes", "no", "n/a"}
    assert a["ccby_rows"] > 0


def test_blockers(data):
    b = data["blockers"]
    assert [l["lane"] for l in b["lanes"]] == ["Sai Laptop", "Naveen RTX 5090", "Claude Cloud CPU"]
    ids = {c["id"] for c in b["cards"]}
    for c in b["cards"]:
        assert c["lane"] in {"Sai Laptop", "Naveen RTX 5090", "Claude Cloud CPU"}
        assert c["state"] in {"done", "ready", "blocked"}
        for ref in c["open_blockers"]:
            assert ref in ids
    assert any(c["lane"] == "Naveen RTX 5090" for c in b["cards"])
    assert b["gates"]


def test_qa_absent_and_present(tmp_path):
    assert hub_data.collect_qa(tmp_path)["present"] is False
    d = tmp_path / "tools/studio_hub"
    d.mkdir(parents=True)
    (d / "qa_results.json").write_text(json.dumps([
        {"suite": "a_shots", "id": "x/1", "target": "t", "name": "n", "status": "pass"},
        {"suite": "a_shots", "id": "x/2", "target": "t", "name": "n", "status": "fail", "detail": "d", "patch": "p"},
    ]))
    q = hub_data.collect_qa(tmp_path)
    assert q["present"] and q["fail"] == 1 and q["passed"] == 1
    assert q["suites"][0]["suite"] == "a_shots"


def test_deterministic(html_text):
    again = build_hub.build(REPO)
    assert again.encode("utf-8") == html_text.encode("utf-8")


def test_check_mode(tmp_path):
    out = tmp_path / "dash.html"
    assert build_hub.main(["--out", str(out)]) == 0
    assert build_hub.main(["--out", str(out), "--check"]) == 0
    # a different git stamp alone does not make it stale
    out.write_text(re.sub(r"<!--git-->.*?<!--/git-->", "<!--git--><span>commit 0000000000</span><!--/git-->",
                          out.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
    assert build_hub.main(["--out", str(out), "--check"]) == 0
    out.write_text(out.read_text(encoding="utf-8").replace("Master Production Control", "X", 1), encoding="utf-8")
    assert build_hub.main(["--out", str(out), "--check"]) == 1


class _Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.srcs, self.scripts = [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        for k in ("src", "href"):
            if a.get(k) and tag in ("script", "link", "img", "iframe"):
                self.srcs.append(a[k])
        if tag == "script":
            self.scripts.append(a.get("type", ""))


def test_html_sanity(html_text):
    assert html_text.startswith("<!DOCTYPE html>")
    assert len(html_text.encode("utf-8")) < 3 * 1024 * 1024
    p = _Collect()
    p.feed(html_text)
    assert p.tags.count("html") == 1 and p.tags.count("body") == 1
    assert not [s for s in p.srcs if re.match(r"(https?:)?//", s)], p.srcs
    assert p.srcs == []  # nothing external at all
    assert "application/json" in p.scripts
    assert not re.search(r"<(script|link)[^>]+(src|href)=[\"']?https?:", html_text, re.I)
    assert "fetch(" not in html_text and "XMLHttpRequest" not in html_text
    m = re.search(r'<script type="application/json" id="hub-data">(.*?)</script>', html_text, re.S)
    payload = json.loads(m.group(1))
    assert payload["concepts"]["total"] == 722
    # the embedded JSON cannot close its own <script>
    assert "</" not in m.group(1)



# ------------------------------------------------------------------------------------------- round 2 panels


def test_teaser_board(data):
    t = data["teaser"]
    assert t["present"] and t["totals"]["shots"] == 22 == len(t["shots"])
    assert [s["id"] for s in t["shots"]] == [f"A{i:02d}" for i in range(1, 23)]
    assert {s["act"] for s in t["shots"]} == {a["name"] for a in t["acts"]} and len(t["acts"]) == 4
    assert t["totals"]["route_3d"] + t["totals"]["route_ai"] == 22
    by = {s["id"]: s for s in t["shots"]}
    # moves_map.py (ast): move02 serves A04, A07, A19; A02 is an AI wide with no move
    assert "move02" in by["A04"]["moves"] and "move03" in by["A07"]["moves"] and by["A02"]["moves"] == []
    for s in t["shots"]:
        assert s["state"] in {"blocked", "ready", "done"}
        assert (s["state"] == "blocked") == bool(s["blockers"]), s["id"]
        assert s["qa_total"] == s["qa_pass"] + s["qa_fail"] + s["qa_warn"] + s["qa_skip"]
        assert s["job"] in {j["id"] for j in t["jobs"]} or s["job"] == ""
    assert t["totals"]["blocked"] + t["totals"]["ready"] + t["totals"]["done"] == 22
    assert t["queue_counts"] and sum(t["queue_counts"].values()) == len(t["jobs"])


def test_moves_panel(data):
    m = data["teaser"]["moves"]
    assert [x["id"] for x in m] == [f"move{i:02d}" for i in range(1, 11)]
    assert m[0]["folder"] == "move01_salute" and m[0]["shots"] == ["A03"]
    served = {s for x in m for s in x["shots"]}
    assert served <= {s["id"] for s in data["teaser"]["shots"]}
    for x in m:
        assert x["capture"] in {"not filmed", "folder", "report"}
        assert (x["capture"] == "not filmed") == (x["capture_paths"] == [])
    ck = data["teaser"]["checklist"]
    assert ck["path"].endswith("CHARUCO_CHECKLIST.md") and ck["boxes"] > 0 and ck["sections"]


def test_teaser_degrades(tmp_path):
    t = hub_data.collect_teaser(tmp_path, None)
    assert t["present"] is False and t["shots"] == [] and t["moves"] == [] and t["jobs"] == []
    assert len(t["missing_inputs"]) == 5
    # moves_map without MOVES, a broken render queue: still no exception
    d = tmp_path / "studio/tools/moves_automation"
    d.mkdir(parents=True)
    (d / "moves_map.py").write_text("x = (")
    (d / "render_queue.json").write_text("[1, 2")
    t = hub_data.collect_teaser(tmp_path, [])
    assert t["moves"] == [] and t["jobs"] == []
    # a capture folder in the repo marks its move as filmed
    (d / "moves_map.py").write_text('MOVES = [dict(id="move01", folder="move01_salute", shots=["A03"], checks=[dict(a=1)])]\n')
    (tmp_path / "captures/move01_salute").mkdir(parents=True)
    m = hub_data.collect_teaser(tmp_path, [])["moves"][0]
    assert m["capture"] == "folder" and m["capture_paths"] == ["captures/move01_salute/"] and m["checks"] == 1


def test_qa_v2_generic_suites_and_patches(tmp_path, data):
    d = tmp_path / "tools/studio_hub"
    d.mkdir(parents=True)
    (d / "qa_zz_new.py").write_text('SUITE = "z_new"\nTITLE = "A suite added later"\n')
    (d / "qa_results.json").write_text(json.dumps([
        {"suite": "z_new", "id": "z/1", "target": "t", "name": "n", "status": "fail", "detail": "d", "patch": "P" * 9000},
        {"suite": "z_new", "id": "z/2", "target": "t", "name": "n", "status": "pass", "patch": "only for passing"},
        {"suite": "e_library", "id": "e/1", "target": "t", "name": "n", "status": "warn", "patch": "fix"},
    ]))
    q = hub_data.collect_qa(tmp_path)
    assert [s["suite"] for s in q["suites"]] == ["e_library", "z_new"]
    assert q["suites"][1]["title"] == "A suite added later"
    assert set(q["patches"]) == {"z/1", "e/1"} and len(q["patches"]["z/1"]) < 6200
    assert q["statuses"] == ["fail", "warn", "pass"]
    real = data["qa"]
    if real["present"]:
        fails = {r[1] for r in real["rows"] if r[4] == "fail" and r[6] == "yes"}
        assert fails <= set(real["patches"])


def test_timeline(data):
    tl = data["timeline"]
    assert len(tl["parvas"]) == 18
    keys = {i["key"] for i in tl["items"]}
    assert {"pilot", "teaser"} <= keys and len(keys) == 26
    for i in tl["items"]:
        assert 0 <= i["x0"] < i["x1"] <= 18, i
    teaser = next(i for i in tl["items"] if i["key"] == "teaser")
    assert 7 <= teaser["x0"] < 8  # B08 Karna Parva is the 8th band


def test_html_round2(html_text):
    for frag in ('role="tablist"', 'id="tabbtn-teaser"', 'id="tab-teaser"', 'id="tab-moves"', 'aria-controls="tab-qa"',
                 'role="tabpanel"', 'aria-selected="true"', "timelineSVG", "CHARUCO_CHECKLIST", "hashchange"):
        assert frag in html_text, frag
    # every tab button gets exactly one panel, one tab starts selected
    assert html_text.count('role="tab" ') == html_text.count('role="tabpanel"') == len(build_hub.TABS)
    assert html_text.count('aria-selected="true"') == 1
    # no external scripts or stylesheets of any kind, nothing fetched
    assert not re.search(r"<script[^>]*\bsrc=", html_text, re.I)
    assert not re.search(r"<link[^>]*\bhref=[\"']?(https?:)?//", html_text, re.I)
    assert not re.search(r"""(src|href)\s*=\s*["'`]?(https?:)?//""", html_text, re.I)
    assert len(html_text.encode("utf-8")) < 3 * 1024 * 1024


def _script(html_text):
    return re.findall(r"<script>(.*?)</script>", html_text, re.S)[-1]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_js_syntax(html_text, tmp_path):
    js = tmp_path / "hub.js"
    js.write_text(_script(html_text), encoding="utf-8")
    r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def _jsdom():
    """jsdom's module path: $HUB_JSDOM, or whatever node resolves; None skips the browser smoke test."""
    if not shutil.which("node"):
        return None
    cands = [os.environ.get("HUB_JSDOM", ""), "jsdom", "/tmp/jsdomenv/node_modules/jsdom"]
    for c in cands:
        if c and subprocess.run(["node", "-e", f"require({json.dumps(c)})"], capture_output=True).returncode == 0:
            return c
    return None


SMOKE_JS = r"""
const {JSDOM, VirtualConsole} = require(process.argv[3]);
const html = require("fs").readFileSync(process.argv[2], "utf8");
const errs = [];
function load(hash) {
  const vc = new VirtualConsole();
  vc.on("jsdomError", e => errs.push(String(e && (e.stack || e.message || e))));
  const dom = new JSDOM(html, {runScripts: "dangerously", virtualConsole: vc, url: "file:///x/dashboard.html" + hash});
  dom.window.HTMLElement.prototype.scrollIntoView = function () {};
  return dom;
}
const dom = load(""), w = dom.window, d = w.document, out = {};
const tabs = [...d.querySelectorAll('[role="tab"]')];
for (const t of tabs) {
  t.click();
  const p = d.getElementById(t.getAttribute("aria-controls"));
  if (t.getAttribute("aria-selected") !== "true" || !p.classList.contains("on") || !p.innerHTML.trim()) errs.push("tab " + t.dataset.tab);
  if (tabs.filter(x => x.tabIndex === 0).length !== 1) errs.push("roving " + t.dataset.tab);
}
tabs[0].click(); tabs[0].focus();
tabs[0].dispatchEvent(new w.KeyboardEvent("keydown", {key: "ArrowDown", bubbles: true}));
out.arrow = d.querySelector('[aria-selected="true"]').dataset.tab;
out.cards = d.querySelectorAll("#tab-teaser .shot").length;
out.moves = d.querySelectorAll("#mv-table tbody tr[data-i]").length;
const row = d.querySelector("#qa-rows tbody tr.haspatch") || d.querySelector("#qa-rows tbody tr[data-i]");
if (row) row.click();
out.patch = !!d.querySelector("#qa-patch pre.patch");
out.bars = d.querySelectorAll("#tab-story .tl .it").length;
out.deeplink = load("#teaser:A06").window.document.querySelector('[aria-selected="true"]').dataset.tab;
out.errors = errs;
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(_jsdom() is None, reason="jsdom not available (set HUB_JSDOM to its module path)")
@pytest.mark.parametrize("degraded", [False, True])
def test_browser_smoke(html_text, tmp_path, degraded):
    text = html_text
    if degraded:  # no QA results, no teaser inputs: every tab must still draw without errors
        d = hub_data.collect(REPO)
        d["qa"] = hub_data.collect_qa(tmp_path)
        d["teaser"] = hub_data.collect_teaser(tmp_path, None)
        text = build_hub.render(d)
    page, js = tmp_path / "dash.html", tmp_path / "smoke.js"
    page.write_text(text, encoding="utf-8")
    js.write_text(SMOKE_JS, encoding="utf-8")
    r = subprocess.run(["node", str(js), str(page), _jsdom()], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["errors"] == [], out["errors"]
    assert out["arrow"] == "story" and out["deeplink"] == "teaser" and out["bars"] == 26
    if not degraded:
        assert out["cards"] == 22 and out["moves"] == 10 and out["patch"] is True


def test_packed_tables_round_trip(data):
    """pack() shrinks big tables losslessly: unpacking the embedded rows gives back exactly the collected rows."""
    packed = build_hub.pack(data)
    for k in build_hub.PACKED_TABLES:
        t, p = data[k], packed[k]
        if not t.get("rows"):
            continue
        assert "dict" in p and len(p["dict"]) == len(t["columns"])
        assert any(d is not None for d in p["dict"])
        back = [[p["dict"][i][v] if p["dict"][i] is not None else v for i, v in enumerate(r)] for r in p["rows"]]
        assert back == t["rows"], k
        assert "dict" not in t  # the collected data is not changed
    assert build_hub.pack_table({"columns": ["a"], "rows": []}) == {"columns": ["a"], "rows": []}


def test_dashboard_size_headroom(html_text):
    # the limit is 3 MB; keep a margin so the next wave of QA checks or assets does not turn CI red again
    assert len(html_text.encode("utf-8")) < int(2.5 * 1024 * 1024)
