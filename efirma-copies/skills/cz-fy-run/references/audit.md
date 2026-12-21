# Tests — from unit tests to the 300-firm blind audit

## Layers (run all of them; a green lower layer never replaces a higher one)

| Layer | What | When | Pass |
|---|---|---|---|
| 1. Unit tests | the 25 pipeline vitest files (commands.md §0); add the parser and certify files for a parser change | Phase 0, and after every code change | all green (18.11.2026: 705 / 705) |
| 2. Parser gold | `cz-gold-v1`: 120 docs, 367 hand-checked values (`cz:gold`) | any parser change | exact ≥ before, wrong ≤ before |
| 3. Whole-cache probe | `~/cz25-free/maxrun/boss/scripts/_parse-probe.ts` before and after, then `probe_diff2.py` | any parser change | every changed value is explained. A fix that was "9 values, all correct" on a 3 900-text sample changed 209 values on 108 362 texts and cleared 1 044 real values |
| 4. Golden sets | `docs/audits/cz-claude-audit-2026-10-29-gettable-golden.csv`, `…reaudit-2026-10-31-golden.csv` (285 rows); scorer `~/cpa2910/golden.py [year] [--list]` | each write round that touches those firms | 0 filled-DIFFERENT. These are FY2024 / FY2025 sets, so for year Y they test the RULES (re-run them after a rule change); build a year-Y set from the Phase 10 audit |
| 5. Write checks | dry run · fill-only (0 overwrites) · undo test (0 left) · duplicate check (0) · facts rc 0 | every write | all 0 |
| 6. Seeded page check | at least 30 values outside the golden set, from the class you just wrote, read on the page | every class write | 0 wrong |
| 7. N+1 bridge | year-Y values against the Y+1 prior column | after the XML pass and after each batch block | agreement 96–98 %, and every disagreement is read |
| 8. **Blind audit** | 300 firm-years, seeded, stratified, blind readers plus a blind verifier | Phase 10, and again after each class fix (new seed) | **0 wrong values**; the false-empty rate is reported per stratum |

## The blind audit (method of 29.10, 31.10 and 04.11.2026, so the numbers compare)

1. **Frames:**
   - filers = the year-Y universe and worklist;
   - rows = `cz.financni_vykazy rok = Y`;
   - firms = `cz.subjekty` with `spis_oddil`, dissolved excluded (`aktivny = false AND datum_zaniku` set).
   Export them to `.teamwork/cz-fy<YY>-audit/frame/`, with `EXPORTED_AT`.
2. **Strata and sizes:**

   | Stratum | Size | Meaning |
   |---|---|---|
   | P1-xml | 15 | full balance stored, from the XML |
   | P1-mech | 30 | full balance stored, from the mechanical ladder |
   | P1-ai | 25 | full balance stored, from an AI reader |
   | P2 | 30 | a row with some figure but no full balance |
   | P3 | 30 | a known filer with no figure stored |
   | P4 | 20 | an active register firm of a filing form, founded before mid-year, not a known filer, with no row (this tests that the index is complete) |

   - Seed: `<date>/FY<Y>/claude-audit`.
   - Exclude the firms of any earlier audit of the same year.
3. **Cards** (`prep.py`): one card per firm-year, with NO stored values. Each card lists:
   - PRIMARY = listed under Y;
   - SECONDARY-SPLIT = listed under Y−1 (open it only for a non-calendar year);
   - SECONDARY-NEXT = listed under Y+1 (open it only when no year-Y statement exists, and report its prior
     column separately).
   Fetch on the box at ≥ 3 s per request. Retry attachment timeouts in passes.
4. **Readers:** Opus 5.5 at xhigh, max 3 in flight. Use `audit-kit/READER-BRIEF.md`, with the paths changed to
   the new run folder. Group cards into batches of about 10 firm-years or about 70 pages (`batches.py`).
5. **Compare** (`compare.py`): blind reads against the stored values, per field.
6. **Verifier** (`mkverify.py`, `audit-kit/VERIFY-BRIEF.md`): each disagreement goes to a blind verifier as X / Y,
   with the order from a hash, so the verifier does not know which value is stored. The verifier reads a
   300 dpi crop and proves the cell with the form's own sums.
7. **The boss checks every WRONG and EXTRA** on the crop before it is reported.
8. **Rates** (`outcomes.py`, then `rates.py` / `stats.py`, weighted by the population, stratified bootstrap with
   4 000 resamples, seed 29):
   - the wrong rate per field and per stratum;
   - the false-empty rate;
   - gap causes (`causes.py`).
9. **Each wrong value is one of a class.** Size the class with SQL, sweep all of it (Phase 6), then audit
   again with a NEW seed. A firm fix does not show in a new seed. A class fix does.

The audit kit scripts were written for FY2024 + FY2025 and the 04.11 frames. Read each docstring, then change:
- the frame paths;
- the year tuple (`sample.py:64,66`, plus `frame24()` / `frame25()`);
- the exclusion of earlier samples.
Do this before the first run, and do a dry run on 5 firms.

## Reference results (to judge a new year's numbers)

| Audit | Wrong headline values | False-empty |
|---|---|---|
| 29.10 | 0 / 722 | FY2024 15,5 %, FY2025 8,0 % |
| 31.10 (fresh) | 10 (FY2024 7/367, FY2025 3/369) | FY2024 9,9 %, FY2025 10,5 % |
| 04.11 (fresh) | FY2024 0/353, FY2025 8/390 (3 firm-years) | FY2024 13,6 %, FY2025 4,9 % |

Under the printed-only rule (owner, 14.10 and later), a line that is blank on the page is not a false-empty.
Count false-empty only against values that the page prints.
