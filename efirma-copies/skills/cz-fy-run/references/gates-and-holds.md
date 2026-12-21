# Gates, holds, the writer contract, and test cases

## Field definitions (production)

| Field | Row (form 500, full or abbreviated) | 504 non-profit | Cash basis (JÚ) |
|---|---|---|---|
| A `aktiva_celkem` | AKTIVA CELKEM, **Netto, current** | Aktiva celkem, **last-day** column | Majetek celkem |
| VK `vlastni_kapital` | A. Vlastní kapitál | A. Vlastní zdroje celkem | Rozdíl majetku a závazků (only if printed) |
| CZ `cizi_zdroje` | B.+C. Cizí zdroje (if only B and C print, their sum, and say so) | B. Cizí zdroje celkem (B.IV Jiná pasiva is INSIDE it) | Závazky celkem |
| D | D. Časové rozlišení pasiv | (inside CZ) | — |

- Whole CZK: `tis. Kč` × 1000.
- Form 500 aktiva print Brutto | Korekce | Netto (current) | Netto (prior). On 500/2002 the headings say
  "Netto 3" = current and "Netto 4" = prior.
- 504 prints "Stav k prvnímu dni" FIRST and "Stav k poslednímu dni" second. Take the last day. Of
  Hlavní | Hospodářská | Celkem, take **Celkem**.
- A blank cell is "not printed", never 0 (owner rule 1).

## The writer contract — a value is written only when ALL of these hold

1. **Two independent readers agree at exact digits** on the column that the heading names as current.
   - A value that a hold touched needs three readers.
   - A value from a výroční zpráva needs two reads; the mechanical reader alone is never enough.
   - No % tolerance. In tolerance math, use `max(1.0, 0.5 · unit)` only to compare a read with a closure.
     Write the READ digits, never the candidate (T-G10).
2. **The identity closes:**
   - A = PASIVA CELKEM;
   - VK + CZ + D = PASIVA, within `max(1, 0,5·unit)`;
   - for 504: A = VK + CZ.
3. **The unit is proven** by a printed header (the note nearest BEFORE the first AKTIVA CELKEM), or by an
   anchor:
   - XML capital row = register `zakladni_kapital`, valid only if it is 1 000 or more;
   - the prior column = the stored Y−1 or the Y+1 prior column;
   - the labour cost against the staff band.
   If no unit is printed and the cells have no haléře grid, hold (`unit-not-printed`).
4. **The period ENDS in Y.** Quote the period line. It must not be a deadline or a compile date.
5. **The entity matches:** the IČO or the name is printed on page 1 of THAT document.
6. **The currency is CZK.**
7. **Not on the refuted list** (`refuted-<Y>.jsonl`, camelCase field names) and not on a sibling no-touch
   list.
8. **Fill-only.**
   - COALESCE per column, or an INSERT `WHERE NOT EXISTS`.
   - A stored value that differs is a hold, never an overwrite. Ask the owner if a verified overwrite is
     needed.
   - The balance is one unit: never put a new VK next to an old A (`newonly.py`).
9. **Not equal to the stored Y−1 or Y+1 row**, unless the row carries a `dormantProof`. The proof needs all
   four:
   - its own docId, different from the other year;
   - balance day 31.12.Y;
   - a drawn-up date of 31.12.Y or later;
   - both columns equal.
   The same document in two years = withdraw from the year it does not belong to.
10. **Firm alive:** `aktivny IS NOT FALSE`.
11. **Tag:**
    - `field_confidence.<MK> = {"at": "<date>", "why": "<evidence>"}`, plus `fieldEvidence` and `level`;
    - `level` is `confirmed-by-three-reads` or `confirmed-by-two-reads`;
    - store printed cents exactly (44947780: A 839 353,26 Kč).

## Holds (re-create `postfilter.py` and `nowd.sh` from this list, then test them on the cases below)

A row is HELD (not written, logged with the reason) when:

- **H1** A is negative on a PDF read. The XML lane stores the filer's negative A as filed, with a caveat
  (LR-038). A negative CZ is NOT held.
- **H2** The heading says thousands but the cells print two decimals (scale doubt). Release only with an anchor
  that proves the unit.
