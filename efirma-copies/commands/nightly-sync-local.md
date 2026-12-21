---
description: Run the local nightly ARES sync via the parallel lane orchestrator, with adaptive monitoring, ETA, and post-run row-count + failed-queue verification
---

Spawn `pnpm tsx scripts/_local-nightly-sync.ts $ARGUMENTS` and drive it to completion. The orchestrator schedules 27 jobs across three lanes (`db` cap 1, `net` cap 2, `cz-write` cap 1) and writes `.local-sync/state.json` + `.local-sync/summary.txt` after every transition. Target wall time: ~1h45m–2h30m (vs 5h12m sequential baseline). Read `.cursor/rules/safemode.mdc` for the preflight mental model. Do not ask questions — make decisions, note them.

## 1. Preflight (safemode-style)

- Confirm no other heavy job is running by listing OS processes for: `tsx scripts/_local-nightly-sync.ts`, `pnpm sync:*`, `pnpm sk:*`, `pnpm cz:*`, `pnpm financials:worker`, `pnpm tsx scripts/precache-sk-ondemand.ts`. If any exists, STOP and report.
- Confirm `DATABASE_URL` is set in `.env.local` (read header only, never print value).
- If `.local-sync/state.json` shows `remaining > 0` from a prior run, ask whether to **resume** (forward `--only=<unfinished-csv>` to the orchestrator) or **start fresh** (delete the directory).
- Snapshot pre-run row counts and store them as `RUN_START` plus a JSON object you'll diff against in §6. Tables: `public.subjekty_all`, `public.osoby_all`, `sanctions.matches`, `sk.debtors`, `public.financni_vykazy_all`, `public.borrowings_all`. Also count `failed_entity_queue` by resolved=true vs resolved=false.

## 2. Spawn

Run `pnpm tsx scripts/_local-nightly-sync.ts $ARGUMENTS` as a **background task**. Capture the bash id. Print start time and rough ETA bracket (1h45m–2h30m for a full run; less if `--only=` was passed).

## 3. Arm a Monitor

Watch `.local-sync/summary.txt` with a persistent Monitor whose filter matches: `STARTING|OK in|FAILED|TIMEOUT|SKIPPED|Run finished|Run started|fatal`. Every event re-reads `state.json`, recomputes ETA per §5, and surfaces one short line to the user (running list, done count, ETA).

## 4. Adaptive sleep cadence (Monitor is the primary driver — these are fallbacks)

- **0–5 min elapsed**: Monitor only, no `ScheduleWakeup`.
- **5–60 min elapsed**: `ScheduleWakeup` 1200 s fallback (in case Monitor stalls).
- **60–180 min elapsed**: `ScheduleWakeup` 1800 s fallback.
- **180+ min elapsed**: `ScheduleWakeup` 3600 s fallback. If past 4h, warn the user — baseline was 5h12m strictly serial, so >4h with `net=2` is anomalous.

On every wake/event: re-read `state.json`, recompute ETA, emit one terse line.

## 5. Adaptive ETA

```
weight(j) = j.kind == "db"    ? 3
          : j.kind == "mixed" ? 2
          :                     1   // net

spent  = Σ weight(j) for j in completed (ok | failed | timeout | skipped)
remain = Σ weight(j) for j in (pending ∪ running)
eta_ms = elapsed_ms × remain / max(spent, 1)
```

The orchestrator itself writes `etaMs` + `etaIso` into `state.json` using this same formula — you can read it directly instead of recomputing. Weighting matters because db-bound jobs cost ~3× a net-bound one; naïve `elapsed/done × remaining` over-promises while heavy reconciles are still pending.

## 6. On orchestrator exit (`Run finished` or `fatal` token; or background task completion)

Run all of these, in order:

### 6.1 Summary line
`ok=N failed=N timeout=N skipped=N total=27 wall=Xh Ym`.

### 6.2 Row-delta verification
Compare post-run counts against the §1 pre-run snapshot. Use `pnpm tsx -e "..."` or a tiny script for the query. The full statement:

```sql
SELECT 'subjekty_all'       AS t, count(*) FROM public.subjekty_all
UNION ALL SELECT 'osoby_all',           count(*) FROM public.osoby_all
UNION ALL SELECT 'sanctions.matches',   count(*) FROM sanctions.matches
UNION ALL SELECT 'sk.debtors',          count(*) FROM sk.debtors
UNION ALL SELECT 'financni_vykazy_all', count(*) FROM public.financni_vykazy_all
UNION ALL SELECT 'borrowings_all',      count(*) FROM public.borrowings_all;
```

Flag any non-optional write job whose `rowDelta` in `state.json` shows `delta=0` across **all** its declared `writeTables` — that suggests the script ran but wrote nothing (upstream source broken or zero deltas legitimate; surface for review).

