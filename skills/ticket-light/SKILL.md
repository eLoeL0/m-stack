---
name: ticket-light
description: Use when the user runs /ticket-light, or hands over an eFirma (efirma.sk, ares repo) support ticket, client complaint or bug report to diagnose, fix and answer, and the user judges the scope and tests the result personally — a ticket number from the eFirma helpdesk, pasted ticket text, screenshots, or a forwarded client e-mail.
argument-hint: "<ticket number(s) | pasted ticket text | screenshot>"
---

# /ticket-light: fix an eFirma ticket fast, with proof

A fork of `/ticket` (eFaktura) for **eFirma** tickets. The user judges the scope and tests the
fix, so the guardrails are smaller: no wait for "go", no sceptic, no production walk, no full
suite. Four things stay because they are cheap and they catch real errors:

1. You see **everything the client sent** before you decide anything.
2. The **client's case is a test**: red before the fix, green after it. For a layout-only fault
   (CSS, overflow, wrap), jsdom cannot see it, so the before and after shots are the proof.
3. **Before and after screenshots**, with a red box on the proof.
4. A **true reply**: every button name and step is proven.

**Done means:** every ask has a fix or an answer · test red → green (or, if layout only, the shots) ·
regression tests, `tsc` and lint green, re-run by you · before and after shots opened and correct ·
reply draft clean · 💾 commit on the lane.

**Repo:** `/Users/martinhatlas/Projects/ares` (main checkout on `dev`). Follow its `CLAUDE.md`:
lanes, Slovak commits, the 💾 line, no land and no push unless asked, the one-localhost rule.
eFaktura tickets (FA, eDoklad, moja, Peppol) are `/ticket`, not this skill.

Screenshot tools are shared with `/ticket`: `/Users/martinhatlas/.claude/skills/ticket/mark-shot.mjs`
and `/Users/martinhatlas/.claude/skills/ticket/shots-viewer.mjs`.

## Flow

```
0 INTAKE ──► 1 CAUSE ──► 2 PLAN (post it, do not wait) ──► 3 BUILD ║ BEFORE SHOT ║ REPLY ──► 4 CHECK ║ AFTER SHOT ──► 5 CLOSE
 parallel     boss         boss                              coder    boss          boss      parallel shells        boss
```

`║` = start these in **one message**, so they run at the same time.

## 0 Intake: one message, all in parallel

Send these tool calls together:

- **The ticket.** Pasted text and images → use them. A number only → open the production admin
  queue `https://www.efirma.sk/admin/zakaznici/tikety` in the user's Chrome (`claude-in-chrome`)
  and search `#<n>`. Read the whole thread, the internal notes, and every attachment. **Read only**:
  never reply, assign, or change a status there. If the Chrome tools are not available, ask the
  user to paste the ticket and its images, and stop until they do.
- **The lane:** `cd /Users/martinhatlas/Projects/ares && /Users/martinhatlas/Projects/ares/scripts/wf/lane-new.sh ticket-<n> <session-id>`.
  The session id is the UUID in your scratchpad path. If there is no UUID, leave it out. The `cd`
  is necessary because the script refuses to run from inside another repo.
- **The tunnel**, for localhost later: `lsof -nP -iTCP:6543 -sTCP:LISTEN`. If nothing listens, start
  `pnpm -C /Users/martinhatlas/Projects/ares tunnel` in the background.

Then write:
- **Every image, seen.** Look at each one. Write one line for each: what it shows. If you cannot see
  an image, put it under 🔴 at the top: "cannot see image X, please paste it". Save each image you
  have as a file into the shots folder `client/` (step 4). An image you only saw in Chrome has no
  file, so production gives the before shot.
- **Ask ledger.** Every ask from the client AND the user, in their words, side remarks too. These
  are the rows of the final table.

## 1 Cause (you read the code yourself)

- **Reproduce.** Find the client's exact wrong value or screen. Best proof: a failing test. Next:
  `www.efirma.sk` or localhost on the same record.
- **Locate** the chain: page URL → component `file:line` → API route → `lib/` function → table.
  Start with `node /Users/martinhatlas/Projects/ares/floorplan/query.mjs find "<2-3 words from the ticket>"`.
  The fault often sits one layer below the symptom.
