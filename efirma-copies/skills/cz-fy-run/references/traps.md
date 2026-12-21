# Traps — what went wrong in FY2024 and FY2025, and the fix

Each line has a trap, the fix, and the evidence (date, size, or file:line). Sources: the memory files
under `index-cz-data.md`, the overseer `DECISIONS.md` (`.teamwork/cz-audit3-0411/`), the audit docs
under `docs/audits/` and `docs/cz-*`, and the read-only box survey of 18.11.2026.

## B — box and code (check these before the first command)

- **T-B1 · The FY2025 driver cannot run another year.**
  - Cause: `~/cz25/repo/scripts/cz-2025-run.ts:89` sets `ROK = 2025`. `:201` (and repo `:184`) keeps only
    `hasFy2025 === false`.
  - Fix: use `cz-xml-year-run.ts` for XML, and a year copy of `~/luna24` for PDFs.
- **T-B2 · The FY2024 save updates rows of EVERY year.**
  - Cause: `~/luna24/repo/scripts/cz-ladder-persist.ts:357-368, 383-388` runs two UPDATEs with no `rok` or
    IČO limit.
  - Fix: point the year copy of `box24.sh` at `~/luna-test/repo/scripts/cz-ladder-persist-scoped.ts`. FY2025
    has used it since 02.11 (`~/luna-run/box.sh:5-9`).
  - Related: the persist invariant (`cz-ladder-persist.ts:293`) sets non-XML rows to NULL when
    VK + CZ > 1,02·A, on every run and for all years.
- **T-B3 · The XML import has no refuted check for an older year.**
  - Cause: `~/cz25/repo/scripts/cz-xml-ingest.ts:179` says `if (…rok !== 2025) continue`. `~/cz24/src` has
    no refuted check at all.
  - Fix: grep the current main. Make the check run for year Y, or write the gap in DECISIONS.
- **T-B4 · A facts rebuild failed and still logged "exit 0".**
  - Cause: `node ./node_modules/.bin/tsx` is a pnpm shim and gives `SyntaxError: missing ) after
    argument list`. `echo "$(date) exit $?"` prints the exit of `date`, not of the rebuild. Seen in
    `factswait1116.log` (16.11) and `factswait.log` (10.11).
  - Fix: use `node --import tsx scripts/facts-rebuild.ts`, and read `$?` on the line directly after the
    command.
- **T-B5 · Old checkouts write false sanctions flags.**
  - Cause: a facts rebuild from `~/cz25/repo`, `~/luna24/repo` or `~/luna-test/repo` uses code that lacks
    SD-108 and LR-340 (12.10 FY2024; 28.10 FY2025, which needed a re-run for 187 firms).
  - Fix: run the rebuild only as `deploy` from `/home/deploy/ares`.
- **T-B6 · The deploy parse loop skips older years.**
  - `justice-pdf-parse-loop.sh:26` has `MIN_ROK="${MIN_ROK:-2024}"`, so deploy never parsed 2023 PDFs.
- **T-B7 · Default year flags.**
  - `justice-sl-fetch.ts:134` `--min-rok` defaults to 2024, and it has no `--max-rok`. Use `--docs=`, not
    `--icos=`.
  - These also need an explicit year:
    - `cz-live-manifest.ts:37` (default 2024);
    - `cz-statement-rows-persist.ts:175` (default 2025);
    - `cz-xml-rows-persist.ts:71` and `cz-xml-rows-prepare.ts:58` (`--rok`, default 2025).
- **T-B8 · The NIC was renamed** `enp6s0` → `enp8s0` on 11.11. `relist-run.sh` and the sweep and gap scripts
  still say `enp6s0`, so the per-worker IPv6 sources are never added (all workers use one IP).
  - Bind-test each `source6` address before you arm a fetch. On 28.10, `::308–::311` gave Errno 99, and
    only `::2` and `::201–::212` were configured. `fleet.txt` lists `::309–::311`: test them.
- **T-B9 · `marti` cannot read `/home/deploy`.** Copy with `sudo -n -u deploy cat`. Postgres runs as
  `postgres` and cannot read or write under `/home/marti` (home is 750). Use `COPY … TO STDOUT >
  /var/tmp/<run>/x.csv`, and feed SQL on stdin (`psql < file`). Never name a box temp file in `/tmp` with a
  short name: another session once overwrote `/tmp/a50.sql`.
