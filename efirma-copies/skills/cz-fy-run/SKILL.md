---
name: cz-fy-run
description: Use when the owner says "run fy23", "run fy2023", "do the CZ balances for <year>", or asks to import, fill, repair or audit the Czech financial statements (balance sheet A / VK / CZ and the P&L) of one financial year in cz.financni_vykazy. Runs that year to the highest coverage and accuracy the owner's rules allow — free sources first, Gemini only inside an owner allowance, a blind audit at the end.
---

# CZ financial-year run — `run fy<YY>`

Written 18.11.2026 from the FY2024 and FY2025 runs (27.09–17.11.2026: two import sessions and one
overseer session, about 7 weeks for FY2024). Each rule below cost real time or a wrong published value
when it was missing. The reason and the evidence for each rule are in `references/traps.md`.

`Y` = the target year (for `run fy23`, Y = 2023). `Y+1` = the next year (2024), `Y−1` = the year before (2022).

## Files of this skill

| File | Read it |
|---|---|
| `references/traps.md` | **Before Phase 0, in full.** Every trap with its fix and evidence. |
| `references/commands.md` | Exact commands per phase, box folders, and the year literals to change. |
| `references/gates-and-holds.md` | The checks every value passes before a write, the writer contract, and test cases. |
| `references/readers-and-money.md` | Readers (XML, ladder, Luna, Gemini, Opus), accuracy, cost, rate limits, the Gemini allowance. |
| `references/audit.md` | The 300-firm blind audit (the end test) and the acceptance tests. |
| `references/audit-kit/` | The 04.11.2026 audit scripts and the blind reader and verifier briefs, ready to copy. |

## Endstate — what "done" means

1. Every reachable firm with a year-Y filing shows A, VK and CZ exactly as its own filing prints them:
   the current column, whole CZK, the right firm, the right period.
2. **Wrong values: 0** in a seeded blind audit of 300 firm-years (rule of three: below 1 % at 95 %).
   Every error class that the audit finds gets a full sweep, not a one-firm fix.
3. Coverage reaches the ceiling of the printed-only rule, and the "sources exhausted" checklist
   (Phase 9) is all ✓.
4. Money: 0 € except Gemini inside the owner's allowance.
5. Logged in the same change-set: the legal risk register, `docs/import-todo.md`, the run DECISIONS file,
   memory, a final report.

## Owner rules — binding

Do not ask about these again. Do not offer to change rule 1 unless the owner raises it.

1. **A figure only where the filing prints it.** A blank line stays NULL. No calculated VK or CZ. No blank
   stored as 0. Store a 0 only where the line prints 0. For P&L zeros, store 0 only where the XML's own
   sums prove it (`provenZeros`). Owner decisions: 14.10, 12.11, 16.11 02:14 and 17.11 22:26. The owner
   refused a change twice.
2. **XML first.** If the XML passes `xmlCompletesFiling`, take the XML alone. If it fails, take every
   attachment. Never PDF-parse a firm whose XML was not tried. Owner decisions 18.09 and 11.10.
3. **Dissolved firms are excluded.** Owner decisions 12.09 and 16.10. Filter `aktivny IS NOT FALSE` at the
   batch picker AND at the save. To remove rows, use the test `aktivny = false AND datum_zaniku IS NOT NULL`.
4. **The year is the year in which the period ENDS.** A period 1.4.2023–31.3.2024 is FY2024.
5. **A foreign-currency filing stays blank** (owner, 22.10). Never convert it.
6. **Negative totals.**
   - A negative CZ printed by the filer is stored. Both sessions have followed this rule since 06.11
     (about 7 200 rows).
   - A negative A in the filer's XML is stored as filed, with a caveat, and kept out of the score and
     the screener (LR-038, closed 29.09.2026).
   - A negative A read from a PDF is held. The ladder refuses `negative-total`, and both sessions held
     these reads.
7. **Verified, reversible data fixes need no approval** (owner, 14.10). Ask first only for: money, a legal
   or commercial risk, a table delete, or overwriting a filled value with an unverified one.