- **Label** the cause **Reproduced / Read in code / Assumed**. An assumed cause never gets a fix.
  If you cannot reproduce it, say so and write the deciding question for the client.
- **Quick width check:** grep the same pattern once. Check the twins that eFirma has: **SK ⟷ CZ**
  (the data is split by country), desktop ⟷ phone, firm page ⟷ results list. The same fault goes
  into the fix. A different bug goes to "Found on the way" (step 5).
- Read more than ~15 files → one read-only `Explore` worker. Otherwise, no scouts.

## 2 Plan: post it, then build at once

```markdown
🎫 #<n>: <what is broken, ≤8 words>
Cause: <file:line> · <Reproduced | Read in code>
Fix: <file> — <change> · also in: <twins, or "none (checked SK/CZ, phone)">
Test: <test file> — <the client's case>
Shots: before <production URL> · after <the same path on the lane>
Coder: <grade> — <why> → <cell>
```

Do not wait for "go". The user can stop you at any time.

**Stop and ask first (🟣) only when the fix:**
- changes money, prices, plans or payments;
- adds or changes a personal-data field, a data source, or a published claim about a firm or a
  person (a layout fix, or an existing field shown again from the same source, does not count);
- needs a migration or a write to production data;
- reverses behaviour that a test, comment or commit calls deliberate (quote it).

A legally loaded change (the list in the ares `CLAUDE.md`) also gets its entry in
`docs/legal-risk-register.md` in the same commit. A request to remove a person's data is a case for
the GDPR queue, not a code fix: 🟣 to the user.

## 3 Build: coder, before shot and reply draft at the same time

Send these in **one message**:

1. **The coder.** If the fix is ≤ ~10 lines in one file and the plan names each line, type it
   yourself in the lane. Otherwise, dispatch one worker per separate file set (cap 3, default 1),
   graded per `teamwork-light`:

   | Grade | When | Dispatch |
   |---|---|---|
   | Standard | the plan says what and where | `Agent({model: "opus", effort: "medium"})` |
   | Hard | the worker must decide (query shape, algorithm), or must drive a terminal | `Agent({model: "opus", effort: "high"})` |
   | Mechanical | rename or a line-by-line spec | `Agent({model: "sonnet", effort: "high"})` |

2. **The before shot** (step 4 explains how), in a background shell.
3. **The reply draft** (step 5), written by you. Most replies do not depend on the diff. Check the
   button names again after the build.

### Coder brief

```
You are the coder for eFirma ticket #<n>. The boss is architect and judge. You make the change
and its evidence, not decisions.

Work only inside /Users/martinhatlas/Projects/ares/.claude/worktrees/lane-<name>.
Use absolute paths for every read. Never `cd` then read a relative path.
Use localhost:3000 if it serves the need. Do not start another dev server unless it is strictly
necessary, and kill it when done.
Do NOT commit. Do NOT run pnpm build.

INTENT: <what the client sees after the fix>. Done = the client's case test passes, gates green.
YOU OWN: <files>. DO NOT TOUCH: <files>.
CAUSE: <file:line + label>.
TRAP: <what you found while reading>. Vitest runs only the paths in the `include` list of
<lane>/vitest.config.ts. A test in another place never runs.

1. Write the client's case as a test. Run it. Paste the RED output.
   (Layout-only fault: write no test. Say "layout only" and go to step 2.)
2. Fix: <file> — <change>.
3. Run the test again. Paste the GREEN output.

Make the smallest change that fully delivers this. Add no extra options, abstractions, or files
beyond the ask. Tests, error handling on reachable paths, and the gates are mandatory.

GATES: rm -f <lane>/tsconfig.tsbuildinfo && pnpm -C <lane> typecheck ·
pnpm -C <lane> exec eslint <changed files> · pnpm -C <lane> lint:admin ·
pnpm -C <lane> exec vitest run <patterns>. Paste the REAL gate output. Never claim a pass that you
did not see.

Return under 300 words: what changed (file:line), the red and green output, the gate results,
and what you could not do.
```

## 4 Check: regression tests and the real screen

Start the tests, types and lint as **parallel background shells** in the lane. Read each full
result: a worker's "green" is only a claim. Never pipe a background gate through `tail`.

