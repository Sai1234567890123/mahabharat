import json
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import qa_prompts  # noqa: E402
from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO  # noqa: E402

EP = "studio/episodes/ep_t"
SHOTS = [("A01", 4, "11600-11610", "canon"), ("A02", 5, "-", "added")]
CANON_DEFS = ("Verdicts:\n\n- **canon**: in the text.\n- **dramatised**: staged.\n- **added**: ours.\n"
              "- **changed**: different.\n\n")


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def make_ep(repo, folder=EP, shots=SHOTS, source="Ganguli (mahabharat-research/source/B08-karna.txt) lines 11500-11700",
            frame=None, motion=None, shots_md=None, canon=None):
    write(repo, f"{folder}/shots.json", json.dumps({
        "title": "T", "source": source,
        "shots": [{"id": i, "dur": d, "motion": [f"0-{d}s: thing."], "canon": {"lines": l, "verdict": v}}
                  for i, d, l, v in shots]}))
    write(repo, f"{folder}/frame_prompts.md", frame if frame is not None else
          "# frames\n\n" + "".join(f"## {i} ({d} s)\n\ntext\n\n" for i, d, _, _ in shots))
    write(repo, f"{folder}/motion_prompts.md", motion if motion is not None else
          "# motion\n\nRender each at 5 to 8 s.\n\n" + "".join(
              f"## {i}\n\n```\nImage-to-video, {max(d, 5)} seconds.\n0-{d}s: thing.\n```\n\n" for i, d, _, _ in shots))
    write(repo, f"{folder}/shots.md", shots_md if shots_md is not None else
          "# cards\n\nSource B08-karna.txt\n\n| Shot | In | Dur |\n|---|---|---|\n"
          + "".join(f"| {i} | 0:00 | {d} s |\n" for i, d, _, _ in shots))
    write(repo, f"{folder}/canon_check.md", canon if canon is not None else
          "# canon\n\n`B08-karna.txt`\n\n" + CANON_DEFS + "| Shot | What | Ganguli lines | Verdict | Note |\n|---|---|---|---|---|\n"
          + "".join(f"| {i} | x | {'(none)' if l == '-' else l} | {v} | n |\n" for i, _, l, v in shots))


def by_id(checks):
    return {c.id: c for c in checks}


def test_clean_episode_passes(tmp_path):
    make_ep(tmp_path)
    res = qa_prompts.run(tmp_path)
    assert all(isinstance(c, Check) for c in res)
    assert {c.status for c in res} == {PASS}, [(c.id, c.detail) for c in res if c.status != PASS]
    assert len({c.id for c in res}) == len(res)
    assert res == sorted(res, key=lambda c: c.id)


def test_missing_and_unknown_prompt_entries(tmp_path):
    make_ep(tmp_path, frame="# f\n\n## A01 (4 s)\n\nsee A07\n\n## A03 (4 s)\n\nx\n")
    ids = by_id(qa_prompts.run(tmp_path))
    assert ids["f_prompts/ep_t/frame_prompts/coverage/A02"].status == FAIL
    assert ids["f_prompts/ep_t/frame_prompts/coverage/A03"].status == FAIL
    assert ids["f_prompts/ep_t/frame_prompts/stray_ids"].status == FAIL and "A07" in ids["f_prompts/ep_t/frame_prompts/stray_ids"].detail


def test_duration_mismatches(tmp_path):
    make_ep(tmp_path,
            frame="## A01 (6 s)\n\nx\n\n## A02 (5 s)\n\nx\n",
            motion="## A01\n\n```\nImage-to-video, 3 seconds.\n0-3s: x.\n```\n\n## A02\n\n```\nImage-to-video, 5 seconds.\n0-5s: x.\n```\n",
            shots_md="| Shot | Dur |\n|---|---|\n| A01 | 4 s |\n| A02 | 7 s |\n")
    ids = by_id(qa_prompts.run(tmp_path))
    c = ids["f_prompts/ep_t/frame_prompts/dur/A01"]
    assert c.status == FAIL and "+## A01 (4 s)" in c.patch
    assert ids["f_prompts/ep_t/motion_prompts/render_len/A01"].status == FAIL
    assert ids["f_prompts/ep_t/motion_prompts/beats/A01"].status == WARN
    assert ids["f_prompts/ep_t/shots_md/dur/A02"].status == FAIL