8. **Production writes run on the box only** (owner, 23.09). No heavy box work 02:15–07:00. Read-only
   checks and small fill-only writes are allowed in that window (owner, 25.10).
9. **justice.cz:** at least 3 s between requests on each stream. Fetch direct, not through proxies: the
   proxy run of 18.09 ruined the worklist.
10. **Jev is off** (owner, 05.10: "ignore jev").
11. **Gemini is allowed, but only inside an allowance in € that the owner gives** before the first paid
    call (Phase 0.4). Never spend above it. Ask again before you go above it.
12. **Take every timestamp from `date`.** Never type a clock time.

## Roles

- **This session = the run boss.** It owns the plan, every write, the gates and the reports.
- **Readers:** subagents (Opus 5.5) for blind page reads. Max 3 in flight. Brief them with
  `references/audit-kit/READER-BRIEF.md` (full statement) or the balance brief in
  `references/gates-and-holds.md` (A / VK / CZ only).
- **Independent check:** the Phase 10 audit uses fresh blind readers that never see stored values.
- If the owner runs a second session for the same year, agree a no-touch list per session
  (`~/luna<YY>/exclude-<session>.txt`). Relay facts only, never decisions.

## Phase 0 — preflight (read-only, about 1 h, allowed at any time)

1. Read `references/traps.md` in full, then memory `index-cz-data.md` and `cz-claude-audit-2026-10-29.md`.
2. Make sure that nothing else uses the shared readers. The siblings share one ChatGPT login (about
   100 Luna calls per minute for the account) and one Google project. On the box, check `ps` for
   `luna_arm`, `lunabal`, `codex` and `gemini-arm` (commands.md §0).
3. Measure the start state (commands.md §0):
   - rows for Y−1, Y and Y+1;
   - filings in the index for Y, by route (tax-office XML or PDF);
   - free disk on `/home` (at least 150 GB);
   - `~/paid-tools/check.py --dry`.
   - Measured for FY2023 on 18.11.2026 03:50: 301 rows (275 full). The frozen index lists 437 065 firms
     with 498 888 filings, and 236 016 firms filed through the tax office (free XML). 0 of 60 sampled
     firms have a 2023 folder in the PDF store, so nearly every file must be downloaded.
4. **Ask the owner, in ONE AskUserQuestion, only these three questions:**
   - **a. Gemini allowance for FY<YY>, in €.** Facts:
     - FY2024 spent 258,79 € (box `~/luna24/gemini-ledger.jsonl`) on a pool of 511 664 filings, Luna first.
     - Gemini costs 0,0022–0,0044 € a document.
     - Give the size of the year-Y PDF pool from step 3.
     - Recommend a pilot cap (for example 10 €), then the projection that the pilot measured, before more.
   - **b. The prior-column source.** Facts:
     - Each Y+1 filing prints year Y as its prior column. For FY2023 that is about 290 000 FY2024 XML filings,
       an estimate from a 0,3 % sample.
     - This is open owner question C1 (`docs/coverage/2026-11-01-cz-sk-parity.md`).
     - Precedents: 07.11, values on existing rows only (held-out check 99,4–99,7 % equal); 08.11, new rows
       "no"; 14.11, new rows only with two blind reads plus a witness.
     - Options:
       - **witness only** (recommended): it confirms or holds a year-Y value and writes nothing alone;
       - **fill existing rows** (07.11 rule);
       - **new rows too** (14.11 rule).
   - **c. Download pace.** Facts:
     - The weekly re-list uses 12 IPv6 streams, about 86 firms a minute, listing only.
     - The 15.11 limit for an extra re-fetch next to running sessions: one stream at ≥ 3 s.
     - A document costs about 20 s on one stream, so the pace decides if the run takes days or months.
     - Options: **12 streams, direct** (recommended) · 1 stream · proxies (they cost money and ruined the
       18.09 run).
5. **Legal register, before the first write.** Add a FY<YY> note under:
   - LR-522 (the overseer, and page images sent to Anthropic);
   - LR-307 (page images sent to OpenAI for Luna);
   - the justice.cz scraping entry (LR-033).
   A run that publishes figures about firms is legally loaded.