- **H3** The current column is all zero and the other column prints figures.
- **H4** A reader marks "unsure", or a reader's PASIVA CELKEM ≠ its A.
- **H5** The stored row of the same firm and year carries a sibling marker that matches
  `/Wd|Fix|cop(y|ied)|stale|repeat|dup/`. This is the `nowd.sh` check. Note that the plain `copy` pattern
  misses `copiedFiling`.
- **H6** The value equals the stored Y−1 or Y+1 row and the row has no `dormantProof`.
- **H7** The VK or CZ line is blank on the page: the field stays NULL. This is not a hold; it is the ceiling.
- **H8** Mixed units (the balance sheet in crowns and the P&L in thousands, or the reverse): divide only the
  proven side.
- **H9** Foreign currency, a consolidated report, a "mil. EUR" or DKK report: refute it, never convert it.
- **H10** Opening balance (zahajovací rozvaha), interim statement (mezitimní), or a period that ends before 31.12
  and is not a first partial year: refute.

## Test cases (FY2024 / FY2025, expected outcome known — run every new hold or writer on these first)

| IČO · year | Expected | Why |
|---|---|---|
| 11977469 · 2024 | HELD (H1) | prints A −40 497 |
| 03940870 · 2025 | refuted | prints a negative A |
| 25428942 · 2024 | write 324 936 / 328 099 / −3 584 thousand | CZ printed −3 584. The reading −3 163 was B+C plus D 421 (accrual trap) |
| 00536636 · 2025 | 14 346 / 14 579 / −233 thousand, last-day column | 504 form. One Opus read swapped the columns, and the two-reader hold caught it |
| 17729661 · 2025 | 3 342 570 / 2 307 680 / 1 034 900 | two-decimal cells under a thousands heading. The FY2024 row and the P&L prove ×1000 (H2 released by an anchor) |
| 01440861 · 2025 | 316 046 / 186 262 / 129 784 thousand | Luna read 186 292 / 129 754. The sub-rows prove Opus right |
| 64572498 · 2025 | withdrawn | the same document 88707789 serves both years |
| 05123062, 05878675 · 2025 | written (dormantProof) | genuine 2025 filings of dormant firms, values equal FY2024 |
| 44947780 · 2024 | A 839 353,26 Kč | printed cents stored exactly |
| 27467236 · 2025 | CZ NULL | no Cizí zdroje total line printed (rule 1) |
| 26104822 · 2024 | refuted (wrong entity) | the collection held the Jičín firm's statement, doc 93250717 |
| 44444028 · 2024 | keep profit 99 000 | looks like a row code, but the equity reconciles |

## Blind balance read brief (Opus subagent, A / VK / CZ only) — paste into each reader brief

> Work only inside /Users/martinhatlas/Projects/ares. Use absolute paths for every read. Never `cd` then read a
> relative path. Use localhost:3000 if it serves the need. Do not start another dev server unless it is strictly
> necessary, and kill it when done. READ-ONLY: no database, no network, no git. Do not open any file that holds
> stored values.
>
> For each item you get PNG pages of ONE filing (under `.screenshots/<run>/`). Return per item:
> - `periodEnd`, `balanceDay`, `drawnUp` (quote + page);
> - `ico` printed (page);
> - `unit` as printed (quote): `Kč`, `tis. Kč`, `TCZK`, `v korunách`, or none printed;
> - `form`: 500-full, 500-abbrev, micro, 504, JÚ, other;
> - `columns`: the heading text of each number column and which one is CURRENT (500: Netto běžné / "Netto 3";
>   504: Stav k poslednímu dni, Celkem);
> - `A`, `PASIVA`, `VK`, `CZ`, `D`, each with `printed` (exact text, sign, decimals) and `page`. If the form prints
>   only B and C, give both, and give no sum;
> - `checks`: A = PASIVA? VK + CZ + D = PASIVA? (true/false and the gap);
> - `unsure`: a list of the fields you are not sure of, and why.
>
> Rules:
> - A blank cell is `null`. Never compute a missing line. Never use the prior column.
> - Zoom (300 dpi crop) whenever a digit, a sign, a column or a label is not crisp.
> - The IMAGE is the authority over any text layer (text layers drop minus signs and merge columns).
> - Write each result file as soon as the item is done. Save after every 6 items.
> - Paste nothing that you did not see. "Illegible" is a valid answer.

## Sweeps (run over ALL year-Y rows; page-check the hits; fix only what the page proves)

