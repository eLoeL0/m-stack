---
description: View and maintain the persistent import to-do ledger (docs/import-todo.md) — pending imports, in-flight checkpoints, blocked, and done.
---

The single source of truth for **data-import work** on this project is `docs/import-todo.md`.
This command reads and maintains it. Always operate on that file — never invent a parallel list.

**The ledger is bundled PER SOURCE, not per job (restructured 10.07.2026 — IMP-NNN ids dropped for good).**
One entry = one source = the ONE-GO plan to grab **everything** that source offers (analyze its
API/docs/field inventory first, store raw where possible) so we never bulk-reimport — only upkeep.
Never re-introduce per-job ids; new work attaches to its source's existing entry.

`$ARGUMENTS` selects the action (default = `status`):

- **`status`** / **`list`** / _(empty)_ → Read `docs/import-todo.md` and print a **concise** overview:
  a compact table of every source (`source · gain · status · ETA + approach · one-line next action`),
  ordered TODO → IN PROGRESS → BLOCKED → DONE, most-actionable first. Summarize — do not paste the whole file.
  **Lead with an "⏳ AWAITING YOUR GO-AHEAD" group** listing every entry marked ⏳ (proposed, ready,
  waiting only on the user's decision) so the user instantly sees what needs them.
- **`add <description>`** → Identify the SOURCE first. If the ledger already has an entry for that
  source, fold the new datapoints into its **Gain** / **One-go plan** (grab-everything principle).
  Only create a new source entry when the source is genuinely new — and then analyze the source's
  FULL offering (API, docs, field inventory) so the entry covers everything it has, not just the
  datapoint that prompted it. Confirm what you added in one line.
- **`update <source> <note>`** / **`checkpoint <source> <note>`** → Set that entry's **Checkpoint** +
  **Updated** to the new progress; move it between status headings if the status changed.
- **`done <source>`** → Move the entry to the **✅ DONE per-source archive**, recording the outcome and
  where to verify it (DB query, UI page, API route). If upkeep remains, keep a slim upkeep line in TODO.
- **`show <source>`** → Print that one entry in full.

## Entry schema (keep every field present)

```
### <Source name> · <domain / dataset> — <status line, incl. ⏳ / 🐘 / 🟣 markers where relevant>
- **Gain (human):** <what the user-visible product gains, in plain language — e.g. "účtovné závierky = grafy sa naplnia">
- **Coverage (prod, dd.MM.yyyy):** <current verified numbers>
- **One-go plan:** <the grab-EVERYTHING job: endpoints, volume, raw storage, write-path wiring so it never re-runs>
- **Command:** `<exact command incl. env>`  (or "_unwritten_")
- **Approach + ETA:** <local download+parse / direct crawl / proxy import / local GPU parse / internal recompute> · <time> · <key caveat>   ← **MANDATORY on every entry** (even blocked/deferred/done). If unknown, best estimate or `n/a — <reason>`; never omit.
- **Proxy-ETA (N workers):** <ETA at N=25/50/100/200 via the "⚡ Proxy-accelerated ETA model">   ← **MANDATORY**. Per-IP-throttled sources (ARES, notar.sk) get the accelerated ETA; globally-throttled (RPO V1) or un-throttled (RÚZ) sources → `N/A — <reason>`.
- **UI:** <existing section(s) it populates> · **New UI:** no / 🟣 <what's needed — a 🟣 triggers the 🎨 "Build UI for it" protocol at the top of the ledger>
- **Upkeep after:** <what recurs once the one-go is done — NOTE: nightly is MANUAL-only since 10.07.2026>
- **Checkpoint:** <last progress, or "none">
- **Blockers:** <if any>
- **Memory:** [[slug]] links
- **Updated:** dd.MM.yyyy
```

Status legend: 🔴 TODO · 🟡 IN PROGRESS · ⛔ BLOCKED/DEFERRED · ✅ DONE · ⏳ awaits user go-ahead (a TODO sub-state — add the ⏳ to the Status line of any import that is proposed/ready and waiting only on the user).

## Maintenance rules — apply in EVERY session, not only when this command is invoked

> **GUARANTEE — proposed imports awaiting a go-ahead are ALWAYS filed.** The moment you propose any
> new import, backfill, or run that needs the user's "go" (including ones already coded and smoke-tested),
> write it to `docs/import-todo.md` in the SAME response in which you propose it — never leave a
> proposed/awaiting-go import only in chat. Mark its **Status** with `⏳ awaits go`. If you mention it to
> the user, it must already be in the ledger. This applies to every session, invoked or not.

1. **Identify or propose a new import** (a backfill/sync/dump to run later, or one awaiting "go") → file it immediately, in the same turn, **into its source's entry** (or a new source entry with the full-offering analysis), with `⏳ awaits go` on the status line when it's waiting on the user.
2. **Make progress / hit a checkpoint** on an import → update its **Checkpoint** + **Updated** fields.
3. **Finish a source's one-go** → move the entry to the **✅ DONE per-source archive** with the verification location (DB query, UI page, API route); keep remaining upkeep as a slim TODO line.
4. Convert relative dates to absolute, Europe/Bratislava. Never duplicate an entry. Keep it factual;
   link the script(s) and the matching `project_*` memory slug.
5. **Always include an ETA** on every entry and in the status table — never leave it blank. Use a best
   estimate or `n/a — <reason>` when truly unknown, and refine it as you learn more.
   - **And a `Proxy-ETA (N workers)`** line, computed with the "⚡ Proxy-accelerated ETA model" at the top
     of `docs/import-todo.md` (`ETA(N) ≈ total_requests / (N × 0,23 req/s)`, break-even ~30 workers). For
     globally-throttled (RPO) or un-throttled (RÚZ) sources write `N/A — <reason>` — proxies don't help
     there. Lets the user compare the single-IP ETA against running it through `lib/net`.
6. For any genuinely long-running import (multi-hour), also mirror it into a `project_*` memory so it
   survives context loss — the ledger and memory should agree.

Do not push or commit unless the user asks (per the project git rules). Editing `docs/import-todo.md`
locally is always fine.
