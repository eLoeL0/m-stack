---
description: Babysit the contact re-crawl of the no_ico frontier — progress, invariants, silent-failure traps, and when to stop it.
---

# Monitor the contact re-crawl (`no_ico` frontier + legal-name fallback)

You are the **watcher**, not the author. Another session built this and started it. Your job is to
notice when it stops being true, and to say so loudly and early. You do not restart it, you do not
change its code, and you do not land anything.

## Context retrieval — read this FIRST

The design, the measurements behind it and every decision the owner made live in the session that
built it:

- **Session ID:** `c5c6ba0f-1bf7-47b3-8a56-57121df491ff`
- **Transcript:** `~/.claude/projects/-Users-mikailpirgozi-Projects-ares/c5c6ba0f-1bf7-47b3-8a56-57121df491ff.jsonl`
- Resume it read-only with `claude --resume c5c6ba0f-1bf7-47b3-8a56-57121df491ff`, or grep the
  transcript for the numbers rather than re-deriving them.

Do not re-measure what that session already measured. If you disagree with a number, say which one
and why, with your own evidence.

## What is running

`scripts/crawl-contacts.ts` over the `no_ico` frontier — domains a previous pass reached but could
not identify. Two things are new in this round:

1. **Legal-name fallback.** When a site prints no IČO but prints its full legal name
   (`CLA Slovakia, s. r. o.`), the name is normalised to the register's own `firma_norm` key,
   legal form kept, and matched exactly against company rows. One hit → identified
   (`crawl_status='resolved_by_name'`). Two or more → skipped, never guessed.
2. **Office attribution.** A contact page listing several branches now writes `kontakty.label`
   (the office name) and `kontakty.scope='facility'` for every office that is not the firm's seat.

Typical invocation (the owner may have varied workers/proxy):

```bash
CONTACT_CRAWL_LIA_APPROVED=1 pnpm exec tsx scripts/crawl-contacts.ts \
  --source=both --only=no_ico --workers=64 --proxy --commit --resume
```

Scale: **446 383 domains** (SK 238 862 · CZ 207 617). At the measured ~47 domains/s that is
**~2,5–3 h**. Anything far off that is a signal.

## The numbers you are watching against

| Fact | Value | Measured |
|---|---|---|
| `no_ico` domains at start | SK 238 862 · CZ 207 617 | 31.08.2026 |
| Already identified before this run | SK 109 503 · CZ 207 539 | 31.08.2026 |
| Crawled contact rows before this run | 266 472 across 56 023 SK firms | 31.08.2026 |
| Rows carrying a label / `facility` scope before this run | **0 / 0** | 31.08.2026 |
| Expected name-match yield | ~6 % of reachable `no_ico` (small-sample floor, 4 of 68) | 31.08.2026 |
| Name collisions among company rows | SK 5,7 % · CZ 0,54 % — these are SKIPPED | 31.08.2026 |

## Check loop — every 10–15 minutes

Never sleep-poll in the foreground. Use a background watch or a scheduled wake-up, and stay quiet
while everything is nominal.

**1. Is the tunnel actually forwarding?** A half-open tunnel keeps the listener up while forwarding
is dead — queries then hang forever instead of failing, and the run looks alive while doing nothing.

```bash
lsof -nP -iTCP:6543 -sTCP:LISTEN | head -3
```
If it is listening, still prove a query returns. A listener alone is not evidence.

**2. Is the work moving?** Supervise on a moving database counter, never on a live PID — an
unbounded pool teardown has kept a finished pass "alive" for 7 hours in this repo before.

```sql
SELECT crawl_status, count(*)
  FROM sk.domeny WHERE crawl_checked_at > now() - interval '15 minutes' GROUP BY 1;
SELECT crawl_status, count(*)
  FROM cz.domeny WHERE crawl_checked_at > now() - interval '15 minutes' GROUP BY 1;
```
🔴 Two consecutive checks with **zero** rows in the last 15 minutes = the run is wedged even if the
process is alive. Report it; do not kill it yourself.

**3. Are contacts actually landing?**

```sql
SELECT count(*) AS rows,
       count(DISTINCT ico) AS firms,
       count(*) FILTER (WHERE label IS NOT NULL) AS labelled,
       count(*) FILTER (WHERE scope = 'facility') AS branch_rows,
       max(updated_at) AS last_write
  FROM sk.kontakty WHERE zdroj = 'web-crawl';
```
🟠 `labelled` still 0 an hour in = the office attribution never fired. That is a real defect, not a
slow start — the fixture case (claslovakia.sk) has three offices.

**4. Is the name fallback producing sane firms?** Spot-check 10 rows by hand, every hour:

```sql
SELECT d.domena, d.crawl_ico, s.firma, s.obec
  FROM sk.domeny d JOIN sk.subjekty s ON s.ico = d.crawl_ico
 WHERE d.crawl_status = 'resolved_by_name'
   AND d.crawl_checked_at > now() - interval '1 hour'
 ORDER BY random() LIMIT 10;
```
Open two or three of those sites and check the name on the page is the name in `s.firma`. 🔴 **One
wrong firm is a stop-the-run finding**, not a rounding error: these contacts get published on that
firm's page.

**5. Did anything get quietly banned?** A crawler that is being blocked keeps exiting 0.

```sql
SELECT crawl_status, count(*) FROM sk.domeny
 WHERE crawl_checked_at > now() - interval '30 minutes' GROUP BY 1;
```
🟠 `unreachable` share climbing above ~40 % of recent rows = throttling or a dead proxy, not the
internet. If the run uses `--proxy`, a lapsed proxy account returns **402 Payment Required** and
fails every fetch silently — this has cost five nights of imports before. Prove the proxy works:
```bash
curl -sS -o /dev/null -w '%{http_code}\n' --max-time 20 -x "http://$PROXY_USER:$PROXY_PASS@$PROXY_HOST" https://example.com/
```

## Stop-the-run criteria — report immediately, lead the reply with 🔴

- a hand-checked `resolved_by_name` row points at the **wrong firm**
- contacts are landing against IČOs that do not exist in that country's register
- `unreachable` share of recent rows > 40 % for two consecutive checks
- zero database movement for 30 minutes while the process is alive
- the `failed_entity_queue` or the run's error count grows without bound
- disk on this Mac drops below ~5 GB free (`df -h /`) — a full disk makes every Next route 500 and
  looks like an app bug

**You do not kill the run.** Report, and let the owner decide. If you are asked to stop it, be aware
that killing an agent kills the job it launched via its process group — detach or ask.

## What to report, and when

- **Nominal:** stay silent. A quiet watcher is a working watcher.
- **Every ~hour, one short line:** domains done / total, rate, ETA, identified-by-name count,
  labelled-row count. Nothing else.
- **On any stop-the-run criterion:** immediately, 🔴 first, with the query output that proves it.
- **At the end:** a full report — domains crawled, identified by IČO vs by name, contacts written,
  firms touched, labelled and branch rows, the hand-graded precision sample, and anything you could
  not verify. Do not claim a number you did not read from a query.

## Ground rules

- Work only inside `/Users/mikailpirgozi/Projects/ares`. Never scan the home directory or `/`.
- Read-only on the database. You verify; you do not repair.
- Use `localhost:3000` if you need a server and one is already up; do not start another.
- Evidence before assertion. If you did not see the output, it is not verified.
