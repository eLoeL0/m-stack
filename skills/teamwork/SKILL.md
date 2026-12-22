---
name: teamwork
description: Use when a task is large enough to need several agents - research sweeps, redesigns, multi-track builds, audits. Runs a boss-and-workers pipeline where you stay the architect and judge, workers are Claude subagents (Sonnet 5.6 and Opus 5.6, each at the effort that the task needs) picked per task by price, quality and speed, and a closing self-audit catches what fell between the briefs.
---

# Teamwork

A boss-and-workers pipeline, **Claude only**. **You are the boss** — architect and judge, on the
model the session runs on — **Opus 5.6**, best at effort `high`. Every other role is a Claude
subagent picked per task from a five-cell pool — Sonnet 5.6 `low` to look things up, `medium` for
line-by-line edits, Opus 5.6 `low` to code, `high` to judge, `xhigh` for the hardest.
No Codex model is ever dispatched from this skill; a second model family is `teamwork-codex`.
No relay, no external orchestrator.

Derived from a real run (05.08.2026: score redesign + cookie system + legal minimum, 6 workers,
1.25 M subagent tokens). Every discipline below exists because its absence cost something in
that run. The failure each one prevents is named — keep the names, they are what makes the rule
stick.

## When to use this

- Work spanning **two or more independent tracks**, or one track too big to hold in context.
- Anything where **being wrong is expensive**: a scoring model, a legal position, a migration,
  a security change.
- Audits and sweeps that read across many files.

**Do not use it** for a single-file change, a question, or anything where one focused pass is
faster than writing the briefs. The overhead is real. If you cannot name three distinct workers
with non-overlapping jobs, do it yourself.

## The one fixed rule

🔴 **The boss is the session model at the session's effort — never switched, never graded
down.** The boss's job is to judge findings, and a downgraded judge accepts bad findings. The user
sets the effort. `high` is the one to recommend: `xhigh` adds 0,8 intelligence points for 58 % more
cost, `max` adds 3,6 for 5,4× the cost.

🔴 **Workers are routed by price, quality and speed** — see `references/deepswe-routing.md`
(Slopalytics, Artificial Analysis inside Claude Code, CursorBench, per effort, 21.12.2026). The pool
is five cells and nothing else. Go down the table and **stop at the first row that fits**:

| # | Task shape | Cell | Dispatch | Score @ $/task | $/solve | Time |
|---|---|---|---|---|---|---|
| 1 | **Hardest:** the worker changes something where a silent mistake is very expensive (production data, money, a legal position, irreversible), or the task already missed twice | **Opus 5.6 · `xhigh`** | `Agent({model: "opus", effort: "xhigh"})` | 59,4 @ 3,24 $ | **5,45 $** | 24 min |
| 2 | **Terminal-heavy:** box operations, build or infra debugging, pipeline runs, long shell sessions (a worker that only runs the gates of its own edit does not count) | **Opus 5.6 · `high`** | `Agent({model: "opus", effort: "high"})` | 59,0 @ 1,89 $ | **3,21 $** | 18 min |
| 3 | **Judgement:** a review, an attack on a design, a recommendation, a build that leaves a decision open | **Opus 5.6 · `high`** | `Agent({model: "opus", effort: "high"})` | 59,0 @ 1,89 $ | **3,21 $** | 18 min |
| 4 | **Standard:** the plan says what and where and the worker writes the tests and error paths — or it collects code facts that the design will rest on | **Opus 5.6 · `low`** | `Agent({model: "opus", effort: "low"})` | 58,5 @ 1,32 $ | **2,26 $** | 13 min |
| 5 | **Mechanical:** every edit is spelled out line by line, a gate catches a miss | **Sonnet 5.6 · `medium`** | `Agent({model: "sonnet", effort: "medium"})` | 49,8 @ 0,74 $ | **1,48 $** | 15 min |
| 6 | **Read-only:** locate, list, count, grep-and-tabulate — you see at a glance if it is wrong | **Sonnet 5.6 · `low`** | `Agent({model: "sonnet", effort: "low"})` | 45,1 @ 0,56 $ | **1,25 $** | 13 min |

A lookup of a few reads needs no worker: a subagent costs 0,16–0,31 $ before its first word. Do it
yourself.

🔴 **Always pass `effort`.** Without it a worker inherits the session's effort. Inside a Workflow
script the same cell is `agent({model, effort})`.

**Why the jumps are where they are.** Opus `low` is the knee of every curve: 98 % of the best code
score, and the fastest cell per solved task. So most workers run there. Pay for `high` only where no
gate catches a miss, and for `xhigh` only where one miss costs more than about 60 $.
**Never dispatch:** Opus `medium` (the score of `low`, 5–13 % dearer) · Sonnet `high` and `xhigh`
(Opus `low` is better and faster) · any `max` · Haiku 5.5, Fable 5.2 and every 5.5 model (beaten on
price and score) · a Codex model (that is a `teamwork-codex` run).
Never start below a task's row "to try" — the revise round costs more than the right cell.