6. **Run folders:**
   - Mac: `.teamwork/cz-fy<YY>/DECISIONS.md` (the request verbatim, the design, the owner answers with times).
   - Box: `~/cz<YY>/` (XML pass), `~/luna<YY>/` (PDF batches), `~/ov<YY>/` (last mile).
7. **Code:** ship the CURRENT main into `~/cz<YY>/src` (`tar | ssh`, commands.md §0). Never use the old
   copies `~/cz24/src`, `~/luna24/repo` or `~/cz25/repo` to rebuild facts. Run `pnpm vitest run` on the
   pipeline test list (commands.md §0) and paste the summary.

**Gate to Phase 1:** the three answers are in DECISIONS, the register note is committed, the tests are green,
and the shared readers are free.

## Phase 1 — filing lists (read-only)

1. Copy the frozen index `/home/deploy/justice-fetch-state/meta-*.jsonl` to `~/cz<YY>/meta/` with
   `sudo -n -u deploy cat`, because `marti` cannot read `/home/deploy`. Also take the newest weekly
   re-list archive (`~/relist/archive/*/state/meta-*.jsonl`) for late filings.
2. Build the XML worklist: `cz-2025-worklist.ts --year=Y --tax-admin-only`.
3. Build the PDF pool (`universe.jsonl` shape): the same script without `--tax-admin-only`. Then add the
   výroční zpráva filings. More than 5 264 FY2024 firms filed ONLY an annual report, and the statements
   were inside it.
4. Drop dissolved firms from both lists (`aktivny IS NOT FALSE`).
5. **Pilot of 200 XMLs:** count `verze` and `uv_vyhl`. The parser was tested on `verze="06.03"` and
   `uv_vyhl="500"` only. A different version is parsed silently. If more than 1 % differ, stop and read
   10 of them by hand before Phase 2.

**Gate:** both lists have counts in DECISIONS, the dissolved filter is applied, and the pilot found no new
form version (or the new version was checked by hand).

## Phase 2 — XML pass (free)

1. Run `cz-xml-year-run.ts --worklist=… --run=…` (commands.md §2). It takes the year from the worklist.
   Do a `--dry-run` first. Use `touch STOP` to stop it.
2. The headline ingest has NO dissolved filter of its own. It inherits the filter only from the worklist.
3. The `cz-xml-ingest.ts` refuted check runs only for `rok === 2025` in the old copies. Grep the current code
   and make sure the check runs for year Y (traps T-B3).
4. Run the pass again until the rest stops shrinking. Each rerun shrank about 97 %. Retry attachment
   timeouts (2 passes took 67 → 6 → 0).
5. After the pass, run the **N+1 bridge check**: compare each new year-Y XML total with the Y+1 filing's
   prior column (`cz.uctovne_polozky` rok Y+1, `hodnota_minula`). The expected agreement is 96–98 %. Every
   disagreement goes to a hold list for a page read. It is not an error yet: a firm can restate a prior
   column.

**Gate:** the remainder no longer shrinks, the bridge agreement is in the normal band, and 0 rows of
dissolved firms were written.

## Phase 3 — PDF pool in batches (Luna first, Gemini confirm)

1. Copy `~/luna24` to `~/luna<YY>`. Change every year literal in the list of commands.md §3, and change
   nothing else. Then:
   - point the save at `cz-ladder-persist-scoped.ts` (traps T-B2);
   - set the NIC to `enp8s0`;
   - bind-test each IPv6 source before you arm a fetch;
   - make a new Gemini ledger and cap for the year;
   - start with `LUNA_FIRST=1`, and read `/proc/<pid>/environ` to make sure the setting took effect.
2. Per batch of about 950 firms, the run goes: sample → download (fetcher; firms that have an XML that passes
   the gate are skipped) → free ladder → Luna → ladder with Luna → Gemini confirm (only filings that Luna
   alone read) → finalize (`plan-diff`, `newonly`, snapshot, promote, year guard, holds, dissolved guard,
   zero rules, persist dry run) → `READY.txt`.
