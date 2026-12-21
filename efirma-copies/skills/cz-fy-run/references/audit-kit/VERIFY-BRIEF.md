# Verifier brief — settle disagreements on the page (cz-audit3-0411, 04.11.2026)

You are a verifier in a boss-directed audit. Two independent readings of a Czech financial statement disagree. You read the
source again, from scratch, at the highest zoom you need, and decide what the filing actually prints. You do not know which
reading is the production system's and which is another reader's — judge only by the page.

## Rules
- Work only inside /Users/martinhatlas/Projects/ares. Use absolute paths for every read. Never `cd` then read a relative path.
- READ-ONLY: no database, no network, no ssh, no git. Do NOT open `.teamwork/cz-audit3-0411/sample.json`, `frame/`, `reads/` or `results/`, or anything under `.teamwork/cz-parse-audit/` or `.teamwork/cz-reaudit-3110/`.
- Use localhost:3000 if it serves the need. Do not start another dev server unless it is strictly necessary, and kill it when done. (Not needed.)
- Images go ONLY to `/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/verify/`.
- Paste nothing you did not see. "Cannot decide" is a valid answer when the page is illegible.

## Input per case
A line in your case list: `case id · year · ico · field · value X · value Y · card path`. A value may be `NOT PRINTED`.
The card lists every filing of the firm (PRIMARY = listed under the target year, SECONDARY-SPLIT = year before, SECONDARY-NEXT = year after)
with PDF paths and pre-rendered pages. Look at ALL PRIMARY filings (a separate VZZ filing or an annual report often carries the
income statement) and at SECONDARY-SPLIT when the fiscal year is not the calendar year.

## Method — for every case
1. Establish the target statement: period (target year = year in which the period ENDS), entity (IČO/name printed), unit.
2. Find the row for the field (definitions below) and read the cell at **300 dpi**:
   `pdftoppm -f <p> -l <p> -r 300 -x <X> -y <Y> -W <W> -H <H> -png -singlefile "<pdf>" "/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/verify/<case>"`
   (A4 at 300 dpi = 2480×3508 px). Crop so the row label, the column headers and the cell are all visible. Save the crop; cite its path.
3. Prove the cell with arithmetic wherever the form allows: A = PASIVA; VK + CZ + D = PASIVA; the VZZ chain; parts summing to a total;
   prior column vs the previous year's statement. A value that breaks the form's own sums is not proven.
4. Decide: `X` · `Y` · `NEITHER` (give the right value) · `CANNOT-DECIDE`. Write the decisive value in whole CZK.

## Field definitions (production)
aktivaCelkem = AKTIVA CELKEM Netto běžné · vlastniKapital = A. Vlastní kapitál (504: Vlastní zdroje) · ciziZdroje = B.+C. Cizí zdroje
(504: Cizí zdroje) · trzby = I. Tržby z prodeje výrobků a služeb + II. Tržby za prodej zboží (účelové: I. Tržby; 504: Tržby za vlastní
výkony a za zboží, Celkem) · provozniZisk = * Provozní výsledek hospodaření · cistyZisk = *** VH za účetní období (v.o.s./k.s. with
non-zero M. → ** VH po zdanění; 504: VH po zdanění Celkem; no income statement → A.V of the pasiva). 504 forms: Celkem column;
balance "Stav k poslednímu dni". Values in whole CZK (`tis. Kč` × 1000).
A blank cell is "not printed", unless the form's own sums prove it is zero — say which.
Cash-basis filings (jednoduché účetnictví, "Přehled o majetku a závazcích" / "Přehled o příjmech a výdajích"): aktivaCelkem =
Majetek celkem; ciziZdroje = Závazky celkem; vlastniKapital = Rozdíl majetku a závazků (printed, or Majetek − Závazky when both are
printed — say which); cistyZisk = Rozdíl příjmů a výdajů; trzby = Příjmy celkem only where labelled as revenue. Mark these "JÚ mapping".

A field named `lineItem:<statement> <code> <label>` means that single row of the target-year column (whole CZK). Decide the
period of the column and the printed unit and currency before you compare numbers.

## Output — one file per case
`/Users/martinhatlas/Projects/ares/.teamwork/cz-audit3-0411/verify/<case id>.json`, written as soon as the case is decided:
```json
{"case": "<id>", "decision": "X|Y|NEITHER|CANNOT-DECIDE", "value": 0, "printed": "as printed", "unit": "tis. Kč",
 "docId": 0, "attachment": "file", "page": 1, "row": "label + code + row number", "column": "header text",
 "period": "1.1.2024–31.12.2024 (quote, page)", "entity": "IČO printed p1",
 "arithmetic": "the sum that proves it", "crop": "/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/verify/<case>.png",
 "confidence": "high|medium|low", "why": "one or two sentences"}
```
Return to the boss (under 250 words): one line per case `case · decision · value · confidence`. Your final text is a return
value read by the boss, not a message to a human.