- **T-B10 · The box `~/ares` is not a source checkout.** Ship main with `tar czf - --exclude=node_modules …
  | ssh … "tar xzf - -C ~/<run>"`, and link `node_modules`. `rsync` with several excludes fails (`buffer
  overflow: recv_rules`).
- **T-B11 · Never edit a checkout under a running pass.**
  - Use `touch runs/pNN/STOP`, wait for the stop line, update, then relaunch.
  - Deploy a script with `scp x.new && mv`. The rename keeps a running bash on the old inode.
  - Port code with `git format-patch` → scp → `git am`. A stdin pipe once applied nothing.
- **T-B12 · Never run a batch ladder by hand while the run loops run.** `ladder()` re-points the SHARED
  `_bench/cz/{t3,luna}-cache` symlinks (b74 raced b75).
- **T-B13 · Two overseer holds exist nowhere on disk.** `postfilter2.py` and `nowd.sh` were in a wiped
  session scratchpad. Write them again from `gates-and-holds.md` §Holds and test them on the cases there.
- **T-B14 · The FY2024 PDF loop source is not in git.** Its Mac copy is `_bench/luna24/box/`, which is
  gitignored. The live copy is box `~/luna24`. Copy it on the box. If the box copy is lost, the Mac
  `_bench` copy is the only backup.
- **T-B15 · Shell traps.**
  - `$$` in a double-quoted remote ssh string becomes the local PID.
  - `ssh` inside a bash heredoc swallows the rest of the heredoc (use `ssh -n`).
  - zsh `echo '\copy…'` eats `\c`.
  - `$BOX:luna-run` in zsh eats `:l`.
  - `head -n -1` is GNU only.
  - `${PIPESTATUS[0]}` is empty in zsh.
  - `ssh … 'sudo -u deploy bash -lc "setsid nohup … & disown"'` does not return until the job ends.
- **T-B16 · `pgrep -f` over ssh matches its own command line.** Use the bracket trick (`[l]una_arm`),
  `pgrep -fx`, or a DONE marker in the log.

## S — sources and fetching

- **T-S1 · The first attachment is usually the notes.** The tax-office route bundles `Příloha_*.pdf`
  FIRST, then `UZ-*.xml`, then `UZ-*.pdf`. Taking link one left 54 186 firms with no financials (17.09).
  Use only `parseDownloadAttachmentsFromHtml` and `orderedAttachments` (`lib/justice/scraper.ts`), which
  `lib/justice/attachments.test.ts` guards.
- **T-S2 · `--attachments=xml-only` skips the 18.09 gate.** A filing with no XML ends `NOXML` and must go to
  the PDF phase. `--verify-sample` is not allowed in xml-only mode. A deterministic 1 in 50 verify sample runs
  in the all-attachments mode (18.09: 170 agree, 0 disagree, 3 not comparable; later 3 879 / 0 / 1).
- **T-S3 · "Done" did not mean done.**
  - `justice-sl-fetch.ts` once wrote a firm to `done-*.txt` whatever the result (4 579 of 12 448 "done" firms
    had no row, 18.09).
  - It returns on ONE attachment error with no retry inside the run (1 779 firms).
  - It writes the meta line at the START of a firm.
  - Fix: build cards and retry lists only from terminal states, and run retry chunks in a loop.
- **T-S4 · A re-run does not repair a wrong attachment.** `existingDoc(ico, d)` is keyed on docId, so use
  `--refetch-existing`.
- **T-S5 · A stale `spisId` gives "Neplatný odkaz" or NOATTACH.** The firm page shows the document under a
  new spis.
- **T-S6 · Split years are listed under their START year.**
  - A 1.7.2022–30.6.2023 filing is labelled `[2022]`, so the year-2023 worklist misses it.
  - A 1.4.2023–31.3.2024 filing labelled `[2023]` is FY2024. `cz-xml-ingest` stores it as 2024 (END-year
    rule), and `cz-xml-rows-persist` drops it as `wrongYear` (`:301`).
  - About 0,1 % of firms (45 filings, 40 firms, out of 44 446 in the FY2025 relay).