```sql
-- S1 split year: rows whose source period does not end in Y
SELECT ico, field_confidence->>'periodEnd' FROM cz.financni_vykazy
WHERE rok = <Y> AND field_confidence->>'periodEnd' IS NOT NULL AND left(field_confidence->>'periodEnd',4) <> '<Y>';

-- S2 annual reports read by the mechanical reader alone (31.10 brief §4.2): re-read ALL with a second reader
SELECT count(*) FROM cz.financni_vykazy WHERE rok = <Y>
  AND field_confidence->>'docType' = 'vyrocni-zprava' AND field_confidence->>'engine' = 'mechanical';

-- S3 cash-basis receipts as tržby (§4.3): tržby with no balance; then grep the doc text for "Příjmy celkem"
SELECT count(*) FROM cz.financni_vykazy WHERE rok = <Y> AND trzby IS NOT NULL
  AND aktiva_celkem IS NULL AND vlastni_kapital IS NULL AND cizi_zdroje IS NULL;

-- S4 duplicated year (§4.5): same profit AND tržby as Y+1
SELECT lpad(a.ico,8,'0'), a.field_confidence->>'docId', b.field_confidence->>'docId'
FROM cz.financni_vykazy a JOIN cz.financni_vykazy b ON b.ico = a.ico AND b.rok = a.rok + 1
WHERE a.rok = <Y> AND a.cisty_zisk = b.cisty_zisk AND a.cisty_zisk <> 0 AND a.trzby = b.trzby AND a.trzby <> 0;

-- S5 wrong entity: identical non-trivial balance sheets under different IČO
SELECT aktiva_celkem, vlastni_kapital, cizi_zdroje, array_agg(lpad(ico,8,'0'))
FROM cz.financni_vykazy WHERE rok = <Y> AND aktiva_celkem >= 10000000 AND vlastni_kapital <> 0
  AND cizi_zdroje <> 0 AND aktiva_celkem <> vlastni_kapital
GROUP BY 1,2,3 HAVING count(DISTINCT lpad(ico,8,'0')) > 1;

-- S6 ×1000 across years against Y+1 (for FY2023 the neighbour IS stored, so this gate now works)
SELECT lpad(a.ico,8,'0'), a.aktiva_celkem, b.aktiva_celkem FROM cz.financni_vykazy a
JOIN cz.financni_vykazy b ON b.ico = a.ico AND b.rok = a.rok + 1
WHERE a.rok = <Y> AND a.aktiva_celkem > 0 AND b.aktiva_celkem > 0
  AND (a.aktiva_celkem / b.aktiva_celkem BETWEEN 500 AND 2000 OR b.aktiva_celkem / a.aktiva_celkem BETWEEN 500 AND 2000);
-- about 1 010 of 1 169 such FY2024/FY2025 pairs were GENUINE: check the Y+1 prior column before any change

-- S7 negative A and the identity gap
SELECT count(*) FILTER (WHERE aktiva_celkem < 0),
       count(*) FILTER (WHERE abs(aktiva_celkem - vlastni_kapital - cizi_zdroje) > greatest(2000, 0.05*abs(aktiva_celkem)))
FROM cz.financni_vykazy WHERE rok = <Y> AND aktiva_celkem IS NOT NULL AND vlastni_kapital IS NOT NULL AND cizi_zdroje IS NOT NULL;

-- S8 row code as value: values equal to a common row code × 1000
SELECT count(*) FROM cz.financni_vykazy WHERE rok = <Y>
  AND cisty_zisk IN (10000,20000,30000,40000,50000,53000,60000,63000,70000,84000,98000,99000);

-- S9 dissolved firms that still hold a row (expect 0)
SELECT count(*) FROM cz.financni_vykazy f JOIN cz.subjekty s ON lpad(trim(s.ico),8,'0') = lpad(trim(f.ico),8,'0')
WHERE f.rok = <Y> AND s.aktivny = false AND s.datum_zaniku IS NOT NULL;
```

Also sweep, with the scripts named in traps.md:

- the notes attachment read as a statement (T-S1, §4.4 of the 31.10 brief);
- the soft-hyphen minus (`pdftotext -layout`, T-G9);
- an opening balance as the year end (T-G7);
- foreign currency (`fxhold`, `hold24 R8`);
- the year read as a figure (`yearhold`).
