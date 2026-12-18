"""Daily activity log for the Mahabharat studio (study 025: goals as daily activities).
Plain Python 3, no installs. Data lives in a CSV next to the script unless --log is given.

  python daily_log.py add rig "Arjuna bow draw blocking, 40 min"   # log today's activity
  python daily_log.py add layout "S08 rig test" --date 2026-12-12
  python daily_log.py status                                       # streaks per track, last 7 days grid
  python daily_log.py week > weekly_review.md                      # review stub for the week

Tracks come from the pipeline (edit TRACKS). One row per activity; the goal is "did I touch it today",
not hours. Side quest of the week: subject + our niche + one constraint (see quests.md).
"""
import argparse, csv, datetime as dt, os, sys
from collections import defaultdict

TRACKS = ["story", "layout", "model", "rig", "anim", "fx2d", "light", "voice", "edit", "learn"]
HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def streak(days, today):
    n, d = 0, today
    while d.isoformat() in days:
        n, d = n + 1, d - dt.timedelta(days=1)
    return n


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--log", default=os.path.join(HERE, "daily_log.csv"))
    p.add_argument("--today", default=dt.date.today().isoformat())
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("track", choices=TRACKS); a.add_argument("note"); a.add_argument("--date")
    sub.add_parser("status"); sub.add_parser("week")
    o = p.parse_args(argv)
    today = dt.date.fromisoformat(o.today)
    rows = load(o.log)

    if o.cmd == "add":
        new = not os.path.exists(o.log)
        with open(o.log, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["date", "track", "note"])
            w.writerow([o.date or today.isoformat(), o.track, o.note])
        print("logged", o.track)
        return

    by = defaultdict(set)
    for r in rows:
        by[r["track"]].add(r["date"])
    last7 = [(today - dt.timedelta(days=i)) for i in range(6, -1, -1)]

    if o.cmd == "status":
        print("track   streak  " + " ".join(d.strftime("%a")[:2] for d in last7))
        for t in TRACKS:
            grid = " ".join("##" if d.isoformat() in by[t] else ".." for d in last7)
            print(f"{t:<7} {streak(by[t], today):>6}  {grid}")
        any_today = any(today.isoformat() in by[t] for t in TRACKS)
        print("today:", "done" if any_today else "NOT YET - one small activity counts")
    else:
        start = last7[0].isoformat()
        week = [r for r in rows if r["date"] >= start]
        print(f"# Weekly review {start} to {today.isoformat()}\n")
        print(f"Days with any activity: {len({r['date'] for r in week})}/7\n")
        for t in TRACKS:
            items = [r for r in week if r["track"] == t]
            if items:
                print(f"## {t} ({len(items)})")
                for r in items:
                    print(f"- {r['date']}: {r['note']}")
                print()
        print("## Adjust\n- Goal still right?\n- Side quest next week (subject + niche + constraint):\n- Shown to someone for feedback:")


if __name__ == "__main__":
    main(sys.argv[1:])