- **T-S7 · justice.cz blocks fast clients.**
  - The Mac IP was blocked on 29.10 13:19 after about 270 requests in 2,5 min (3 streams × 2 s).
  - A 400 ms delay gave a burst of empty pages.
  - The owner limit is ≥ 3 s per request. The overseer broke it for 5 min on 15.11 and logged it in LR-522.
  - A 90 s attachment timeout needs 2 retry passes.
- **T-S8 · The filing index is frozen at 16–22.08.2026** (803 950 firms). `~/relist` and `~/sweep` use
  `--min-rok=2025`, so older filings are listed but never downloaded.
- **T-S9 · Local PDFs moved to R2.**
  - A 0-byte `<typ>_<doc>.r2` file marks the move. The marker does not say PDF or XML, so list first.
  - R2 keys follow the LOCAL folder name, and about 45 000 folders drop the leading zeros of the IČO
    (00536636 → `536636/`). Try both spellings.
  - The open-gap checks of 16.11 looked at the disk only, and missed 2 451 R2 statements (17.11: 24 more
    rows).
  - 312 FY2024 R2 pointers had no object.
  - The rclone remote is not configured. Build it from the env variable names (commands.md §7). Never print
    the values.
- **T-S10 · The disk saver empties PDFs.** `~/luna-run/shrink-ready.py` empties READY-unsaved batches beyond
  the newest two. Touch `b<k>/keep-pdfs` first. On 19.10 Luna "read" 0 pages and cached 288 blank answers.
- **T-S11 · "Notes only" from a free reader is no proof.** About 57 % of those filings gave figures to Luna. A
  filing is unreachable only after an AI reader saw it.
- **T-S12 · Page text proves that a statement IS there, never that it is absent.** The ladder abstain "no
  statement markers" is not proof.
- **T-S13 · Other file types.**
  - Word and RTF files were notes only (220 of 220).
  - Excel workbooks held real balances (8 of 45). Read them with openpyxl or xlrd, with the same gates.
- **T-S14 · The XML carries no IČO.** The IČO comes from the folder name, so there is no exact identity test.
  The prior-column pair test is a flag only.

## R — readers

- **T-R1 · Gemini depletion is silent.**
  - Signs: HTTP 402, rows with many attempts at 0,0000 €, 0 certified, and no "T3 cache: N replayed at €0"
    line. Phase 2 of FY2025 deleted 2 931 firms' PDFs unread (21.09).
  - A wrong key gives 401 (17.09).
  - Probe the key you actually use, in the `?key=` form.
- **T-R2 · The Gemini ledger is PER CHECKOUT.** It is not per key. The two FY ledgers shared one Google
  project. Sum every ledger, and parse `eur` with Python (`awk` also matches `usdPerEur`).
- **T-R3 · Gemini answers stay batch-local.** Seed the shared t3-cache after prep (`seedgem.py <k>`). Before
  this, 1 583 filings (about 5 €) were paid twice.
- **T-R4 · The FY2025 runner stopped the whole ladder at the Gemini cap**, so later passes were downloaded
  but never read. A run with no Gemini sets the cap just below the ledger (`--no-gemini`), and
  `--t3-replay-only` replays paid answers at 0 €.
- **T-R5 · Luna 429 and 403 storms on the shared login.** About 80 % of calls failed from 19.10 11:35. 2 257 of
  2 372 calls failed on 26.10. One Luna runner at a time: a second one only adds rc=1. `box24.sh luna`
  probes every 30 min, up to 6 rounds.
- **T-R6 · Luna errors.**
  - It reads "TCZK" and "CZK '000" as crowns.
  - It copies the PASIVA total into the equity line (41 of 45 "value" rows).
  - It reverses the column order when reading columns, so its only balancing column can be LAST year's.
  - It labels the year wrongly for filers with a March year end.
  - Run-to-run variance is 8,9 % of values.
  - A blank answer is cached forever.
- **T-R7 · `luna_arm.py` had no prompt for 2026.** One document crashed the pass and cancelled the queue.
  `prompts/year-2023.json` exists, but check for `prompts/year-<Y>.json` before the run.
- **T-R8 · Opus first reads err.**
  - 23 of 252 disputed cases (blind X/Y verifier).
  - A third Opus read rejected about 1 in 5 ladder + Luna agreements (mixed columns, a one-digit flip).
  - On 17.11 an Opus read named the 504 "first day / last day" columns the wrong way round (00536636).
  - Two reads plus the form's own sums are required. Keep the third read mandatory.
