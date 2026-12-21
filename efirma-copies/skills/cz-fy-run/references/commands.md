# Commands per phase

Box: `ssh marti@148.251.44.100`. SQL (read): `sudo -n -u postgres psql -d bindex -X -At -v ON_ERROR_STOP=1`.
The usage lines below come from the scripts' own usage strings, as they were measured on 18.11.2026. A line
marked *(adapt)* is the FY2024 line with the year changed: test it with a dry run first.
`<Y>` = 2023, `<YY>` = 23.

## §0 Preflight (read-only)

```bash
# what runs now (read only; never kill anything from here)
ssh marti@148.251.44.100 'ps -eo pid,etime,user,args | grep -E "[l]una_arm|[l]unabal|[c]odex exec|[g]emini-arm|[j]ustice-sl-fetch|[f]acts-rebuild" | head'
ssh marti@148.251.44.100 'df -h /home /; free -g | head -2; cat ~/paid-tools/state.json | head -40'
ssh marti@148.251.44.100 'python3 ~/paid-tools/check.py --dry'
```

```sql
-- start state, rows by year (18.11.2026: 2023 = 301 rows, 275 full)
SELECT rok, count(*), count(DISTINCT ico),
  count(*) FILTER (WHERE aktiva_celkem IS NOT NULL AND vlastni_kapital IS NOT NULL AND cizi_zdroje IS NOT NULL) full_bal
FROM cz.financni_vykazy WHERE rok BETWEEN <Y>-1 AND <Y>+2 GROUP BY rok ORDER BY rok;
-- by source
SELECT field_confidence->>'source', field_confidence->>'tier', field_confidence->>'engine', count(*)
FROM cz.financni_vykazy WHERE rok = <Y> GROUP BY 1,2,3 ORDER BY 4 DESC;
-- prior-column witness size (estimate, 0,3 % sample; 18.11: ~290 000 for 2023)
SELECT count(*)/0.003 FROM cz.uctovne_polozky TABLESAMPLE SYSTEM (0.3) REPEATABLE (7)
WHERE rok = <Y>+1 AND hodnota_minula IS NOT NULL AND typ ILIKE '%aktív%' AND oznacenie = 'CELKEM';
```

```bash
# filings in the frozen index for year Y, by route (Python scan of 1,7 GB, about 2 min — not in 02:15–07:00)
ssh marti@148.251.44.100 'sudo -n -u deploy cat /home/deploy/justice-fetch-state/meta-*.jsonl | python3 -c "
import sys, json, collections
f=set(); t=set(); n=0; typ=collections.Counter()
for l in sys.stdin:
    r=json.loads(l)
    for d in r.get(\"docs\", []):
        if d.get(\"rok\")==<Y>:
            n+=1; f.add(r[\"ico\"]); typ[d.get(\"dokumentTyp\")]+=1
            if d.get(\"taxAdminRoute\"): t.add(r[\"ico\"])
print(n, len(f), len(t), typ.most_common())"'
```
*(adapt: open one line of a meta file first and check the key names)*

Ship current main to the box and run the pipeline tests on the Mac:
```bash
tar czf - --exclude=node_modules -C /Users/martinhatlas/Projects/ares lib scripts app components packages tsconfig.json package.json drizzle \
  | ssh marti@148.251.44.100 "mkdir -p ~/cz<YY>/src && tar xzf - -C ~/cz<YY>/src && ln -sfn ~/ares/node_modules ~/cz<YY>/src/node_modules"
cd /Users/martinhatlas/Projects/ares && pnpm vitest run \
  lib/justice/attachments.test.ts lib/justice/attachment-manifest.test.ts lib/justice/docs-input.test.ts \
  lib/justice/fetch-outcome.test.ts lib/justice/statement-pdfs.test.ts lib/justice/xml-completeness.test.ts \
  lib/justice/financial-pipeline.test.ts lib/financials/cz/xml-zaverka.test.ts lib/financials/cz/xml-pair-hold.test.ts \
  lib/financials/cz/xml-row-labels.test.ts lib/financials/cz/scale-gate.test.ts lib/financials/cz/statement-units.test.ts \
  lib/financials/cz/worklist-2025.test.ts lib/financials/cz/foreign-currency.test.ts \
  lib/financials/cz/cz-statement-rows-guards.test.ts lib/financials/cz/completeness.test.ts \
  lib/financials/fiscal-year-guard.test.ts lib/financials/cz-ghost-year.test.ts \
  scripts/cz-xml-year-run.test.ts scripts/cz-xml-ingest-plan.test.ts scripts/cz-xml-rows-persist.test.ts \
  scripts/cz-xml-rows-prepare.test.ts scripts/cz-xml-derived-backfill-plan.test.ts scripts/cz-2025-run.test.ts \
  scripts/cz-2025-completeness.test.ts > /tmp/cz-fy-tests.log 2>&1; echo "exit $?"; tail -5 /tmp/cz-fy-tests.log
# 18.11.2026: 25 files, 705 tests passed. Also run lib/justice/cz-robust-parser.test.ts and lib/financials/cz/
# (certify, non-profit-504, simple-accounting, consolidated) before any parser change.
```
`pnpm -C <path>` fails with EACCES, so use `cd <abs> && pnpm …`. Never pipe a gate through `tail` while it runs.

