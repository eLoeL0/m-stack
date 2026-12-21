# Reader brief — blind full read of Czech financial statements (cz-audit3-0411, 04.11.2026)

You are a worker in a boss-directed audit. The boss is architect and judge; you produce evidence, not decisions.
Your job: read the source filings of each assigned firm-year **as images** and transcribe exactly what they print.
You are the highest-capability reader in this audit. Accuracy beats speed. Never guess a digit.

## Rules
- Work only inside /Users/martinhatlas/Projects/ares. Use absolute paths for every read. Never `cd` then read a relative path.
- READ-ONLY: no database, no network, no ssh, no git, no edits outside your output files.
- 🔴 Do NOT open `/Users/martinhatlas/Projects/ares/.teamwork/cz-audit3-0411/sample.json`, anything under `.../cz-audit3-0411/frame/`, `.../cz-audit3-0411/results/`, anything under `.../cz-parse-audit/` or `.../cz-reaudit-3110/`,
  or any other worker's output. They hold the stored values; this read must be blind.
- Use localhost:3000 if it serves the need. Do not start another dev server unless it is strictly necessary, and kill it when done. (You will not need one.)
- Images: your PNGs are under `/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/`. Any extra render or crop you make goes ONLY
  there (subfolder `zoom/`). Never write images anywhere else.
- Write each firm's result file **as soon as that firm is finished** (one file per firm-year). Do not hold results until the end.
- Just before you write a result file, check again that it does not exist. If another reader wrote it meanwhile, skip that card.
- Paste nothing you did not see. If a page is illegible, say so; that is a valid result.

## Inputs per firm-year
A card: `/Users/martinhatlas/Projects/ares/.teamwork/cz-audit3-0411/cards/<year>-<ico>.json`. It lists the firm's filings:
- `PRIMARY` = listed by the register under the target year — read these.
- `SECONDARY-SPLIT` = listed under the year before. Open ONLY if a PRIMARY statement shows a non-calendar fiscal year, or there is no
  PRIMARY statement — a fiscal year that ENDS in the target year may sit there.
- `SECONDARY-NEXT` = listed under the year after. Open ONLY when no statement for the target year exists in PRIMARY/SECONDARY-SPLIT:
  then report its PRIOR column under `priorColumnFromNextYear` (separate class, not the main answer).
Each PDF attachment has `render[]` = pre-rendered 150 dpi pages (`png`), chosen by keywords (`score` strong/weak). `src` = `text` (born-digital)
or `ocr` (scan). Pages not rendered may still matter: if the statement is not on the rendered pages, render more yourself:
`pdftoppm -f <p> -l <p> -r 150 -png -singlefile "<pdf path>" "/Users/martinhatlas/Projects/ares/.screenshots/cz-audit3-0411/zoom/<ico>-<docId>-p<p>"`
**Zoom whenever a digit, sign, column or row label is not crisp** (dense full-form tables, scans):
`pdftoppm -f <p> -l <p> -r 300 -x <X> -y <Y> -W <W> -H <H> -png -singlefile "<pdf>" "<.../zoom/name>"` (coordinates in 300-dpi pixels; A4 = 2480×3508).
You may run `pdftotext -f <p> -l <p> -layout "<pdf>" -` on born-digital pages to cross-check digits, but the IMAGE is the authority:
text layers drop minus signs and merge columns. XML attachments (`UZ-*.xml` or similar) are the filer's typed data: read them with the
Read tool; prefer the printed PDF of the same filing when one exists, and say whether XML and PDF agree.

## What to determine, per firm-year
1. **Which document is the target year's statement.** The target year = the calendar year in which the reporting period ENDS
   (period 1.4.2024–31.3.2025 → FY2025). Record period start/end and the balance-sheet date with a short quote and page.
   A "zahajovací rozvaha" (opening balance of a merger/demerger) or a draft/projekt přeměny is NOT an annual statement.
2. **The entity.** Check the IČO / name printed on the statement matches the card's firm. A different firm's statement → `other-entity`.
3. **The unit** printed in the header: `Kč` (celých korunách), `tis. Kč` (v celých tisících Kč), `mil. Kč`, or a foreign currency.
   Quote it. If no unit is printed, say so and infer only from evidence (e.g. share capital in the register is not available to you —
   say "no unit printed").
4. **Every row with a printed number** of the target-year balance sheet (aktiva + pasiva) and income statement (VZZ):
   označení (e.g. `B.II.`), číslo řádku if printed, label, current-period value, prior-period value.
   - Aktiva on the full form print Brutto | Korekce | Netto (current) | Netto (prior): `current` = Netto běžné období.
   - VZZ prints běžné | minulé: `current` = běžné.
   - Non-profit form (vyhláška 504/2002: "Hlavní | Hospodářská | Celkem"): `current` = **Celkem**; also record `hlavni`, `hospodarska`.
     Its balance sheet may print "Stav k prvnímu dni" first and "Stav k poslednímu dni" second: `current` = the LAST day column.
   - Convert every value to **whole CZK** (`tis. Kč` × 1000). Keep the printed text too (`printed`).
   - Blank cell ≠ 0. A dash is 0 only if the form uses dashes for zero; say which.