3. A value is promoted only when two readers agree on the same digits (Luna and Gemini, or the ladder
   and an AI reader). A balance is promoted only as a full triple that closes.
4. Before you hold a batch, touch `b<k>/keep-pdfs`. If you do not, the disk saver empties its PDFs, and Luna
   caches blank answers forever.

**Gate per batch:** the persist dry run shows 0 overwrites of filled values, every hold has a reason, and the
Gemini meter is below the cap.

## Phase 4 — review and save (per batch)

1. Review: read the zero lines and the scale flags (`vscale`) on held records. Apply hand fixes
   (`heldfix.py k:doc:right|div1000:why`). Then save: `box<YY>.sh save <k>`.
2. Each save writes facts-pending, line items and `verify.py` (`SAVED.txt`).
3. Withdraw a single value with `wd<YY>.sh`. The withdrawal is appended to `refuted-<Y>.jsonl`, so no reader
   can write the value back.

## Phase 5 — prior-column source (only as the owner answered in 0.4b)

- **Witness only:** for each year-Y value, compare the Y+1 prior column at exact digits. If they agree, the
  witness supports the value. If they disagree, a third reader reads the page.
- **Fill:** use `fillgen.py` or `priorfill*.py` (box `~/overseer0711`) and the template
  `scripts/cz-line-items-promote-prior.ts`, which is fixed at 2025 → 2024 and needs a Y+1 → Y copy. Write
  only with two independent reads plus a witness. Never write when the Y+1 filing is a merger,
  demerger or restated filing, or when the period of the Y+1 filing starts before 1.1.Y+1. A long period
  makes the prior column calendar Y−1.

## Phase 6 — sweeps of the known error classes (before the last mile)

Run each sweep from `references/gates-and-holds.md` §Sweeps over ALL year-Y rows, page-check the hits,
and fix only what the page proves:

- split year;
- annual reports (two reads are required);
- cash-basis receipts stored as tržby;
- the notes attachment read as a statement;
- the duplicated year (same docId as Y+1);
- the wrong entity (identical balances under two IČOs, or a foreign IČO printed);
- ×1000 across years against Y+1;
- foreign currency;
- a row code published as a value;
- the soft-hyphen minus (`pdftotext`);
- an opening balance stored as the year end;
- the prior column read as the current column.

## Phase 7 — last mile (the overseer method)

1. **Open-gap list:** reachable firms with no full balance and a source file. Look on the box disk AND
   in R2 (the 0-byte `.r2` markers), with BOTH spellings of the IČO: about 45 000 local folders drop
   the leading zeros.
2. **Luna balance read** of every open-gap file (`lunabal3.py`, `CONC=12`, one Luna queue at a time).
3. **Gate** with the writer contract (gates-and-holds.md). Every row that passes gets a **blind Opus
   read** of the rendered pages: the header + AKTIVA + PASIVA, up to 5 pages, and pages 1–8 for scans.
   Accept a row only when the digits are exact on the column that the heading names as current.
4. Write with the year writer (`v<YY>write.py`, a copy of `v29write.py` with the literals of
   commands.md §3). Do a dry run, then `apply`. The writer makes `rollback.sql`, then an undo test
   (expect 0), then a duplicate check (expect 0), then a facts rebuild.
5. **R2 XMLs:** run the PRODUCTION importer in report mode (`cz-xml-ingest.ts --corpus --ico-file
   --hold-file`, no `--commit`). Never `--force` a filing that was blanked on purpose.

## Phase 8 — facts and the derived layers

- **Facts:** `facts-rebuild.ts --mode=delta --krajina=CZ --ico=<list>` as `deploy` from
  `/home/deploy/ares`, with `node --import tsx` (traps T-B4). The firm page reads `public.firm_facts`, not the
  table.
