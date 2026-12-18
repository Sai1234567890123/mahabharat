Demonstrates study 064's "answer the viewer's objection in the first 15 seconds" rule as a free check on the teaser "The Anjalika" (ep01_arjuna_vs_karna, shots A01-A04 fall inside 0-15 s).

# 064 first-15-seconds hook audit (from Bad Decisions Podcast #70 with Andrew Price)

Andrew Price's post-mortem of a failed launch: the opening did not answer the viewer's main doubt quickly enough.
For a 90 s teaser on YouTube the doubt is "who are these people and why should I care?". This demo reads our
`shots.json`, lays out what plays in the first N seconds, and flags gaps.

## Files

- `hook_audit.py`: pure Python 3, no Blender. Reads any of our episode `shots.json` files (list under `shots`,
  each with `id`, `dur`, `beat`, `chars`, `sound`, `action`). Writes a Markdown report.
- `hook_rules.md`: the five checks and three options for adding words to the teaser opening.

## Run (Windows render PC)

```
cd C:\Users\dharm\MahabharatBuild
python youtube-study\demos\064_first_15s_hook_audit\hook_audit.py studio\episodes\ep01_arjuna_vs_karna\shots.json --window 15 --out youtube-study\demos\064_first_15s_hook_audit\teaser_hook_report.md
```

## What it checks (for the window, default 15 s)

1. A `hook` beat starts at 0 s.
2. Both rivals (`@arjuna*` and `@karna`) are on screen inside the window.
3. Any spoken line or on-screen text inside the window (looks for quotes, "VO", "title card", "on-screen text" or "says" in `sound`).
4. No single shot longer than 5 s inside the window (pace).
5. A sound change between consecutive shots (contrast).

Expected on the current teaser: checks 1, 2, 4, 5 pass; check 3 fails (first words are Karna's optional line in
A17 at about 66 s). That failure is the decision for sai, not a bug.

## Not done here

Tested here against the repo copy of the teaser shots.json (result as expected above: 4 PASS, words FAIL, first words A17 at 66 s). It changes no project file.