## §1 Filing lists

```bash
ssh marti@148.251.44.100 'mkdir -p ~/cz<YY>/meta && for f in /home/deploy/justice-fetch-state/meta-*.jsonl; do sudo -n -u deploy cat "$f" > ~/cz<YY>/meta/$(basename "$f"); done'
# XML worklist (usage: scripts/cz-2025-worklist.ts:25-28)
ssh marti@148.251.44.100 'cd ~/cz<YY>/src && node --import tsx scripts/cz-2025-worklist.ts --year=<Y> --tax-admin-only \
  --meta-glob="/home/marti/cz<YY>/meta/meta-*.jsonl" --out=/home/marti/cz<YY>/worklist-<Y>.jsonl'
# PDF pool: the same script without --tax-admin-only → ~/luna<YY>/universe.jsonl; then add vyrocni-zprava filings
```
Line shape: `{"ico","docId","subjektId","spisId","rok":<Y>,"dokumentTyp","taxAdminRoute","hasFy2025":false}`.
For any year other than 2025 the builder writes `hasFy2025:false`, which is harmless.

Dissolved filter for both lists (write the kept IČO to a file, then filter the jsonl):
```sql
SELECT lpad(trim(ico),8,'0') FROM cz.subjekty WHERE aktivny IS NOT FALSE;
```

## §2 XML pass

```bash
# usage: scripts/cz-xml-year-run.ts:26-30 — dry run first, stop with: touch ~/cz<YY>/run/STOP
ssh marti@148.251.44.100 'cd ~/cz<YY>/src && node --import tsx scripts/cz-xml-year-run.ts \
  --worklist=/home/marti/cz<YY>/worklist-<Y>.jsonl --run=/home/marti/cz<YY>/run --dry-run'
ssh marti@148.251.44.100 'cd ~/cz<YY>/src && setsid nohup node --import tsx scripts/cz-xml-year-run.ts \
  --worklist=/home/marti/cz<YY>/worklist-<Y>.jsonl --run=/home/marti/cz<YY>/run --source6=<tested ipv6 list> \
  > /home/marti/cz<YY>/driver.log 2>&1 < /dev/null & disown'
```
Each pass of the driver runs these (printed at `cz-xml-year-run.ts:333-334`):
```bash
CZ_CORPUS_DIR=<corpus> node --import tsx scripts/cz-xml-ingest.ts --corpus=<corpus> --min-rok=<Y> --ico-file=<run>/pass-<n>-icos.txt --commit
node --import tsx scripts/cz-xml-rows-persist.ts --dir=<rowsDir> --manifest=<run>/rows-manifest.tsv --rok=<Y> --commit --result=<run>/pass-<n>-rows-result.json
```
The FY2024 pass ended `DONE FY2024 firms-done=272000/272007` (11.10, `~/cz24/driver.log`). The floor is
`--min-free-gib` 85 by default, and there are 4 shards by default (FY2024 used 8).

N+1 bridge check, after the pass *(adapt)*:
```sql
SELECT count(*) n,
  count(*) FILTER (WHERE abs(f.aktiva_celkem - p.hodnota_minula*1000) <= 1000) agree
FROM cz.financni_vykazy f
JOIN cz.uctovne_polozky p ON p.ico = f.ico AND p.rok = <Y>+1 AND p.oznacenie = 'CELKEM' AND p.typ ILIKE '%aktív%'
WHERE f.rok = <Y> AND f.field_confidence->>'source' = 'justice-xml';
-- check the unit of hodnota_minula on 5 rows by hand first (thousands vs crowns)
```

## §3 PDF batches — copy `~/luna24` to `~/luna<YY>`

```bash
ssh marti@148.251.44.100 'cp -a ~/luna24 ~/luna<YY>.new && rm -rf ~/luna<YY>.new/b[0-9]* && mv ~/luna<YY>.new ~/luna<YY>'
# then change ONLY these year literals (file:line measured 18.11.2026 in ~/luna24 and ~/overseer0711):
```