def test_canon_verdict_and_lines_vs_json(tmp_path):
    canon = ("B08-karna.txt\n\n" + CANON_DEFS + "| Shot | What | Ganguli lines | Verdict |\n|---|---|---|---|\n"
             "| A01 | x | 11600-11612 | dramatised |\n| A02 | x | (none) | **added** |\n")
    make_ep(tmp_path, canon=canon)
    ids = by_id(qa_prompts.run(tmp_path))
    assert ids["f_prompts/ep_t/canon_check/verdict_vs_json/A01"].status == FAIL
    assert ids["f_prompts/ep_t/canon_check/lines_vs_json/A01"].status == WARN
    assert ids["f_prompts/ep_t/canon_check/verdict_vs_json/A01"] is not None


def test_bad_verdict_word_and_missing_canon(tmp_path):
    canon = (CANON_DEFS + "| Shot | Ganguli lines | Verdict |\n|---|---|---|\n| A01 | 11600-11610 | canon |\n| A02 | - | invented |\n")
    make_ep(tmp_path, canon=canon)
    make_ep(tmp_path, folder="studio/episodes/ep_u", canon="")
    (tmp_path / "studio/episodes/ep_u/canon_check.md").unlink()
    res = qa_prompts.run(tmp_path)
    ids = by_id(res)
    v = [c for c in res if c.id.endswith("/verdicts") and "ep_t" in c.id][0]
    assert v.status == FAIL and "invented" in v.detail
    assert ids["f_prompts/ep_u/canon_check"].status == FAIL


def test_scene_level_canon_and_declared_range(tmp_path):
    root = "studio/episodes/s9"
    write(tmp_path, f"{root}/canon_check.md", "B01-adi.txt\n\n" + CANON_DEFS
          + "| Sc | Title | Ganguli lines | Verdict |\n|---|---|---|---|\n"
          "| 01 | a | 100-200 | canon |\n| 02 | b | 200-300 (B01C002) | canon + added |\n| 03 | c | 300-400 | dramatised |\n")
    make_ep(tmp_path, folder=f"{root}/sc01", source="Ganguli (B01-adi.txt) lines 100-250",
            shots=[("S01", 4, "110-150", "canon"), ("S02", 5, "240-260", "canon"), ("S03", 4, "900-910", "canon")],
            shots_md="# Scenes 01–01: cards\n\nB01-adi.txt\n\n| Shot | Dur |\n|---|---|\n| S01 | 4 s |\n| S02 | 5 s |\n| S03 | 4 s |\n",
            canon="")
    (tmp_path / f"{root}/sc01/canon_check.md").unlink()
    ids = by_id(qa_prompts.run(tmp_path))
    assert ids["f_prompts/s9/sc01/canon_check/scene_cover/S03"].status == FAIL
    assert ids["f_prompts/s9/sc01/canon_check/declared_scenes/S02"].status == WARN
    assert ids["f_prompts/s9/sc01/source/range/S02"].status == WARN
    v = ids["f_prompts/canon_check/studio/episodes/s9/canon_check.md/verdicts"]
    assert v.status == PASS  # "canon + added" is two known verdicts
    s = ids["f_prompts/canon_check/studio/episodes/s9/canon_check.md/scenes_with_shots"]
    assert s.status == WARN and "03" in s.detail


def test_wrong_source_file_named(tmp_path):
    make_ep(tmp_path, shots_md="Canon lines in B01-adi.txt\n\n| Shot | Dur |\n|---|---|\n| A01 | 4 s |\n| A02 | 5 s |\n")
    c = by_id(qa_prompts.run(tmp_path))["f_prompts/ep_t/source/file"]
    assert c.status == FAIL and "B01-adi.txt" in c.detail


def test_archive_and_missing_optional_files(tmp_path):
    make_ep(tmp_path, folder="studio/episodes/archive/old")
    write(tmp_path, f"{EP}/shots.json", json.dumps({"shots": [{"id": "A01", "dur": 4}]}))
    write(tmp_path, f"{EP}/shots.md", "| Shot | Dur |\n|---|---|\n| A01 | 4 s |\n")
    res = qa_prompts.run(tmp_path)
    assert not [c for c in res if "archive" in c.id]
    ids = by_id(res)
    assert ids["f_prompts/ep_t/frame_prompts"].status == SKIP
    assert ids["f_prompts/ep_t/motion_prompts"].status == SKIP


def test_no_episodes_skips(tmp_path):
    assert [c.status for c in qa_prompts.run(tmp_path)] == [SKIP]


def test_real_repo_smoke():
    res = qa_prompts.run(REPO)
    assert res and all(c.suite == "f_prompts" for c in res)
    assert len({c.id for c in res}) == len(res)
    assert [c.to_dict() for c in res] == [c.to_dict() for c in qa_prompts.run(REPO)]
