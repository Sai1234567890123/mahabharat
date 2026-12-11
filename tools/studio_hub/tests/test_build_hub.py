"""Tests for the Master Production Control Dashboard (collect() on the real repo, determinism, HTML sanity).

    python3 -m pytest tools/studio_hub/tests/test_build_hub.py -q
"""
from __future__ import annotations

import json
import re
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
    for k in ("story", "concepts", "assets", "blockers", "qa", "prs"):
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