Ladder on a miss: Sonnet `low` → Sonnet `medium` → Opus `low` → Opus `high` → Opus `xhigh` → the
boss. Each step re-runs once with the failure in the brief.

**Adjust from your own results.** At Verify, append one row per worker to
`~/.claude/teamwork-ledger.md` (`date · repo · shape · cell · verdict · reason with the run time`);
read it at Intake. Two revise rows among a cell's last five on a shape move that shape one step up;
five first-pass rows in a row earn one trial a step cheaper. Count only rows of the same model
version: the 5.5 rows say nothing about a 5.6 cell. Rules in `references/deepswe-routing.md`.

## Phases

Before using Figma or doing UI work, read `/Users/martinhatlas/.agents/figma-links.md` in full. Follow its access order and review every page. Use **Ardia CLI** for browser access to Figma. Include this rule in relevant worker briefs.

```
INTAKE → BASELINE → RESEARCH → DESIGN → REVIEW → BUILD → VERIFY → AUDIT
  boss     boss      workers    boss    worker   workers  boss     boss
```

Run it in **batches with you in the loop between them** — typically research, then
review-plus-build. Never fire everything at once and read the results at the end: the whole
value is that you read the measurements *before* you design, and the critique *before* you ship.

| Phase | Who | Output |
|---|---|---|
| **Intake** | boss | `TASK.md` — the request transcribed as an immutable contract |
| **Baseline** | boss | What is already broken, before you touch anything |
| **Research** | 2–4 workers | One document each, on disk |
| **Design** | boss | The plan. You write it; do not delegate the thinking |
| **Review** | 1 worker | Adversarial critique with severities and a verdict |
| **Build** | 1–3 workers | Code, on disjoint file sets |
| **Verify** | boss | You re-run every gate yourself |
| **Audit** | boss | Re-read the original request; name what you did not do |

## Run state on disk

Create a directory per run and keep state in files, not in your head:

```
<run>/TASK.md              the contract — written before any thinking
<run>/BASELINE.md          pre-existing failures, captured before work starts
<run>/DECISIONS.md         your own findings, recorded BEFORE workers report
<run>/<worker>.md          one document per worker
<run>/REVIEW.md            the critique, plus your accept/reject on each finding
<run>/REPORT.md            plain-language close-out
```

`TASK.md` is transcription, not design: goal, out-of-scope, constraints copied verbatim,
acceptance criteria, required verification. Writing it first is what stops scope drifting when
six workers each interpret the request slightly differently.

---

## The nine disciplines

### 1 · Map every acceptance criterion to exactly one worker, before dispatch

🔴 **Prevents: a requirement vanishing because no brief owned it.**

In the source run the user asked for cookies to *"actually be used for something useful"*. The
compliance layer shipped; the product half did not. Six workers each executed their brief
correctly and the requirement still went missing — because it sat between two briefs and
belonged to neither.

Before dispatching a batch, write the coverage map:

| Acceptance criterion | Owner |
|---|---|
| … | worker-name, or **boss** |

Any criterion with no owner is either assigned or explicitly deferred in `TASK.md`. There is no
third option.

### 2 · Record your own findings before the workers report

🔴 **Prevents: laundering your own analysis as an agent's, and losing it when their answer is louder.**

Read the subject yourself first and write what you found into `DECISIONS.md` **before** any
worker returns. In the source run this is what preserved a defect the boss found by reading the
code — and it is also what made it honest to later write *"the boss's own conclusion was wrong"*
when the measurements contradicted it. You cannot show your reasoning changed if you never
recorded what it was.

### 3 · Every measurement names its source

🔴 **Prevents: confidently reporting a fact from the wrong place.**

In the source run the boss told the user *"the score is visible to every user"*. It was locked.
The query had gone to the **dev** database because that is where `.env.local` pointed, and
nothing in the process required naming which database answered.

Every number a worker returns must carry its provenance: which database, which environment,
which file, which date. Put it in the brief as a requirement, and reject findings that arrive
without it.

### 4 · Capture the baseline before you start

🔴 **Prevents: hours spent debugging failures that were already there.**

Run the full test suite on the untouched branch and write the failures into `BASELINE.md`. When
the suite fails later, you diff against the baseline instead of investigating from zero. In the
source run 11 test failures pre-existed on the integration branch; without the baseline every
run would have looked like fresh breakage.

### 5 · Workers write files and return summaries

🔴 **Prevents: your own context filling with worker output.**

Each worker writes a full document to disk and returns **under ~700 words** — headline findings
and the file path. You read the file only when you need the detail. This is what makes a
six-worker run survivable in one context.