- **T-R9 · The Opus cost was 7,7× the estimate.** The 101-filing scan pilot burned about 6,9 M tokens. One
  blind read is about 27 k tokens per firm-year. The Opus weekly limit was hit 3 times on 16.11. Save the
  reads every 6 items so that the work can resume.
- **T-R10 · Page picks.**
  - A pick of at most 4 OCR pages misses the PASIVA page.
  - 17.11: the "auto" pick gave PASIVA pages only. Render header + AKTIVA + PASIVA (up to 5 pages), and
    pages 1–8 for scans.
  - A wide pass (hit −1…+2, cap 8, page 1 + each hit ±3 for scans of 12 pages or fewer) doubled the yield.
- **T-R11 · The compare missed unit and heading words.** Read "v korunách", "TCZK", "tkč" and accent-free
  "Kc" as units. On form 500/2002, "Netto 3" = current and "Netto 4" = prior.
- **T-R12 · A worktree without `.env.local`** runs with "T3 Gemini DISABLED". Coverage falls from 45 to 23 %
  and looks like a regression.
- **T-R13 · `parseWorklist` dropped firms flagged `hasFy2025:true`.** p24 took 23 078 of 36 660. Check
  the `START … firms=N` line against the list size on every pass.

## G — values (the checks of gates-and-holds.md exist because of these)

- **T-G1 · Thousands and crowns mixed up** (×1000).
  - 61465151 showed 53 bn of assets (11.09). HRONOVSKÝ showed 75 bn € in the screener (14.10).
  - Decimals alone do NOT prove crowns (24662038 prints 5 151,71 in thousands).
  - A fingerprint list of 153 held only 51 true ×1000 cases.
  - The capital anchor is valid only when `zakladni_kapital >= 1000`: 54 firms were divided wrongly and
    rolled back on 14.10.
  - Units can be mixed per statement (04353315).
  - Never cut `scale24.py` output with `| tail`: ×1000 lines reached production that way.
- **T-G2 · Foreign currency saved as CZK.** 141 FY2025 rows blanked (22.10). Gemini "EUR" on the blank
  one-page UZ cover is weak evidence (69 of 75 flagged rows were CZK).
- **T-G3 · The listing year is stamped instead of the END year.** 44 rows moved to FY2026 and 26 were withdrawn
  (23.10). Deadlines and compile dates look like periods (28984609 was moved by mistake). A transition period
  1.1.2025–31.3.2026 has prior = 2024. A period of more than 15 months from 1.1.2024 means FY2024 has no
  period.
- **T-G4 · The year was read as a figure** (47286393 tržby 2 024). `yearhold.py`.
- **T-G5 · Another firm's statement in the collection.**
  - 26104822 held Jičín's statement (04.11). DEZA 00011835 held the AGROFERT group.
  - A collection with foreign scans can also hold the firm's own statement (ASTRAX 03997952).
  - Check the printed IČO on page 1 of every document.
- **T-G6 · Stale copies.** Only EXACT copies count. "FY2025 prior = FY2024 prior" fired 1 662 times, nearly all
  false. A genuine dormant filing has its own docId, balance day 31.12, a drawn-up date on or after 31.12, and
  equal columns (17.11: 6 restored, 6 written).
- **T-G7 · The prior or opening column read as the current one.** 410 values in 326 firms. The 504 form prints
  "Stav k prvnímu dni" FIRST. An opening balance (zahajovací rozvaha) after a merger or demerger was stored as
  the year end (16 rows, 02.11).
- **T-G8 · A row code published as a value.** 392 rows in 354 firms. The real fix was the column detector
  `vzzHasRowCodeColumn`. A leading NEGATIVE is never a code. Before you withdraw, reconcile the equity:
  44444028 profit 99 000 was real.
- **T-G9 · pdf.js drops the soft-hyphen minus (U+00AD).** 17 FY2024 filings (5 signs fixed). The code still
  drops it for new filings. Check signs with `pdftotext -layout` on the PDF.
