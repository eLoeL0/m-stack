---
name: ticket
description: Use when the user runs /ticket, or hands over one or more specific eFaktura support tickets, client complaints, bug reports or helpdesk threads to be diagnosed, fixed in the code and answered — pasted ticket text, a ticket number, screenshots, or a forwarded client e-mail about FA, eDoklad, web, moja, API, Peppol, bank, import, export or billing behaviour.
argument-hint: "<ticket number(s) | pasted ticket text | screenshot> [/teamwork-codex]"
---

# /ticket: solve a support ticket end to end

**Done means:** every ask closed with proof, the same fault fixed everywhere, nothing else broken,
and a reply the client understands that is **100 % true**. A green test alone is none of that.

**Talk simply.** Everything you show the user is TL;DR first, short words, short lines. Depth lives in
the proof (`file:line`, a number, a screenshot), never in long text. The gates below are never skipped,
not even for "small" or "urgent" tickets.

**Show it, do not only say it.** Every time you explain something to the user (a finding, the cause,
a fix, a proposal, context, a footnote), put a marked screenshot inline with `![…](<abs path>)`.
Marked means boxes **plus a short text label** on each box: what it is and why it matters
(„Wrong: should be 30 days", „Click here", „Works on Free"). A proposed fix is drawn on the real
screen before it is built (see „Proposal shots" in step 8). No screen exists (a cron, an e-mail
nobody saved, SQL only) → render the nearest real thing (the e-mail HTML, the PDF, the query
result) or write `Screenshots: none, <why>`. Prose alone about a screen is not an explanation.

**Repo:** the work always happens in `/Users/martinhatlas/Projects/eFaktura`. Every relative path and
command in these files is relative to it. If the session started in another project, use absolute
paths and `git -C` / `pnpm -C` on that folder. The `efaktura-*`, `sales-reply` and `ticket-*` skills
named here are in `/Users/martinhatlas/Projects/eFaktura/.claude/skills/<name>/SKILL.md`, and the memories
are in `/Users/martinhatlas/.claude/projects/-Users-martinhatlas-Projects-eFaktura/memory/<name>.md`. Read them there.

Files in this folder, read when a step says so:
- `system-map.md`: where each kind of ticket lives, twin screens, blast-radius commands, danger zones.
- `pab-template.md`: the short brief before "go" (PAB), plus the Hard? / Risky? scale.
- `sceptic-brief.md`: the brief for the sceptic who must sign off the reply.
- `history.sql`: search past tickets like this one.
- `mark-shot.mjs`: boxes with text labels on screenshots (red issue · green dashed proposal · blue info), plus a banner. `duo-shot.mjs`: before → after picture from real screenshots. `shots-viewer.mjs`: one-click viewer + overview image.

## The flow

```dot
digraph ticket {
  rankdir=TB;
  intake [label="0 Intake: ticket, images, title,\nthread, asks, past tickets" shape=box];
  investigate [label="1-5 Brainstorm, reproduce, locate,\nintended behaviour, width sweep" shape=box];
  code [label="Code change needed?" shape=diamond];
  pab [label="6 PAB, then STOP" shape=box];
  gate [label="User said go?" shape=diamond];
  impl [label="7 Build in a lane (tests first)" shape=box];
  gates [label="8 All checks green, screenshots" shape=box];
  reply [label="9-11 Audit, reply draft, walk it yourself,\nclean words, sceptic rounds, verdict" shape=box];
  report [label="12 Final report + Test it\n+ footnotes" shape=doublecircle];
  sent [label="User: sent" shape=diamond];
  after [label="13 Fix the footnote bugs" shape=box];

  intake -> investigate -> code;
  code -> pab [label="yes"];
  code -> reply [label="no: answer only"];
  pab -> gate;
  gate -> pab [label="changes"];
  gate -> impl [label="go"];
  impl -> gates -> reply -> report -> sent -> after;
}
```

## Team: you are the boss, workers do the typing

Load the `teamwork` skill at intake (`teamwork-codex` when the user added it). You stay architect and
judge: you write the briefs, you re-run every check yourself, a worker's "green" is a claim.

| Worker | When | How |
|---|---|---|
| **Sceptic** | every ticket, before any reply verdict | `Agent` (so you can `SendMessage` the next rounds), brief = `sceptic-brief.md` |
| **Coder** | after "go", one per separate file set (cap 3) | routed per the teamwork table; brief carries the PAB, file ownership, lane path, absolute paths, tests first, real gate output |
| **Scout** | only when the width sweep or history spans many files | read-only, conclusions only |

## 0 Intake

1. **Get the whole ticket.** Bare number → read it read-only per `efaktura-helpdesk`. Never guess a ticket from its number or subject.
   **Read the team chat too** (`support_ticket_team_messages` joined on `ticket_id`, with author e-mail and `created_at`): a teammate's note there ("napíš, že…") is an ask for the ledger (step 7). Missed on #1114, 21.10.2026.
   **Ticket link:** `select id from support_tickets where ticket_number = <n>` → `https://efaktura.sk/owner/tickets/<id>` (CZ: `https://efaktura.cz/owner/tickets/<id>`).
2. **See every image.** Run `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-attachments.sh <n>` (CZ ticket: `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-attachments.sh --cz <n>` → folder `cz-<n>`) **alone on its own line** (chained, it gets blocked). Then Read **every** file in `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/client/` and every image the user pasted. Note one line per image: what it shows. An image you could not open (download failed, skipped, `<img>` link in the e-mail body) goes under 🔴 at the top: "cannot see image X, please paste it". Never answer around an image you did not see.
3. **Rename the chat:** `xirp session update "$CHIRP_SESSION_ID" --name "#<n>: <2-3 English words>"` (e.g. `#1058: eDoklad filter request`). Several tickets: `#1057 + #1058: reminders, Peppol login`. `$CHIRP_SESSION_ID` empty → say once: "type `/rename #<n>: …`".
4. **Thread recap.** Thread went back and forth (more than one client message, or someone already answered)? Write it as a thread, one line each, ≤12 words, oldest first:
   `👤 12.10 Client: …` · `💬 13.10 Roman: …` · `📝 13.10 Miki (internal note): …` · `☎️ 14.10 call: …`. Long thread → fold the oldest into one line.
5. **Recheck ownership** (assignee, new teammate replies, `git log origin/main --grep "#<n>"`), per memory `ticket-takeover-recheck`. A teammate on it → ask the user first.
6. **Todo list** before any edit: one item per step, plus one per ask.
7. **Ask ledger.** Every ask from the client AND the user, in their words, side remarks too. These become the table rows.
8. **Past tickets.** Copy `history.sql` to `/Users/martinhatlas/Projects/eFaktura/.claude/tmp/history-<n>.sql`, set 2-5 word stems (with and without diacritics) and the ticket number, run `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-query.sh /Users/martinhatlas/Projects/eFaktura/.claude/tmp/history-<n>.sql`. Read the top 3 real matches (SK only; CZ has no search yet). For each: what the colleague found and replied, and when.
   **Careful, old answers go stale.** A past answer is a hint, never proof. Reuse it only after you checked it is still true today: same screen and button names now, `git log --since=<its date> -- <files>` shows no change that breaks it. Prices never from old replies, only `scripts/sales-quote.ts`.
9. **Found-on-the-way list.** A bug or oddity nobody asked about, and not the same fault as the ticket → note it, do not fix it now. It becomes a footnote under the reply (`¹ ²`) and gets fixed after the user says "sent" (step 13).

## 1 Brainstorm frames the work

Invoke `superpowers:brainstorming` before reading code. Map: intent = what the client is trying to get done · classify out loud (most tickets are **bounded**; an interface, data model or cross-app flow change is **architectural** → spec in `docs/superpowers/specs/YYYY-MM-DD-ticket-<n>-design.md`, then `superpowers:writing-plans`) · questions only what code, data and history cannot answer · the PAB is the design gate. Bug ticket → also `superpowers:systematic-debugging`: no fix before a root cause.

## 2 Reproduce

- **Make the client's numbers add up.** Derive their exact wrong figure from the code. Their exact number = you found the cause.
- Best proof: a failing automated test with the client's case. Next: the local app showing the same screen (`efaktura-local-verify`, local dev DB, yours to seed). Production is read-only.
- Label every claim **Reproduced / Read in code / Assumed**. An assumed cause never reaches the plan.
- Cannot reproduce → say so, rank the guesses, and turn the one or two deciding facts into questions for the client.

## 3 Locate exactly

The whole chain: screen (app → menu → URL) → UI `file:line` → API route → service or query → table and column. Start at `system-map.md` §1. Read code on `origin/main`, not the possibly stale main checkout. The fault often sits one layer below the symptom.

## 4 Intended behaviour

Sources in `system-map.md` §4: tests, comments, `git log -S`, specs, KB cards, known-issues ledger, law, past tickets (step 0.8).
- Any source says it is deliberate, or sources disagree → **🟣 decision for the user**. Quote it. Do not pick.
- Correct behaviour, client misunderstood → **works as designed**: no code, the reply shows how to get what they want.

## 5 Width sweep and connections

- **Width:** the fault is a pattern until proven single. Walk every axis in `system-map.md` §2 and search the same pattern. Fix it once at the shared root. Every hit goes on the PAB "Same fault also in" line. Never narrow silently: a multi-day width → offer "all now" vs "client's screen now + named follow-up".
- **Connections:** for every symbol, endpoint, query or component you change, list who uses it (`system-map.md` §3). Each gets a check in step 8. The riskiest one goes on the PAB Risk line.
- **No hidden side effects:** every visible change is named in the PAB and approved, or it does not ship.

## 6 PAB, then STOP

Write the PAB per `pab-template.md` (Hard? / Risky? first, TL;DR, thread, table, past tickets, cause, fix, risk). Show it on screenshots, inline: the broken screen with the fault labelled (`A1-before-…`), and every 🛠 fix as a **proposal shot** (`A1-proposal-…`, step 8) so the user approves a picture, not a sentence. Then **wait for an explicit "go"**. No product edits before it, no "started while you read". Urgency shrinks the plan, never the gate. A 🧭 idea that goes beyond the fastest fix is marked 🧭 and never bundled into "go" unless the user picks it.

## 7 Build

- **Lane:** worktree off fresh `origin/main`, branch `fix/ticket-<n>-<slug>`, own `pnpm install --frozen-lockfile --prefer-offline`, `.env*` per `efaktura-local-verify`.
- **Tests first:** client's case red, then green. One test per "in fix" place.
- **Exactly the approved plan.** Something new turns up → stop, add it to the PAB, get the delta approved.
- Danger zones (`system-map.md` §5) → load the sibling skill first (`efaktura-migrations`, `efaktura-tenancy-rls`, `efaktura-billing`, `efaktura-peppol`).

## 8 Checks and screenshots

Run all of it in the lane after the last edit, read each real result. Report it as one **Gates** line with real numbers. Red → fix → rerun everything.

| # | Check | How |
|---|---|---|
| 1 | Client's case | new tests: red before (pasted), green after |
| 2 | Merge gate | `bash <lane>/.husky/pre-push` |
| 3 | Users of what you changed | their tests, by file |
| 4 | SQL / DB code | run it on the local dev DB |
| 5 | Shared package or build config touched | `pnpm turbo build --filter=@efaktura/fa... --filter=@efaktura/edoklad... --filter=@efaktura/web...` |
| 6 | Migration | `pnpm check:db` + `efaktura-migrations` |
| 7 | Real screen | the client's steps + one twin screen; phone width if layout moved |
| 8 | PDF / e-mail / UBL touched | make one and look at it; UBL through `pnpm validate:peppol` |
| 9 | Playwright spec exists | `pnpm test:e2e -- <spec>` |

Fails on clean `origin/main` too → pre-existing, say so. Skipped row → say which and why.

### Screenshots: one click, all of them

- **Folder:** `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/` (CZ: `cz-<n>`). Git-ignored. Production shots show client data: they never leave this folder.
- **What:** every 🛠 row → a **duo** (`A1-duo-…`, the preferred proof, see below), built from the broken screen (`A1-before-…`) and the fixed one (`A1-after-…`). Every 💬 row that sends the client to a screen → that screen with the button. Layout moved → `…-phone.png` at 375 px.
- **Box + label** on the exact spot (value, button, error line), at most 3 per shot, on the full screen. Every box gets a label of ≤8 words that says what to see („Today: 14 days, should be 30"). Kinds: `issue` red solid (wrong / proof spot, default) · `fix` green dashed (proposed change) · `info` blue (where to click, context). An optional `banner` names the state („Today on production", „After the fix", „PROPOSAL, not built yet"):
  ```js
  import { markedShot } from '/Users/martinhatlas/Projects/eFaktura/.claude/skills/ticket/mark-shot.mjs';
  await markedShot(page, [
    { locator: page.getByRole('button', { name: 'Odoslať znova' }), label: 'Click here to resend', kind: 'info' },
    { locator: page.getByText('14 dní'), label: 'Wrong: settings say 30 days' },
  ], '/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A2-before-due-days.png', { banner: 'Today on production' });
  ```
  A label covers another marked element → add `place: 'below'` (or `'above'`) to that target.
  Existing image (client shot, PDF render, an earlier shot): `node /Users/martinhatlas/Projects/eFaktura/.claude/skills/ticket/mark-shot.mjs <in.png> <out.png> [--banner "text"] '<x%,y%,w%,h%>[@issue|@fix|@info][/above|/below][=label]' …`, for example `'62,48,30,6@fix/below=PROPOSED: PRO lock here'`.
- **Proposal shots** (before "go", in the PAB and for footnotes): the real screen with the proposed change drawn on it, banner „PROPOSAL, not built yet". Best: change the live DOM to look like the fix (`page.evaluate` adds the badge, swaps the text, hides the button), mark it `kind: 'fix'` with a „PROPOSED: …" label, then `page.reload()`. Fallback: a green dashed box + label on a real shot. Never a hand-drawn HTML mock-up of the whole screen. Name `<ask>-proposal-<what>.png`.
- **Name:** `<ask>-<before|after|proposal>-<what-it-shows>.png`, kebab-case. Debug shots go in `debug/`, never at the top level.
- **Open every file** (Read it) before you list it: right record, proof visible, box on it, no login page, spinner or error toast.
- **Build the viewer** after the last shot: `node /Users/martinhatlas/Projects/eFaktura/.claude/skills/ticket/shots-viewer.mjs /Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>`. It writes `00-overview.png` (all our shots stitched, labelled) and `index.html` (one window, side panel on the left, arrow keys, client images included).
- **Every file is a link.** Write `[A1-after-x.png](file:///Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/1058/A1-after-x.png)`: the file name as text, a `file://` URL with the full path as target. A plain path, `…/ticket-shots/` or `~/…` cannot be clicked.

### The duo: the preferred proof for every 🛠 row

A duo is one picture a 12-year-old understands: the real screen before the fix, an arrow, the real screen after the fix. Its parts, in this order:

1. **Title:** what you do, in everyday words. „You check invoice 2026T10 in eDoklad. Then you open Faktúry."
2. **Left:** red tag „BEFORE THE FIX", the app logo, then the crop of `A1-before-…` with the red box on the wrong value.
3. **Arrow.**
4. **Right:** green tag „AFTER THE FIX", the app logo, then the crop of `A1-after-…` with the red box on the same spot.
5. **One sentence under each side:** what the word on screen means, and whether it is right. „Faktúry still says „Nová", which means not checked."

**Real pixels only.** Both sides are crops of screenshots of the running app (`markedShot` on `origin/main` and on the lane, same record, same steps, same crop). A client's own screenshot can be the left side. The tool adds only the title, tags, arrow and sentences.

**Crop to the proof:** the table header plus the row that changed. If the number and the status sit far apart, give two crops from the same shot: they sit next to each other.

```bash
node /Users/martinhatlas/Projects/eFaktura/.claude/skills/ticket/duo-shot.mjs \
  /Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A1-duo-<what>.png \
  '{"title":"You check invoice 2026T10 in eDoklad. Then you open Faktúry.",
    "before":{"file":"A1-before-x.png","crop":[[33,546,610,216]],"say":"Faktúry still says „Nová“, which means not checked."},
    "after":{"file":"A1-after-x.png","crop":[[33,546,610,216]],"say":"Faktúry now says „Skontrolovaná“, which means checked."}}'
```

`crop` = `[x, y, w, h]` in pixels of that file. The logo at the top left of the shot is added by itself. `"app":false` skips it, for a PDF or an e-mail. Open every duo (Read) before you list it: right row boxed, text readable, nothing cut off.

## 9 Resolution audit (silent, only a "no" reaches the report, at the top)

1. Every client and user ask closed with proof, every row typed 🛠 or 💬.
2. Cause, not symptom: no other entry point from the width sweep still breaks.
3. The client's existing records: do they show the fix, or only new ones? (A backfill is a 🟣 decision.) Caches, Vercel skew, old phone builds?
4. Every width row fixed and tested, or explained.
5. Known-issues row (`docs/quality/product-experience-known-issues.md`) and KB cards whose `sources` changed (`pnpm tsx scripts/check-knowledge-staleness.ts`, then `pnpm kb:index`).
6. Every word of the reply true at the moment its verdict says to send it.

Any "no" → back to step 7, or at the top of the report as not done.

## 10 Ready vs resolved (never merge the two)

- **Fixed locally:** all checks green, audit passed → `🟢 #<n> FIXED, READY TO SHIP`, reply verdict `⏳ SEND AFTER the fix is live and re-checked on production`. Ship only on the user's word (team push conventions).
- **Fully resolved:** shipped, deploy confirmed live (`efaktura-deploy`; an unconfirmable Railway change is said plainly), the client's screen checked on production without saving, `-after-prod` shot, certainty check re-run on production → `✅ #<n> FULLY RESOLVED`, verdict `✅ SEND NOW`.

## 11 The client reply

Running /ticket is the request for a draft. You never send or store it. Every ticket gets one.

### 11a Draft
Save it to `/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/reply.txt`. Shape: greeting per `apps/api/src/services/support/knowledge/voice/support-reply-style.md` (client's language, "Dobrý deň, pani Priezvisko,") · one line thanks or short apology if it was our fault · what was wrong, 1–2 everyday sentences · what we did and when they see it (write it for the moment it is sent: a fix not live yet still says "už je opravené" with verdict ⏳) · what they do, step by step, and whether old records are fixed · one closing line · `Tím eFaktúra` alone on the last line. 5–8 short lines. Only their ask: nothing from the footnotes, no other bugs. No internal words (API, endpoint, deploy, commit, cache, bug, SQL, database, worker). Check `docs/sales-kb/forbidden.md`.

### 11b Walk every path yourself
Every step the reply gives the client, you click yourself, in that order, before anyone signs off.
- **Production, as the client sees it:** your Chrome (`claude-in-chrome`), on the user's demo firm, look only, never save. It shows the real plan, view mode and live code. Chrome shots save no file.
- **Saved proof:** headless Playwright on the local app at `origin/main` (or the lane) with `markedShot`.
- **Button names exactly as on screen**, cross-checked in `apps/<app>/messages/sk.json`, in „…" quotes.
- **Hidden buttons get a location.** Behind ⋯ or "Viac akcií", on another tab, below a scroll, in the phone menu, only in a view mode (simple / accounting / full), only on a plan or role, only after another step. The reply says where, e.g. „vpravo hore pod tlačidlom ⋯ zvoľte „Poslať upomienku"". It also says what makes it show when the client might not see it.

### 11c Clean the words
- **No em dash (—) or en dash (–)** in the reply. Check: `grep -nE '—|–' /Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/reply.txt` must print nothing. Replace with a period, comma or "a".
- One idea per sentence, ≤20 words. One step per line. No word a tired client could misread. No hedges ("asi", "malo by", "pravdepodobne"): prove it, cut it, or ask the client.

### 11d Certainty check: prove every claim
List every claim (fact, step, button, menu, link, number, price, plan, date, promise) and prove each with something **seen in this session**:

| Claim | Proof that counts |
|---|---|
| Button, menu, screen name | `sk.json` **and** seen on screen (11b) |
| Steps | clicked yourself in that order (11b) |
| "Už je opravené" / "funguje" | live on production and seen there |
| Price, plan, limit | `scripts/sales-quote.ts`, `docs/sales-kb/facts.md` or plan code |
| The client's own data | read from production, read only |
| Law, tax, deadline | the source, quoted |
| Something a past ticket said | re-proven today (step 0.8) |

Money, tax, law, deadlines, "fixed" and the client's data need **two** independent proofs.

### 11e Sceptic rounds until full sign-off
Spawn the sceptic with `sceptic-brief.md` (thread, asks, `reply.txt`, the claim → proof list, screenshot folder). It answers `SIGN-OFF` or `OBJECTIONS`.
- For each objection: bring new proof (a shot, an `sk.json` line, a `file:line`, a query) or change the draft. Then `SendMessage` the same sceptic: your answers + the new draft. Repeat.
- **Stop only at `SIGN-OFF` with zero objections.** Any edit to the reply after sign-off → one more round.
- **Stuck:** the same objection twice and nothing new can prove it → stop. Verdict 🔴 NOT READY, show the user the objection word for word.
- Its "cleaner way" is real input: if it is better for the client, change the reply; if it changes the fix, it goes to the user as 🟣.

### 11f Verdict: 100 % or not ready

| Verdict | When | Line |
|---|---|---|
| ✅ SEND NOW | N/N proven, all true **today**, sceptic signed off | `**Reply:** ✅ SEND NOW · 9/9 proven · sceptic ✓ (3 rounds) · open ticket → https://efaktura.sk/owner/tickets/<id>` |
| ⏳ SEND AFTER | N/N proven, "fixed" only locally | `**Reply:** ⏳ SEND AFTER the fix is live and I re-check it · 9/9 proven · sceptic ✓` |
| 🔴 NOT READY | any claim unproven, or no sign-off | `**Reply:** 🔴 NOT READY · <the claim or objection> · 7/9 proven` (also 🔴 at the top) |

✅ always carries the ticket link. "Almost sure" is 🔴.

**📞 Call mark, always.** The reply promises a call, offers one, agrees to the client's call request, proposes or confirms a call or meeting time, or asks for a number to call → the verdict line carries `📞 PROMISES A CALL` right after the verdict word, on ✅, ⏳ and 🔴 alike. Give the quoted words, who must call, and when:
`**Reply:** ✅ SEND NOW · 📞 **PROMISES A CALL:** „Zavoláme vám na číslo z vašej správy“ · who calls: <name> · when: <time, or "no time set"> · 9/9 proven · sceptic ✓ · open ticket → …`
No call in the reply → no mark. The sceptic's `CALL:` line (sceptic-brief) decides; if it says yes, the mark is there. Why: once it is sent, somebody owes the client a call (#1559: the e-mail of 09.11 promised a call, and the call was still not made 4 h after the due time).

## 12 Final report

Everything above the reply fits on one screen. This order:

````markdown
**#<n> > <what was broken, ≤6 words> > <READY TO SHIP | FULLY RESOLVED | ANSWER ONLY | BLOCKED>**

---
🔴 <anything not done, only if any, always first>

**Hard?** 🟢 No · <why>   **Risky?** 🟢 Low · <why>
**TL;DR:** <≤25 words: what was wrong, what we did, when the reply can go>

<Thread so far, only if it went back and forth>

| # | They ask | Solution | Type | How we know |
|---|---|---|---|---|
| A1 | … | … | 🛠 Code change | a test + 📸 1 |

**Before → after** (one duo per 🛠 row, shown in the reply, not only linked)
![A1: <what it proves>](/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A1-duo-….png)

**All screenshots:** 🖼 [index.html](file:///Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/index.html)
- Overview: [00-overview.png](file:///Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/00-overview.png)
1. [A1-after-….png](file:///Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A1-after-….png) · <what it proves> (A1)
**Gates:** <one line, real numbers; red or skipped rows in full>

**Reply:** <verdict line from 11f>
```text
<client reply, paste-ready>
```

🟣 <decision, only if one is open>

### 🧪 Test it
1. <exact link> → **<button>** → **<button>** → you see <what>
2. … (at most 3)
<dim>Log in `dev@efaktura.local` / `DevPassword123!` → `dev-firma` · servers FA :3071 · API :3001 · stop `kill <pids>`</dim>

🧭 <beyond the fast path, only if any: one line each, never needed to close the ticket>

---
**Found on the way** (not in the reply, fixed after you send it)
¹ 🔴 **CRITICAL** <bug, super simple> · <why it matters> · ![¹](<abs path to its marked shot>)
² 🟡 <bug> · <why> · ![²](<abs path>)
````

- The table is the PAB table, with Solution = what was done and How we know = the proof in plain words.
- No screen to show → `Screenshots: none, <why>`.
- **Test it** rules: an exact link (record, tab, `?query=`), never a homepage · button names as on screen · "you see" says the thing to look for · money and dates as `1 234,56 €` / `dd.MM.yyyy`. Host by where the code is: lane not shipped → `http://localhost:<port>` served **from the lane** (check with `lsof -a -p "$(lsof -ti tcp:3071 -sTCP:LISTEN | head -1)" -d cwd -Fn`; a port held by another session → do not kill it, give the "after shipping" link and say so under 🔴) · shipped → `https://fa.efaktura.sk/…` · no code change → production if reachable. Ports are fixed: API 3001 · web 3070 · FA 3071 · eDoklad 3072 · sklad 3073 · autopark 3074 · developers 3075 · moja 3076 (login) · eúčto 3078. Seed the client's case locally so the link opens a real record. Open every link yourself first.
- **Footnotes:** only the found-on-the-way list (step 0.9), each verified (a hunch is checked or dropped), each with a marked shot of the fault, and each with a severity dot (scale in step 13). None → leave the block out.

## 13 After the user says "sent"

**First reply after "sent": the footnote list, each marked so the user knows what must be tackled.**

| Mark | When | Meaning |
|---|---|---|
| 🔴 **CRITICAL: must fix** | wrong money, tax, VAT or legal output · data lost, wrong or in the wrong firm · tenant or security leak · a client-facing error or dead end on a common path (users hit it and get stuck) · something our reply or KB tells clients that is now false | Tackle it. It leads the list and returns at the top of every later reply until fixed or the user drops it. |
| 🟠 should fix | a real defect with a workaround, or on a rare path | Fix soon, the user picks when. |
| 🟡 nice to fix | cosmetic, wording, a missing hint | Only if cheap. |

Each footnote line: mark · what is wrong in one simple sentence · who hits it and how often (a prod count when you can get one, read-only) · its marked `before` shot and, for 🔴 and 🟠, a **proposal shot** of the fix, inline. Critical first, then by mark. Then end with `## Options` (fix the 🔴 one now is the recommended option).

Then take the footnotes one by one, per the global "noticed a problem" loop: a small fix → its own lane and its own short PAB (the go-gate still applies) · a big one → its own ticket or 🟣 with the diagnosis. Never inside the sent ticket's lane.

## Several tickets at once

- One lane, one sceptic, one todo group per ticket. The title lists all numbers.
- **Post each ticket's final report the moment it is ready.** Do not hold it for the others. End that message with the ⏳ line for the rest.
- **Two finish together:** first a short overview, one line per ticket (`🎫 #1057 · reminders · Hard 🟢 · Risky 🟢 · ✅ SEND NOW`, plus ` · 📞` when that reply promises a call), no reply text, no Test it. Then the first ticket in full, then the second. Do not repeat the overview inside the full reports.
- **Keep them apart:** each report starts with its own `## 🎫 #<n>: <title>` heading and a `---` rule. Never mix two tickets in one table or one reply block.

## Red flags

| Thought | Reality |
|---|---|
| "Urgent, skip the approval" | Urgency shrinks the plan, never the gate. |
| "The comment says deliberate, but it's wrong" | Deliberate + client disagrees = 🟣. Quote both. |
| "I saw the image in the e-mail list, close enough" | Read every image file. Not seen = 🔴 at the top. |
| "A colleague answered this in September" | A hint. Re-prove it today, or drop it. |
| "I'm fairly sure the button is called …" | `sk.json` + seen on screen. Fairly sure is not in the reply. |
| "The button is there, they'll find it" | Hidden button → its location in the reply. |
| "The sceptic is slow, the reply is fine" | No sign-off, no ✅. Stuck twice → 🔴 and the objection goes to the user. |
| "One em dash is fine" | `grep -nE '—|–'` prints nothing, or it is not clean. |
| "Found another bug, I'll fix it too" | Same fault = width, in the fix. Different bug = footnote, fixed after "sent". |
| "The client should hear about this other bug" | The reply answers their ask only. |
| "Fixed" while only local | Local = READY TO SHIP, verdict ⏳. |
| "The call promise is in the reply text, the user will see it" | It hides in the text. Put `📞 PROMISES A CALL` next to the verdict (11f). |
| "`…/ticket-shots/1058/a.png` is clear enough" | A `file://` link with the full path, or the user cannot click it. |
| "A clean HTML mock-up of the table shows it better" | A duo shows the real app. Crop real screenshots, never redraw the system. |
| "I can describe the screen in words" | Words are not enough. Show a marked shot, with a label on every box. |
| "The fix is obvious, no need to show it before go" | Draw it as a proposal shot. The user approves the picture. |
| "A box is enough, the user sees what I mean" | Every box needs a label of 8 words or fewer that says what to look at. |
| "Footnotes are all equal" | Mark each one 🔴 / 🟠 / 🟡. A 🔴 leads every reply until it is fixed. |
| "Two separate before and after files are enough" | One duo per 🛠 row, shown in the report. |
| "Ticket A is done, I'll wait for B" | Post A now. |
| "Long report shows rigour" | Rigour is in the proof. One screen above the reply. |

## Common mistakes

- Reading only the file named like the screen. The cause sits a layer below.
- Fixing new records while the client's old ones stay wrong.
- Changing an API shape that partners or phone builds use.
- A reply with internal words, a date promise, or a dash.
- Test links to a homepage, to `127.0.0.1` (login bounces, use `localhost`), or to a record that does not exist locally.
