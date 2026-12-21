# Readers, accuracy, cost, rate limits, and the Gemini allowance

## Order (owner rules 2 and 11)

The order is: XML → free text-layer ladder (T1) → free OCR (T2 tesseract) → Luna → Gemini confirm →
Opus page reads.

- Each step reads only what the steps before it left unsettled.
- Jev is OFF.

## Readers

| Reader | Use | Measured | Cost | Limits | Failure modes |
|---|---|---|---|---|---|
| **XML** (`parseXmlZaverka`, `xml-zaverka.ts:466`) | the filer's own typed data | 3 879 agree / 0 disagree / 1 not comparable against the UZ PDF | free | — | no IČO inside; omits zero rows; EUR before the 18.09 gate; only `verze 06.03` / `uv_vyhl 500` tested |
| **Ladder** (`cz-robust-parser.ts`, `certify.ts`) | the text layer and OCR | WRONG 9,5 % → 3,3 % after the oracle work; cannot see a consistent misread (3 hand-found fabrications had identityGap 0) | free | the box has no system tesseract (`tesseract.js` only); OCR 20 pages on the box | row code as value, dash cells, lost minus, merged cells |
| **Luna** `gpt-6-luna` via Codex CLI | second reader; balance cells | gold 367/0 at high ($1,94 per 1 000 docs), 365/2 at medium; 132/132 on a narrow equity-cell question | free (ChatGPT login) | about 100 calls/min per ACCOUNT; one runner at a time; `CONC` 12 = 22,6 filings/min | see traps T-R5, T-R6 |
| **Gemini** `gemini-3.1-flash-lite`, whole PDF, `MEDIA_RESOLUTION_HIGH` | confirm the filings that Luna alone read | gold 359,5 exact / 10 wrong (thinking off); agrees with Luna on 96,7 % of values, and Luna was right in 9 of 11 disputes | 0,0022–0,0044 € per doc (meter average 0,00318 € over 22 774 calls) | prepay; 503 "high demand" is logged as ERR with no retry | ×1000 on whole-crown SVJ forms; prior column when the current one is blank; derived values; silent 402 |
| **Opus 5.5** subagent, blind PNG read | third read; audit; verifier | first reads wrong in 23 of 252 disputes; a third read rejects about 1 in 5 ladder + Luna agreements | about 27 k tokens per firm-year; weekly limit | max 3 in flight; save every 6 items | column naming on 504 (T-R8) |
| **Haiku 5.5** | not used | 367/0 but returns figures from notes-only filings; 2× slower, dearer than Luna | — | — | — |

Calling Luna (`lunabal3.py:62-63`, the same as in `luna_arm.py:68`):
```bash
codex exec -m gpt-6-luna -c model_reasoning_effort=<medium|high> --ignore-user-config --ignore-rules --sandbox read-only \
  --skip-git-repo-check --ephemeral --json --output-schema <schema.json> -o <last.json> -i <page.png>… -- "<prompt>"
```
- Binary: `/home/marti/.local/bin/codex` (0.156.1).
- Log in with `ssh -L 1455:127.0.0.1:1455 box 'codex login'`. The token is in `~/.codex/auth.json`.

Calling Gemini:
- Script: `lunalib/gemini-arm.ts`.
- Key variable name: `GEMINI_API_KEY`, from `ENV_FILE` = `$REPO/.env.local`.
- Ledger: `GEMINI_LEDGER_PATH`. Caps: `GEMINI_BUDGET_EUR` and `GEMINI_RUN_BUDGET_EUR` (default 3 €).

## The Gemini allowance — ask, then hold to it

1. **Before the first paid call, ask the owner for an allowance in €.** Use one AskUserQuestion in Phase 0.4,
   together with the other two questions. Give these facts:
   - FY2024 spent **258,79 €** (`~/luna24/gemini-ledger.jsonl`, cap 302,49) on a pool of 511 664 filings,
     Luna first.
   - FY2025 spent **170,49 €** (`~/luna-run/gemini-ledger.jsonl`, cap 171).
   - The year-Y PDF pool (Phase 0.3).
   - Recommend a pilot cap (for example 10 €).
2. **Pilot:** one batch of about 950 firms. Measure € per batch and the values added per € (FY2024 b73 added
   883 values for 1,04 €). Project the total for the pool.
3. **Ask again with the projection** before you spend above the pilot cap. The owner's answer becomes
   `gemini-cap.txt`.
4. **Each year has its own ledger.** Write `~/luna<YY>/gemini-ledger.jsonl`. Sum EVERY ledger that shares the
   Google project (T-R2). Never add the Mac ledger to the box ledger.
5. **Spend only on what Luna left unconfirmed.** Never re-pay: seed the shared `t3-cache` after each prep,
   and replay cached answers at 0 €.
6. **Outage:** a 402 or 401 from Gemini is a 🔴 lead item at once. A top-up is not permission: read the
   register entry first.

## Legal (log it in the register in the same change-set)

- Page images to OpenAI (Luna): LR-307. OpenAI has no DPA, and LR-307 is open. The classifier once flagged a
  further upload as exfiltration.
- Page images to Anthropic (Opus readers): LR-522.
- Page images to Google (Gemini): the Gemini source entry.
- justice.cz scraping and the request pace: LR-033.
- Personal data on a page (names of directors) goes to these readers. Log it.