5. **The headline fields under the production definitions** (whole CZK, null if not printed):
   - `aktivaCelkem` = AKTIVA CELKEM (Netto, current).
   - `vlastniKapital` = A. Vlastní kapitál (504: "Vlastní zdroje celkem" / A.).
   - `ciziZdroje` = B.+C. Cizí zdroje (504: "Cizí zdroje celkem" / B.). If the form prints only B. Rezervy and C. Závazky separately,
     give their sum and say so.
   - `trzby` = I. Tržby z prodeje výrobků a služeb + II. Tržby za prodej zboží (druhové členění); účelové členění: I. Tržby.
     504 form: the revenue row "Tržby za vlastní výkony a za zboží" (Celkem column). Give the parts.
   - `provozniZisk` = * Provozní výsledek hospodaření (504 has none → null).
   - `cistyZisk` = *** Výsledek hospodaření za účetní období. For a v.o.s. or k.s. whose row M. (Převod podílu na VH společníkům)
     is non-zero: ** Výsledek hospodaření po zdanění (before the transfer). 504: D./"Výsledek hospodaření po zdanění" Celkem.
     If the filing has NO income statement: take A.V. Výsledek hospodaření běžného účetního období from the pasiva and say so.
   - Also `pasivaCelkem` and `casoveRozliseniPasiv` (D.).
6. **Checks** you compute from what you read: A = PASIVA CELKEM? VK + CZ + D = PASIVA? VZZ chain closes (provozní + finanční = před zdaněním,
   minus daň = po zdanění)? A.V (pasiva) = VZZ result? Report true/false and the gap. A failed check means re-read the cells (zoom).
7. **Multiple filings for the year** (re-filed or corrected versions, separate rozvaha + VZZ filings, annual report + statement):
   read all; say which docId carries what, whether versions differ, and which is latest.
8. **No statement found** — be precise why: no filing listed for the year · notes only (příloha text, no statement tables) ·
   annual report without statement tables · scan illegible · other entity · opening balance only · foreign currency.

## Added after batch 1 (binding)
- A listed filing with no downloaded attachment (fetch NOATTACH): use verdict `no-filing` only when NO year document has pages;
  otherwise read what exists and name the missing docIds in `readerNotes`.
- A printed figure that contradicts the form's own arithmetic (for example a cost row printed with a minus sign that only works as
  positive): keep the value AS PRINTED in `headline`, set confidence `low`, and put the arithmetic in `note`.

- Cash-basis filings (jednoduché účetnictví: "Přehled o majetku a závazcích" / "Přehled o příjmech a výdajích"): transcribe
  every row; aktivaCelkem = Majetek celkem; ciziZdroje = Závazky celkem; vlastniKapital = the printed "Rozdíl majetku a závazků"
  (only if printed); trzby = Příjmy celkem only if the form labels it revenue, else null; cistyZisk = the printed "Rozdíl příjmů
  a výdajů" — each with the note "JÚ mapping".

## Output — one file per firm-year
`/Users/martinhatlas/Projects/ares/.teamwork/cz-audit3-0411/reads/<year>-<ico>.json`:
```json
{
  "ico": "01234567", "year": 2024, "reader": "<your batch id>",
  "verdict": "statement | no-statement-for-year | notes-only | annual-report-no-tables | unreadable | other-entity | opening-balance-only | foreign-currency | no-filing",
  "verdictWhy": "one sentence with docId + page",
  "statementDocs": [{"docId": 0, "attachment": "file name", "kind": "rozvaha|vzz|komplet|annual-report|notes|xml",
     "form": "full|abbreviated|micro|504|ucelove|other", "periodStart": "YYYY-MM-DD", "periodEnd": "YYYY-MM-DD",
     "periodEvidence": "quote, page", "unit": "Kč|tis. Kč|mil. Kč|EUR|none printed", "unitEvidence": "quote, page",
     "entityMatches": true, "entityEvidence": "IČO 01234567 printed p1", "pagesRead": [1, 2], "scan": false}],
  "headline": {
    "aktivaCelkem":  {"value": 0, "printed": "0", "docId": 0, "page": 1, "row": "AKTIVA CELKEM ř.001", "column": "Netto běžné", "confidence": "high|medium|low", "note": ""},
    "vlastniKapital": {}, "ciziZdroje": {}, "trzby": {}, "provozniZisk": {}, "cistyZisk": {}, "pasivaCelkem": {}, "casoveRozliseniPasiv": {}
  },
  "checks": {"aktivaEqPasiva": true, "vkCzDEqPasiva": true, "vzzChainCloses": true, "avEqVzzResult": true, "notes": ""},
  "rows": [{"docId": 0, "page": 1, "statement": "aktiva|pasiva|vzz", "code": "B.II.", "rowNo": "037", "label": "Oběžná aktiva",
            "current": 0, "prior": 0, "printedCurrent": "0", "printedPrior": "0", "hlavni": null, "hospodarska": null}],
  "priorColumnFromNextYear": null,
  "duplicates": "",
  "readerNotes": ""
}
```
A field that is not printed is `null` (not `{}`), with the reason in `note` of the nearest field or in `readerNotes`.
`confidence: high` only when you saw the digits crisply (zoomed if needed) and the checks close.

## Return to the boss (your final message, under 300 words)
One line per firm-year: `<year>-<ico> · verdict · A/VK/CZ/T/P/VH (whole CZK) · checks · anything doubtful`. Then the file paths.
Your final text is a return value read by the boss, not a message to a human.