Long returns get **truncated** in the notification. When that happens, read the run's
`journal.jsonl` for the complete value rather than guessing.

### 6 · Concurrent writers get disjoint, named file ownership

🔴 **Prevents: two coders silently destroying each other's work.**

When more than one worker writes code in the same tree, every brief names exactly what it owns
and what it must not touch. For a large shared file, partition *within* it by region and add the
instruction explicitly:

> Use targeted edits with unique anchors. **Never rewrite this file wholesale** — another
> worker's changes are already in it and a full-file write destroys them.

In the source run two coders edited a 500 KB translation file simultaneously with no collision,
purely because each was told which key namespace it owned.

### 7 · The reviewer's job is to attack, not to admire

🔴 **Prevents: a design shipping with a flaw its author structurally cannot see.**

Spawn a **fresh** worker (Opus 5.6 · `high`; Opus 5.6 · `xhigh` when the design is the hardest thing in the run — never Sonnet, and never Opus `low`, for a review) with no stake in the design. Tell it plainly: *"find where
this is wrong, not what is good about it. Default to scepticism. The boss will reject weak
findings, so precision beats volume."* Require per-finding **severity (BLOCKING / MAJOR /
MINOR)**, the exact claim being attacked quoted verbatim, the evidence, and a proposed fix —
then a single verdict line.

Then **judge each finding yourself** and record accept-or-reject with reasons. Do not
auto-accept: that makes the reviewer the architect. Do not auto-reject: that makes the review
theatre.

In the source run the reviewer returned 5 blocking findings on the boss's own design. All five
were valid. The worst was fatal — a calibration scheme that mathematically deleted the signal
the entire design was built around. It would have shipped.

### 8 · A worker's "green" is a claim; your re-run is the evidence

🔴 **Prevents: shipping on a report instead of a result.**

Re-run every gate yourself — typecheck, the full test suite, lint, and any live check. In the
source run both coders reported green and the full suite still failed, because each had run only
the tests near its own files and neither noticed a repo-wide invariant they had both broken.

Record the actual commands and exit codes. Paste real output into the report, never a summary
of it.

### 9 · Close by auditing yourself against the original words

🔴 **Prevents: a run that did impressive work and missed what was asked.**

Re-read the user's original message, line by line, and produce a table: each instruction, and
its status. **Name what you did not do**, in the same breath as what you did. This is the step
that caught the missing requirement in the source run — nothing earlier in the pipeline did.

If the user asked for it, finish by rewriting their prompt into a better version of itself: the
two additions worth keeping from the source run were *"name which database every measurement
came from"* and *"finish by naming what you did not do"*.

---

## Brief template

Every worker brief carries the same spine. Keep the shared block identical across a batch — it
caches, and it keeps the rules uniform.

```
You are a worker in a boss-directed pipeline. The boss is architect and judge;
you produce evidence, not decisions.

WORK ONLY IN: <path>. Do not touch <the main checkout / other trees>.
Do NOT commit. Do NOT run <the heavy build>. 

YOU OWN: <exact files>.  YOU MUST NOT TOUCH: <exact files>.
<Known traps in this repo — grep quirks, fragile files, env footguns.>

<Task-specific brief.>

PROVENANCE: every number you report names its source — which database, which
environment, which file, which date.

SCREENSHOTS (ares): save them ONLY under
/Users/martinhatlas/Projects/ares/.screenshots/<run>/ — gitignored, never committed.

GATES you must run before reporting: <commands>. Paste the REAL output.
If a gate fails, say so plainly. Never claim a pass you did not see.

REPORT every change you made, and anything that failed, that you assumed, or that
you did not read or test. State as fact only what your tool results show.

Write your findings to <run>/<name>.md. Return under 700 words: headline
findings and the file path. Your final text is a return value read by the boss,
not a message to a human.
```

## Practical limits

- **Keep batches to 3–4 workers.** Concurrency is capped and wide fan-out degrades the session.
- **Workers can die** — a process restart kills in-flight agents. Because they write to disk
  continuously, their work usually survives: **check the tree before assuming loss.** In the
  source run four agents were lost and two had already written everything they produced.
- **Cost per solve, not cost per token.** A cheap worker that fails costs a revise round; an
  expensive one that succeeds can still be the cheaper answer. Route from
  `references/deepswe-routing.md`, and update that file when a new board is published.
- **Pass repo-specific traps into every brief.** A file that breaks `grep`, an env var that
  silently points somewhere else, a test that must be updated whenever a route is added. Workers
  cannot discover these; they will each hit them separately.

## What this pattern actually buys

Not throughput. **A fresh pair of eyes catching what the author cannot see** — that is the whole
argument. In the source run that meant a fatal design flaw found before implementation, and a
false statement to the user found because a second worker queried independently.

Everything else in this document exists to make that reliable and to stop the coordination
overhead from eating the benefit.