| Check | How |
|---|---|
| Client's case | the new test: red output (from the coder) and green now |
| Regression | `pnpm -C <lane> exec vitest run <tests of each changed file> <tests of its direct callers>`. Find the callers with `node /Users/martinhatlas/Projects/ares/floorplan/query.mjs show <file>` or a grep of the import path. |
| Types | `rm -f <lane>/tsconfig.tsbuildinfo && pnpm -C <lane> typecheck` |
| Lint | `pnpm -C <lane> exec eslint <changed files>` (0 errors; name old warnings, do not fix them) and `pnpm -C <lane> lint:admin` (the land gate; it covers only `components/admin`) |
| SQL changed | run the query once on the local accounts DB, or as a read-only `SELECT` on the registry |

Not in light: the full suite, `pnpm build`, e2e, twin screens, a production walk. Red → fix → run
all the checks again. A test that also fails on clean `dev` is pre-existing: say so.

### Before and after shots

- **Folder:** `/Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/` (central, gitignored, never
  committed). Put the client's images in `client/`, debug shots in `debug/`.
- **Before:** headless Playwright on production `https://www.efirma.sk/<path>`, anonymous, on the
  client's record. If the screen needs a login, use the client's own screenshot and box it:
  `node /Users/martinhatlas/.claude/skills/ticket/mark-shot.mjs <in.png> <out.png> <x%,y%,w%,h%>`.
- **After:** the same path from the lane code. `:3000` serves `dev`, not the lane, so serve the lane
  on its own port. A lane has no `.env.local`, and Turbopack refuses its `node_modules` symlink
  (`next.config.ts`, `NEXT_TURBOPACK_ROOT`). Without both fixes the pages are empty:
  ```bash
  test -e <lane>/.env.local || ln -s /Users/martinhatlas/Projects/ares/.env.local <lane>/.env.local
  NEXT_TURBOPACK_ROOT=/Users/martinhatlas/Projects/ares PORT=3001 pnpm -C <lane> dev   # background shell
  ```
  Wait until `curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/` prints `200` (the first
  compile can take a minute). Kill its process tree after the shot.
- 🔴 **Localhost writes to the live production registry.** In a shot script, only look. Never click
  a button that saves, recomputes or enriches.
- **Red box** on the proving spot (the value, the button, the line), at most 3 for each shot:
  ```js
  import { markedShot } from '/Users/martinhatlas/.claude/skills/ticket/mark-shot.mjs';
  await markedShot(page, [page.getByText('Konateľ')], '/Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/A1-after-konatel-shown.png');
  ```
  Put the shot script in `.../ticket-<n>/debug/`, so `playwright` resolves from ares.
- **Names:** `<ask>-<before|after>-<what-it-shows>.png`. Phone width (375 px) only if the layout moved.
- **Open every file** before you list it: the right record, the proof visible, the box on it, no
  login page, spinner or error.
- **Viewer:** `node /Users/martinhatlas/.claude/skills/ticket/shots-viewer.mjs /Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>`.

## 5 Reply, commit and report

### Reply draft

Save it to `/Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/reply.txt`. Write it in the
ticket's language. The helpdesk reads a small markdown: `**bold**`, `- ` bullets, `1.` steps.

Shape: `Dobrý deň, pani/pán <Priezvisko>,` · one line of thanks, or a short apology if the fault
was ours · what was wrong, in 1–2 everyday sentences · what we did and when they will see it ·
what they do, one step per line · one closing line · `Tím eFirma` alone on the last line.
5–8 short lines. Answer only their ask. Do not use internal words (API, deploy, cache, bug, SQL,
database, commit, lane).

**Proof, one per claim:** a button or menu name = the exact string found by grep in the code AND
visible in a shot · a step = the same path as the shot · a price, a law or a deadline = the source,
quoted · "už je opravené" = only when it is live on `www.efirma.sk`.

**Clean:** `grep -nE '—|–' <reply.txt>` prints nothing. No hedges ("asi", "malo by",
"pravdepodobne"): prove the claim, cut it, or ask the client.

| Verdict | When |
|---|---|
| ✅ SEND NOW | answer only, every claim proven |
| ⏳ SEND AFTER | it is live on `www.efirma.sk` (landed and shipped), and you checked it there |
| 🔴 NOT READY | a claim is not proven (name it) |