- **Line items:** `cz-xml-rows-persist.ts --rok=Y` and `cz-statement-rows-persist.ts --min-rok=Y`.
- 🔴 **`financial_amounts` does not cover year Y yet.**
  - `scripts/cz-financial-amounts-rederive.ts:33` has `YEARS = [2024, 2025]`.
  - `lib/financials/amounts.ts:164,315,316` builds the prior-year comparative only for 2025 → 2024.
  - Open a lane for the code change, with tests: add Y, and a Y+1 → Y comparative only if the owner chose
    the prior-column source in 0.4b.
  - The rederive needs `CZ_REDERIVE_OWNER_OK=1` and the owner's word. It derives from the line items, so
    load the line items first.

## Phase 9 — measure; "sources exhausted" checklist

Make year copies of `cov2910.py`, `ceiling24b.py`, `gapopen24b.py`, `r2gap.py` and `r2new.py` (literals in
commands.md §3). Run them before you claim any effect. Do not say "no source left" until every line is ✓:

- [ ] Every firm-year in the index for Y was tried (XML pass remainder 0, PDF pool sampled to the end).
- [ ] Box disk AND R2 files of every open-gap firm were read by an AI reader (both IČO spellings).
- [ ] R2 XMLs went through the production importer in report mode.
- [ ] Split-year filings listed under Y−1 were fetched for firms whose Y+1 statement shows a
      non-calendar period.
- [ ] Annual-report-only firms were read.
- [ ] Each hold class was looked at again against the current owner rules.
- [ ] What is left is listed by cause, with counts: no file anywhere, printed blank (the ceiling),
      foreign currency, does not balance, illegible scan.

## Phase 10 — blind audit (the end test)

Follow `references/audit.md`:

- a seeded, stratified sample of 300 firm-years (P1-xml 15, P1-mech 30, P1-ai 25, P2 30, P3 30, P4 20);
- blind Opus readers with `READER-BRIEF.md`;
- a blind X/Y verifier with `VERIFY-BRIEF.md` on each disagreement;
- `compare.py → outcomes.py → rates.py / stats.py`.

The target is 0 wrong values. Each wrong class gets a sweep (Phase 6), then a fresh seed.

## Phase 11 — close-out

- Final report `.teamwork/cz-fy<YY>/final-coverage-fy<Y>.md`: coverage, ceiling, what is left by cause,
  the audit result, € spent.
- Register note (LR-522 plus the new entry), `docs/import-todo.md` ledger, DECISIONS, and a memory file
  (`cz-fy<YY>-run-state.md` plus a line in `index-cz-data.md`).
- Commit on a lane (💾). Never land or push without the owner's word.

## The loop for every write

size → dry run → (parser change: whole-cache probe) → golden sets (filled-equal only, 0 different) →
seeded page check of ≥ 30 values outside the golden set, 0 wrong → apply with snapshot, `rollback.sql` and
a dated marker (`<class><Fix|Fill|Wd><YY>_<ddmm><a-z>`) → undo test (0) → duplicate check (0) → refuted-list
append for each withdrawal → facts rebuild → register note → ledger.

## Monitoring

- **Box-side loop, thin Mac watcher.** Put every long job on the box with `setsid nohup … < /dev/null &
  disown` and a status file. Arm a Mac `run_in_background` waiter in the SAME turn. A queue that ran
  without a waiter left a session idle for 8 h. Waiters can die at 2 h, so arm them again.
- **Waiter trap:** `until ! pgrep -f "<pattern>"` matches its own `bash -c` and never ends. Wait on a
  DONE line in the log, or on a PID read once.
- **Give an ETA on every tick.** Measured paces:
  - Luna: 7,8 / 13,5 / 22,6 filings per minute at `CONC` 3 / 6 / 12.
  - FY2024 PDF loop: about one batch per 3 h 38 min.
  - Re-list: about 86 firms per minute.
- **A paid tool that is out of credit or rejects its key is a 🔴 lead item at once.** Watch
  `~/paid-tools/state.json`. A Gemini 402 is silent: the signs are 0,0000 €, 0 certified, and no
  "replayed at €0" line.
- **Notifications (ntfy) only for failures and blocks.** Never send "ready" pushes.
- **Never pkill by pattern.** Read the PID, then kill that PID.
- **Before a box write, check `pg_stat_activity`.** In 02:15–07:00, run only reads and small fill-only
  writes.