| File | Lines to change |
|---|---|
| `run24.sh` | 73-74 (`! -name 2024`); log text 63, 155, 161, 166, 181, 198, 215 |
| `box24.sh` | 7 `REPO` → scoped persist checkout (T-B2), 8 `refuted-2024.jsonl`, 30 + 44 + 159 `--min-rok=2024`, 121 `YEAR=2024` |
| `sample24.py` | 23 seed, 39 worklist path, 51 `rok = 2024`, 75 `hasFy2025`, 76 |
| `prior24.py` | 31 (`uctovne_polozky rok = 2025` → `<Y>+1`), 57, 84 |
| `confirm24.py` | 24, 41 |
| `promote24.py` | 30 (label `fy2025-prior` → `fy<Y+1>-prior`) |
| `yearguard24.py` | 42 (`/2024/` path), 57, 65-66, 68 |
| `hold24.py` | 33, 43-46 (split regex, `DEC24`), 91, 133 |
| `zero24.py` | 44, 55, 60 · `hal24.py` 39 · `scale24.py` 25 · `yoy24.py` 15, 38, 41, 48 |
| `cx24.py` | 16, 31 · `rowfix24.py` 17, 56, 73, 80 · `wd24.sh` 7, 10, 14 |
| `repo/scripts/_correct-one-value-2024.mjs` | 26, 42 · `_withdraw-one-value-2024.mjs` 15, 23, 28 |
| `recheck/gap24.py` | 8 universe, 9 worklist, 10 pass-done, 14 `rok=2024` |
| `recheck/cov2910.py` | 9 `rok=2024`, 19 `l24-r*` glob, 23 dormant-zero file |
| `fleet.txt` | the IPv6 list: bind-test each address (T-B8) |

Generic, no change needed: `plan-diff.py` (`YEAR` env), `newonly.py`, `verify.py`, `shrink-ready.py`,
`luna_arm.py` (it uses `prompts/year-<Y>.json`; `year-2023.json` exists), `refetch24.sh` (already
`--min-rok=2023`).

New per year: `refuted-<Y>.jsonl` (empty), `gemini-ledger.jsonl` (empty), `gemini-cap.txt` (the owner's
allowance), `exclude-*.txt` (no-touch lists).

```bash
# start (usage: run24.sh:150-161) — then make sure the env took effect:
ssh marti@148.251.44.100 'cd ~/luna<YY> && LUNA_FIRST=1 bash run<YY>.sh start 80'
ssh marti@148.251.44.100 'bash ~/luna<YY>/run<YY>.sh status; tr "\0" "\n" < /proc/<pid>/environ | grep LUNA_FIRST'
```
The steps of one batch, as FY2024 ran them:
1. Download loop: `sample<YY>.py <k> 950` → `prior<YY>.py` (Y+1 prior-column witness) → `box<YY>.sh fetch <k> 900`
   (retries at 1 500 / 1 500 / 3 000 ms) → `fetch.done`. The run stops if a folder of another year appears.
2. Parse loop:
   1. `sha` + `prep.py`
   2. `box<YY>.sh free` (it links t3-cache answers, runs `seedgem24.py` and `cz-live-manifest.ts --min-rok=<Y>`, then the free ladder)
   3. `box<YY>.sh base`
   4. `opendocs24.py luna`
   5. `box<YY>.sh luna` (`box-render.py` 150 dpi, `luna_arm.py`, 2 passes, rate-limit probe)
   6. `box<YY>.sh withluna`
   7. `box<YY>.sh confirm` (Gemini on the Luna-only filings, `confirm24.py`)
   8. `box<YY>.sh finalize` (`plan-diff`, `newonly`, snapshot, `promote`, `yearguard --apply`, `hold --apply`,
      `dead --apply`, `zero`, a dry run of `cz-ladder-persist --refuted=…`, `rowtxt`) → `READY.txt`

## §4 Review and save

```bash
ssh marti@148.251.44.100 'bash ~/luna<YY>/rc/review.sh <k>'                  # zero lines + vscale on held records
ssh marti@148.251.44.100 'python3 ~/luna<YY>/recheck/heldfix.py <k>:<doc>:right|div1000:<why>'
ssh marti@148.251.44.100 'bash ~/luna<YY>/box<YY>.sh save <k>'               # never 02:15–07:00
```
`save` runs, in order:
1. persist `--commit`
2. `cx` and `rowfix` on `corrections.jsonl`
3. the zero records
4. `facts-pending.txt`
5. `cz-statement-rows-persist.ts --min-rok=<Y> --commit`
6. `verify.py` → `SAVED.txt`
7. `yoy`
8. empty the PDFs of the batch, except the held ones

## §5 Prior-column source

The templates are `~/overseer0711/fillgen.py`, `priorfill*.py`, `prior*.py`, and repo
`scripts/cz-line-items-promote-prior.ts` (fixed at 2025 → 2024 on lines 54-57, 66, 72, 116, 133-135). A Y+1 → Y
copy needs those lines changed. The writer contract is in gates-and-holds.md.