- **T-G10 · The tolerance defect.** The accept rules matched within max(0,5; 0,05 %) and wrote the CANDIDATE:
  17 of 2 016 values were wrong (09.11). Use exact digits only. A 5-value spot check missed this 0,8 % defect.
- **T-G11 · Calculated zeros.** The XML omits zero rows. The reader wrote CZ 0 when B+C was absent and the
  identity closed. Under rule 1, 15 598 FY2025 + 13 702 FY2024 calculated zeros were withdrawn (16.11). Never
  write them for a new year.
- **T-G12 · A 0 = 0 closure passes the gate on a blank Luna cell.** `gate25.py` was patched on 11.11. All-zero
  firms need a blind read. Hold an all-zero current column when the other column prints figures.
- **T-G13 · Cash-basis receipts stored as tržby** (10 093 rows). VK = "Rozdíl majetku a závazků", CZ = "Závazky
  celkem", A = "Majetek celkem" (`lib/financials/cz/simple-accounting.test.ts:34`).
- **T-G14 · Mechanical reads of annual reports were wrong in 4 of 12 samples.** The mechanical reader alone may
  not write from a výroční zpráva.
- **T-G15 · "Fill empty fields only" mixed two balance sheets** (new equity next to old assets). Hold the
  balance as one unit (`newonly.py`).
- **T-G16 · Unpadded IČO.** Pad to 8 at the write. 115 FY2025 rows were unpadded. Join with `IS NOT DISTINCT
  FROM`.
- **T-G17 · Refuted field names must be camelCase** (`LADDER_FIELDS`). 201 snake_case entries never matched.
- **T-G18 · My own over-strict hold.** The 17.11 postfilter held every printed negative CZ, which is stricter
  than LR-038. 25 rows were released later. Check each hold against the owner rules.

## W — writes and claims

- **T-W1 · A dry re-run of a write script rewrote `rollback.sql` empty.** Write the rollback only on `apply`.
  A `sed` that flipped `^if APPLY:` hit two blocks.
- **T-W2 · Unchecked queries** (09.10). A failed query read as "nothing is live". Use `check=True`,
  `ON_ERROR_STOP=1` and `|| exit 1`.
- **T-W3 · psql quoting inside ssh fails** (`column ":" does not exist`). scp a script, or feed a file on stdin.
- **T-W4 · A field assigned twice in one UPDATE.** Build `jsonb_set(fc || jsonb_build_object(…), '{level}', …)`
  once.
- **T-W5 · Marker counts without `rok`** mix years (`vosLine53Fix2810` FY2024 against `vos25Line53Fix2810`
  FY2025). A marker SQL must match any date suffix. A re-used marker caused confusion (`heldFix24_1114`).
- **T-W6 · Coverage claims.**
  - "No source left" was refuted on 14.11 (twice) and 17.11 (R2).
  - "Unchanged" was wrong by 3 083 rows.
  - A 0 of 40 pilot became 6,4 % on the full pool.
  - Run the coverage and gap scripts BEFORE any claim.
- **T-W7 · Dissolved firms counted as "full"** (172 FY2025 rows, 24.10–14.11). Exclude them in every count
  script.
- **T-W8 · Deleting run folders.** A `rm -rf` of whole `ov-*` folders lost read JSONs (11.11). Renders under
  `.screenshots` filled the Mac disk (ENOSPC 10.11). Delete images only after their reads are saved, and never
  the JSONs.

## M — process

- **T-M1 · A heavy box job inside 02:15–07:00** made the ARES sync time out, so 14 CZ jobs were skipped (14.10).
- **T-M2 · Idle sessions.**
  - A relaunch without `LUNA_FIRST=1` idled from 22.10 08:25 to 23.10 01:35, and spent the last Gemini euros.
  - An unwaited queue idled 8 h.
  - A Mac sleep missed a save by 3,5 h.
- **T-M3 · The classifier can block production writes** ("Modify Shared Resources"). Prepare `apply.sh` and a
  rolled-back test run, and hand the owner one `!` line.
- **T-M4 · A timestamp typed by hand was wrong 9+ times.** Read the time from `date` in the same command.
- **T-M5 · Sibling overlap.**
  - One Luna login and one Google project serve both years.
  - The FY2024 and FY2025 writes once ran in the same minute (separate them by `rok`).
  - Respect the other session's no-touch list.
