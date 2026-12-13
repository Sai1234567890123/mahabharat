# Cost and safety rules for cloud work

Written after the October 12 test runs, where unplanned snapshot transfers used about [removed] of credits (see "What happened" at the end). These rules apply to Claude Code sessions and to anyone running scripts on this project.

## Rules

1. **Estimate before billing.** Before any step that costs money (VM start, GPU run, snapshot, disk copy, video or image batch), state the resource, the hourly or per-unit rate from the console, the expected duration, and the expected total. Wait for Sai's go in his own words.
2. **No cross-zone or cross-region snapshot restores without approval.** Restoring a snapshot into another zone copies the data first, and the copy is billed even if the VM then fails to start. One restore attempt in one named zone is the most that can be run on a single go.
3. **Never scan many zones in a loop.** Try the existing VM in its own zone first. If it has no capacity, stop and ask, instead of searching other zones.
4. **Keep snapshots single-region.** Create snapshots with a single-region storage location (for example `us-central1`) so that downloads inside that region are cheaper than multi-regional ones.
5. **One billed step at a time.** No parallel retries. After each attempt, report what it cost before the next one starts.
6. **Stop what was started.** Every VM that is started for a run is stopped when the run ends or fails, and the stop is confirmed in the listing.
7. **Delete nothing that wasn't created for the current task,** and delete test resources only after Sai names them.
8. **Report leftovers.** After any run, list VMs, disks, snapshots and static IPs, and say what each costs per month.
9. **Spending checks.** Look at Billing → Reports (group by SKU) after any session with GPU or snapshot work.

## Budget alerts (Sai sets these in the console)

1. Billing → Budgets & alerts → Create budget.
2. Scope: this billing account, all services.
3. Amount: choose a monthly cap you are comfortable with, in rupees. Check the remaining credit balance under Billing → Credits first.
4. Alert thresholds: 50%, 75%, 90%, 100%.
5. Notifications: email to Sai.

A budget alert does not stop spending by itself. It only warns.

## Rough unit costs to use in estimates

These are estimates. Confirm against the console before relying on them.

| Item | Rate |
|---|---|
| L4 GPU VM (g2-standard-8) | about [removed]/hour |
| A100 40GB VM (a2-highgpu-1g) | about [removed]/hour in us-central1, about [removed]/hour in asia-southeast1 (console quotes) |
| Persistent disk (balanced) | about [removed] per GB per month |
| Snapshot data transfer | billed per GB when copied across zones or regions; expect cents per GB |

## What happened (October 12, 2026)

- Goal: run TRELLIS.2 at the highest resolution after the L4 had no capacity in us-central1-a.
- Action: snapshots of a 150 GB disk (37 GB used) were restored in about 14 zones, several times over, searching for a free L4.
- Result: about 1,059 GiB of snapshot download and 229 GiB of North America to Europe transfer were billed, about [removed] (roughly [removed]) in credits, for runs that mostly never started.
- Fix: rules 2 to 5 above.