## §6 Sweeps

The SQL for each sweep is in gates-and-holds.md §Sweeps.

## §7 Last mile (overseer method)

```bash
# Luna balance read (usage: lunabal3.py:3). ROWS = [{id, ico, docId, page | pages:"auto"|"first8"}]
ssh marti@148.251.44.100 'CONC=12 timeout 5400 python3 ~/overseer0711/lunabal3.py ROWS.json /var/tmp/<out> medium'
# add ~/luna<YY>/b* to its corpus search globs (lunabal3.py:34-35)
# page renders for the blind Opus read: header + AKTIVA + PASIVA up to 5 pages (valpages2.py), scans pages 1-8 (valpages4.py)
ssh marti@148.251.44.100 'python3 ~/overseer0711/valpages2.py SAMPLE.json /var/tmp/<out>'   # writes OUT/n<NN>-p<q>.png
# writer (usage: v29write.py:1) — copy to v<YY>write.py and change: 12 refuted file, 19 prior year, 21 rok,
# 22-23 LVL + tag text "31.12.<Y>", the INSERT year and x.rok (~26-27)
ssh marti@148.251.44.100 'python3 ~/ov<YY>/v<YY>write.py <MK> <ACCEPTED.json>'          # dry run
ssh marti@148.251.44.100 'python3 ~/ov<YY>/v<YY>write.py <MK> <ACCEPTED.json> apply'    # rollback.sql, ids.txt, fv-before.csv, undo test
```
Writer variants (FY2024 names): `16g` = three reads; `16lo` = Luna plus blind Opus; `16nc` = Opus plus Luna
or the ladder; `17*` = the tag date only. `v27write17eq.py` skips the equal-to-prior hold only for a row that
carries a `dormantProof`.

The rclone remote for R2 is built from env variable NAMES only. Read the file with `sudo -n cat
/etc/bindex/r2-backup.env` inside the command, and never print it:
```bash
RCLONE_CONFIG_R2_TYPE=s3 RCLONE_CONFIG_R2_PROVIDER=Cloudflare RCLONE_CONFIG_R2_ACCESS_KEY_ID=$R2_BACKUP_ACCESS_KEY_ID \
RCLONE_CONFIG_R2_SECRET_ACCESS_KEY=$R2_BACKUP_SECRET_ACCESS_KEY RCLONE_CONFIG_R2_ENDPOINT=$R2_BACKUP_S3_ENDPOINT \
RCLONE_CONFIG_R2_NO_CHECK_BUCKET=true rclone lsf r2:justice-archive/<folder>/<Y>/
# <folder> = the local folder name: try the 8-digit IČO AND the IČO without leading zeros
```
R2 XMLs go through the production importer in report mode (as deploy, no `--commit` = no write):
```bash
sudo -n -u deploy bash -c "cd /home/deploy/ares && node --import tsx scripts/cz-xml-ingest.ts --corpus=<dir> --ico-file=<file> --hold-file=/var/tmp/<run>/hold.txt --min-rok=<Y>"
```

## §8 Facts and duplicates

```bash
sudo -n -u deploy bash -c "cd /home/deploy/ares && timeout 1800 node --import tsx scripts/facts-rebuild.ts --mode=delta --krajina=CZ --ico=<comma list>"
echo "facts rc=$?"     # on its own line, directly after the command (T-B4)
```
```sql
-- duplicates: 0 rows expected
SELECT lpad(trim(ico),8,'0'), count(*) FROM cz.financni_vykazy WHERE rok = <Y> GROUP BY 1 HAVING count(*) > 1;
-- same document in two years
SELECT a.ico FROM cz.financni_vykazy a JOIN cz.financni_vykazy b ON b.ico = a.ico AND b.rok = a.rok + 1
WHERE a.rok = <Y> AND a.field_confidence->>'docId' IS NOT DISTINCT FROM b.field_confidence->>'docId'
  AND a.field_confidence->>'docId' IS NOT NULL;
```

## §9 Measure

Make year copies and change the literals:
- `cov2910.py`: 9, 19, 23;
- `ceiling24b.py`: 5, 17, and `mkceil24b.py`: 5, 8;
- `gapopen24b.py`: 13, 20, 45;
- `r2gap.py`: 10, 22, and `r2new.py`: 6-10.

None of these scripts takes arguments.

```bash
ssh marti@148.251.44.100 'python3 ~/luna<YY>/recheck/cov<YY>.py; python3 ~/ov<YY>/ceiling<YY>.py; python3 ~/ov<YY>/gapopen<YY>.py; python3 ~/ov<YY>/r2gap<YY>.py'
```