### Found on the way

A different bug that you verified: if it is small, fix it in its own commit on the same lane and
report it in one line. If it is big, write 🟠 with the diagnosis. It never goes into the client reply.

### Close

1. **Silent self-check.** Only a "no" goes into the report, at the top: every ask closed? the cause
   and not the symptom? the client's existing records fixed too, or said? gates re-run by you? each
   shot opened? each reply claim proven?
2. **Commit on the lane:** Slovak, `fix: <what> (#<n>)`, author Martin Hatlas. Print the 💾 line.
   Do not land and do not push unless the user asks.
3. **Graph:** `cd <lane> && graphify update .` (AST only, no cost; ares `CLAUDE.md` asks for it
   after a code change).
4. **Ledger:** one row for each worker in `~/.claude/teamwork-ledger.md`.
5. **Report**, one screen above the reply:

````markdown
**#<n> > <what was broken, ≤6 words> > <READY TO LAND | ANSWER ONLY | BLOCKED>**

---
🔴 <anything not done, only if any>

**TL;DR:** <≤25 words: what was wrong, what we did, when the reply can go>

| # | They ask | Solution | Type | How we know |
|---|---|---|---|---|
| A1 | … | … | 🛠 Code change | test red → green · 📸 1, 2 |

**Screenshots:** 🖼 [index.html](file:///Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/index.html)
1. [A1-before-….png](file:///Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/A1-before-….png) · <what it proves>
2. [A1-after-….png](file:///Users/martinhatlas/Projects/ares/.screenshots/ticket-<n>/A1-after-….png) · <what it proves>

Every file is a markdown link: the file name as text, a `file://` URL with the full path as target. A plain path cannot be clicked.

**Gates:** 🟢 client test red → green · vitest <n>/<n> · tsc 0 · eslint 0 · lint:admin 0
💾 **committed** — <what> · `feat/ticket-<n>` @ <sha> · not landed, not pushed — the next `/git:land-full` or `/git:push-full` sweeps it

**Reply:** <verdict> · <n>/<n> proven
```text
<client reply, paste-ready>
```

🟠 <found on the way, only if any>
````

Then the global `What was done | Test it` card. The Test it link is the exact record. Unlanded work
has the link "after landing: `https://ares-git-dev-nostressdigital.vercel.app/<path>`".

## Several tickets at once

One lane, one coder and one shots folder for each ticket. Dispatch the coders in **one message**
(cap 3). Post each report as soon as it is ready. Never mix two tickets in one table or one reply.

## What light drops from /ticket

| /ticket | /ticket-light | Why it is safe here |
|---|---|---|
| PAB, then STOP for "go" | Plan posted, build at once; stop only for the 🟣 list | The user judges the scope and can stop the run |
| Sceptic rounds to SIGN-OFF | One proof for each claim, checked by you | The user reads the reply before it goes out |
| 9-row gate table, pre-push, turbo build, e2e | Client test + direct-caller tests + `tsc` + `lint:admin` | `/git:ship` runs the full suite against the production baseline before `main` moves |
| Production walk in Chrome, two proofs | Before shot on production, after shot on the lane | The shots show the same screen fixed |
| Brainstorm skill, history search, full width sweep | You read the code, one grep, SK ⟷ CZ and phone | Bounded tickets, and the user knows the scope |
| Footnotes fixed after "sent" | Small fixes in their own commit, big ones 🟠 | Fewer rounds |

## Red flags

| Thought | Reality |
|---|---|
| "Small fix, skip the test" | The client's test is one of the four things light keeps. |
| "The coder said green" | That is a claim. Run the gates yourself. |
| "The after shot is enough" | Before and after, both boxed, both opened. |
| "I will click Save on localhost to show it" | Localhost writes to the production registry. Only look. |
| "I am fairly sure the button is called …" | Grep it in the code and see it in a shot. |
| "Fixed" while it is only on the lane | Verdict ⏳ until it is live on `www.efirma.sk`. |
| "It touches personal data, but it is small" | 🟣 first, then the legal risk register. |
| "I will run the full suite to be safe" | Not in light. `/git:ship` runs it before production. |