### 6.3 Failed-job triage
For each `status == "failed"` job in `state.json`, read the last 80 lines of `.local-sync/<job>.log` and summarise the root cause in one sentence each.

### 6.4 `failed_entity_queue` invariant check — HARD STOP if (b) ≠ 0

```sql
-- (a) Pending unresolved created during this run (information only):
SELECT count(*) FROM failed_entity_queue
WHERE resolved = false AND first_seen > $RUN_START;

-- (b) HARD INVARIANT — resolved rows with any next_retry still scheduled MUST be 0.
-- A non-zero result means a writer flipped resolved=true while a slot still had work scheduled.
SELECT count(*) FROM failed_entity_queue
WHERE resolved = true
  AND ( ares_base_next_retry IS NOT NULL
     OR cz_isir_next_retry IS NOT NULL
     OR cz_smlouvy_next_retry IS NOT NULL
     OR cz_dotace_next_retry IS NOT NULL
     OR cz_ubo_next_retry IS NOT NULL
     OR cz_justice_ocr_next_retry IS NOT NULL
     OR rpo_next_retry IS NOT NULL
     OR sk_financials_next_retry IS NOT NULL
     OR sk_employees_next_retry IS NOT NULL
     OR sk_rpvs_next_retry IS NOT NULL
     OR sk_uctovne_polozky_next_retry IS NOT NULL
     OR sk_orsr_next_retry IS NOT NULL
     OR sk_courts_next_retry IS NOT NULL
     OR sk_crz_next_retry IS NOT NULL
     OR sk_insolvency_next_retry IS NOT NULL );

-- (c) Slot retry-count ceiling (informational):
SELECT count(*) FROM failed_entity_queue
WHERE resolved = false
  AND GREATEST(
    ares_base_retry_count, cz_isir_retry_count, cz_smlouvy_retry_count,
    cz_dotace_retry_count, cz_ubo_retry_count, cz_justice_ocr_retry_count,
    rpo_retry_count, sk_financials_retry_count, sk_employees_retry_count,
    sk_rpvs_retry_count, sk_uctovne_polozky_retry_count, sk_orsr_retry_count,
    sk_courts_retry_count, sk_crz_retry_count, sk_insolvency_retry_count
  ) >= 10;
```

**Query (b) MUST return 0.** Any other value is a hard stop — STOP using the orchestrator until investigated and surface this as the first ACTION REQUIRED item.

### 6.5 POST-BUILD REPORT (plain-language)

Write a summary aimed at a non-technical reader (10-year-old level per `CLAUDE.md`'s clarity rule). Use full words, no abbreviations. Cover:

- **How long it took** — total wall time, plus the slowest two jobs and how long each took.
- **How many jobs ran cleanly** — `ok` count out of total, plus a one-line note on any failures or timeouts.
- **What changed in the database** — row deltas in plain numbers (e.g. "12 new Czech insolvency events", "97 new Slovak companies").
- **What to do next** — point at any failed log, any data-source issue, any obvious follow-up.

### 6.6 ACTION REQUIRED (uppercase section header; only emit lines that apply)

1. **IF QUERY (b) ABOVE RETURNED A VALUE > 0** — Stop using the orchestrator. Send the number and I will fix the queue-corruption bug. Do not run the nightly again until resolved.
2. **IF A NON-OPTIONAL JOB FAILED OR TIMED OUT** — Open `.local-sync\<job-name>.log` in any text editor. Skim the last ~80 lines for "Error:", "FAILED", "TypeError:" or red lines. Send me those lines.
3. **IF A WRITE-JOB'S ROW DELTA IS 0 ACROSS ALL ITS writeTables FOR 2+ CONSECUTIVE RUNS** — Likely the upstream source is broken (rate-limited, schema-changed, auth-expired). Mention which job and I will profile it with `--profile`.
4. **IF TOTAL WALL TIME WAS OVER 4 HOURS** — Neon is throttling, or local network is degraded. Tell me; I will profile the slow jobs.
5. **IF YOU WANT THIS TO RUN ON A SCHEDULE** — Ask me and I will write a Windows Task Scheduler entry pointing at this orchestrator.

If none apply, omit the section entirely.

## Rules

- Never kill the orchestrator from this command — only observe and report.
- Optional-job timeouts are informational, not failures.
- Verification SQL is read-only; never write to `failed_entity_queue`, `sanctions.matches`, or any data table from this command.
- If `$ARGUMENTS` contains `--only=…` / `--skip=…`, forward verbatim to the orchestrator.
- The orchestrator is idempotent at the row level (all writers use `INSERT … ON CONFLICT`), but two simultaneous runs of the *orchestrator itself* are not — preflight in §1 catches this.
