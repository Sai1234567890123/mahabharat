---
name: sai-update-cadence
description: During long renders or runs, sai wants a short progress update in the thread every 5 minutes (said 2026-11-20)
metadata:
  type: feedback
  modified: 2026-11-20T14:40:00.218Z
---

On 2026-11-20, during a 70-minute free render of the A06 look test, sai asked "why that much time what is process what are u doing" and then "give updates every 5 minutes".

**Why:** sai cannot see work in progress; long silences read as stuck or wasted time.
**How to apply:** For any job longer than about 10 minutes (renders, GPU runs), tell sai up front how long it will take and why, then post a one-line update every 5 minutes (frames done, time left). Use send_later reminders, not a sleep loop. Related: [[arjuna-karna-battle-studio]].
