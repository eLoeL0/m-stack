---
name: teamwork-light
description: Use when a task is too small for a full teamwork run but still has to be done right - a focused fix, a 2-6 file feature, a bounded refactor, a single-track change - and you want the boss/worker separation without swarming it with agents or spending the top model on typing.
---

# Teamwork · Light

`teamwork` with the cost taken out. **You are still the boss** — architect, judge, and the only
one who reads the user's words. The difference: one plan, one self-check instead of an
adversarial review round, and **as few workers as the file layout allows** — usually one.

The point is not speed. It is keeping the top model's context for *judgement*, giving the
*typing* to a worker graded to how hard that typing is — a cheaper model when the plan is
explicit, a peer copy when it is not — with no coordination overhead a small task cannot repay.

## When to use this

- A bounded change: **2–6 files**, one track, a clear "done".
- Work that must be **right first time** — a fix on a shared helper, a small feature with a
  gate, a refactor with tests — but does not need a second reader to be trusted.
- You would otherwise type it yourself on the top model.

**Do not use it** for a one-file edit or a question — just do it. **Escalate to `teamwork`**
the moment any of these appears: you need more than 3 workers; two workers would touch the same
file; the change is legally loaded (new source, published claim, personal data — see
`docs/legal-risk-register.md`); it is a DB migration or a scoring-model change; or the
self-check returns `REVISE` twice. Say "escalating to teamwork" and switch — do not grow a light
run into a heavy one by accretion.

## Roles and models

🔴 **The boss is the model the session is running on. Never switch it, up or down.** The user
chose it and it is assumed to be the highest they allow. Read the model name from your own
system prompt (`You are powered by the model named …`) — do not guess. The boss model to start a
session on is **Opus 5.6** at effort `high` — the user sets both, you never change them.

**The worker is routed by price, quality and speed** (`${CLAUDE_SKILL_DIR}/../teamwork/references/deepswe-routing.md`:
the Claude cells from Board 8, 21.12.2026; the Codex cells from Board 7, 10.12.2026). Grade each
worker separately; the grade picks the cell. Two pools, never mixed in one run: **Claude** (Sonnet
5.6 `low` / `medium` · Opus 5.6 `low` / `high` / `xhigh`) by default, **Codex** (`terra medium` =
GPT-6.1 Terra · `sol medium` / `max` = GPT-6.2 Sol · `astra xhigh` = GPT-6.2 Astra) only when the
user asked for Codex — and then the session model is the boss only. **Nothing else is dispatched**:
no Opus `medium`, no Sonnet `high`, no `max` Claude cell, no Haiku, no Fable, no 5.5 model, no Luna.

| Task grade | Observable predicate — pick the first row that matches | Claude worker (default — the `teamwork` pool) | Codex worker (only when the user asked for Codex — the `teamwork-codex` pool; the session model stays the boss) |
|---|---|---|---|
| **Hardest** | The worker changes something where a silent mistake is very expensive (production data, money, legal, security), or the task already missed twice | **Opus 5.6 · `xhigh`** (5,45 $/solve, 24 min) | `astra xhigh` (code 55,0, 6,18 $/solve) |
| **Terminal-heavy** | Box operations, build or infra debugging, data-pipeline runs, long shell sessions — even with a written plan. Running the gates of its own edit does not count | **Opus 5.6 · `high`** (3,21 $/solve, 18 min) | `sol medium` (code 47,3, 1,15 $/solve) with a written plan; `sol max` (2,56 $/solve) if it also leaves a decision open — never `terra` |
| **Hard** | The worker must *decide* something the plan leaves open: an algorithm or data-shape choice, a tricky refactor, concurrency, a migration step | **Opus 5.6 · `high`** (3,21 $/solve, 18 min) | `sol max` (code 50,7, 2,56 $/solve) |
| **Standard** | The plan says exactly what to change and where; the worker applies it, writes the tests, handles the reachable error paths. Also: collect code facts that the plan rests on, when they are too many for you to read | **Opus 5.6 · `low`** (2,26 $/solve, 13 min) | `sol medium` (code 47,3, 1,15 $/solve) |
| **Mechanical** | Rename, move, boilerplate, apply a spec that is already written line by line | **Sonnet 5.6 · `medium`** (1,48 $/solve, 15 min) | `terra medium` (code 33,7, 0,79 $/solve) |
| **Read-only** | A sweep across many files that you can check at a glance. A few reads: do it yourself | **Sonnet 5.6 · `low`** (1,25 $/solve, 13 min) | `terra medium` |

Codex workers are dispatched with `${CLAUDE_SKILL_DIR}/../teamwork-codex/scripts/codex-worker.sh` (see
`teamwork-codex` C1–C4: the brief is the only channel). Ladder on a miss, each step re-run once with
the failure in the brief — Claude: Sonnet `low` → Sonnet `medium` → Opus `low` → Opus `high` →
Opus `xhigh`; Codex: `terra medium` → `sol medium` → `sol max` → `astra xhigh`. 🔴 **Terra and
Sonnet never drive a terminal.**

Write the grade and its predicate into `PLAN.md` next to each worker
(`coder: Hard — chooses the dedupe key → Opus 5.6 @ high`). A grade with no predicate is a guess.

- **A revise round is the expensive outcome.** Route a Hard task to the judgement cell, never to
  the cheap one "to try".
- **Boss running on Sonnet:** the workers are the same cells. If the change is ≤2 files, skip the
  worker and type it yourself.
- **Dispatch = `Agent({model: "sonnet" | "opus", effort: "low" | "medium" | "high" | "xhigh"})`**, only as a pair from the table.
  Always pass `effort` — without it a worker inherits the session's effort. Inside a Workflow
  script the same cell is `agent({model, effort})`.
- **Log the verdict.** At the self-check, append one row per worker to
  `~/.claude/teamwork-ledger.md` (`date · repo · shape · cell · verdict · reason with the run time`) — the
  routing reference moves a shape one step when the ledger says so. Count only rows of the same
  model version.

## Worker count — decide it from the file map, not the mood

```
disjoint file sets that can be edited concurrently  →  that many workers
cap                                                   →  3
default                                               →  1 coder
```

- **No research workers by default.** The boss reads the code — a light task fits in context.
  Spawn one `Explore` worker only when the read exceeds ~15 files or you do not know where the
  code lives.
- **No reviewer worker.** The self-check below replaces it.
- Two workers touching one file = one worker, or escalate.

## Phases

```
INTAKE → READ → PLAN + SELF-CHECK → BUILD → VERIFY → AUDIT → COMMIT
  boss    boss        boss           worker   boss     boss     boss
```

| Phase | Output |
|---|---|
| **Intake** | Top of `PLAN.md`: the request in the user's own words, out-of-scope, acceptance criteria |
| **Read** | You read the affected code yourself. Note the trap you expect the worker to hit |
| **Plan** | Steps, file map, worker count, gates — then the **Self-check** section, filled in |
| **Build** | Worker(s) edit inside the lane, run the gates, write `<run>/<worker>.md` |
| **Verify** | You re-run every gate yourself, paste real output |
| **Audit** | Instruction-by-instruction table against the user's original words |
| **Commit** | Local commit on the lane (Slovak message, Martin Hatlas author) — always, never landed or pushed. Announce it: `💾 **committed** — <what> · \`feat/<lane>\` @ <sha> · not landed, not pushed — the next /git:land-full or /git:push-full sweeps it` |

One lane, opened before anything is edited (`scripts/wf/lane-new.sh <name> <session-id>`).
Run state lives in the lane at `.teamwork-light/<run>/` (gitignored — it never rides along
with the commit):

```
PLAN.md        contract + plan + self-check + coverage map — the whole run in one file
<worker>.md    one per worker
REPORT.md      plain-language close-out with the audit table
```

## The self-check — one pass, answered in writing

🔴 **Prevents: a plan shipping with the flaw its author cannot see, without paying for a
reviewer to find it.** The full `teamwork` run found 5 blocking defects in the boss's design
this way; here you have to be your own sceptic, so the questions are fixed and the answers are
written, not thought.

`PLAN.md` carries a `## Self-check` section with **every** row answered before any worker is
dispatched. An empty row is a failed check.

| # | Question | Answer must contain |
|---|---|---|
| 1 | **Coverage** — does every sentence of the request map to a step, or to an explicit "deferred"? | The coverage table: criterion → step / **deferred (why)** |
| 2 | **Hidden asks** — any "also…", parenthetical, or correction in a *later* message not yet in the plan? | Quote each one and its step, or "none — re-read N messages" |
| 3 | **Weakest point** — where is this plan most likely wrong? | One named place, and what you read to check it *before* dispatch |
| 4 | **Blast radius** — which shared thing does this touch? (a factory like `subjektyColumns()`, both countries, a cached surface, a test that pins the shape) | The list, and how each is handled |
| 5 | **Smaller** — is there a smaller change that fully delivers this? | Yes → replace the plan. No → one line why |
| 6 | **Proof** — which commands prove it, and are they in the brief? | The exact commands |
| 7 | **Verdict** | `SHIP` or `REVISE` |

`REVISE` → fix the plan, re-run the table **once**. A second `REVISE` is the escalation trigger
above. There are no rounds beyond that — that is the whole saving.

## Brief template

```
You are a worker in a boss-directed pipeline. The boss is architect and judge;
you produce a change and its evidence, not decisions.

WORK ONLY IN: <lane path>. Do not touch the main checkout or other worktrees.
Do NOT commit. Do NOT run pnpm build.

YOU OWN: <exact files>.  YOU MUST NOT TOUCH: <exact files>.
<The trap you found in READ — the env var that points elsewhere, the file that
breaks grep, the test that pins this shape.>

<Task: the plan steps for this worker, verbatim from PLAN.md.>

YAGNI: smallest change that fully delivers this; no extra options, abstractions
or files beyond the ask — but tests, error handling on reachable paths, and the
gates are mandatory.

GATES before reporting: rm -f tsconfig.tsbuildinfo && pnpm typecheck;
pnpm lint:admin; pnpm vitest <pattern>. Paste the REAL output. If a gate fails,
say so plainly. Never claim a pass you did not see.

REPORT every change you made, and anything that failed, that you assumed, or that
you did not read or test. State as fact only what your tool results show.

Write your notes to <run>/<name>.md. Return under 300 words: what changed
(file:line), gate results, anything you could not do. Your final text is a
return value read by the boss, not a message to a human.
```

## The five disciplines kept from `teamwork`

Each one is cheap here and each earned its place by costing something when absent.

1. **Coverage map before dispatch** — every acceptance criterion has exactly one owner (a step,
   the boss, or "deferred"). This is self-check row 1; a light run drops requirements exactly as
   easily as a heavy one.
2. **Provenance on every number** — which database, which environment, which file, which date.
   `.env.local` has answered from the wrong database before; the brief requires the name.
3. **Disjoint file ownership** when there are two workers — named in both briefs, with the
   "never rewrite this file wholesale" line on any shared large file.
4. **The worker's green is a claim** — you re-run `typecheck`, `lint:admin`, and the relevant
   tests yourself, and paste the output into `REPORT.md`. Delete `tsconfig.tsbuildinfo` first;
   incremental has produced false greens.
5. **Close against the original words** — re-read the user's message(s) line by line, table each
   instruction with its status, and **name what you did not do** in the same breath. Then
   commit on the lane and print the 💾 line — the light run is built for tasks too small to
   land one by one; the commit is what a later `/git:land-full` sweeps up.

## Dropped, and why

| From `teamwork` | Here | Why it is safe to drop |
|---|---|---|
| Full-suite `BASELINE.md` | `tsc` + the affected tests only | A bounded change has a bounded blast radius; row 4 names it |
| 2–4 research workers | Boss reads the code | Light tasks fit in the boss's context; a worker's summary loses the trap you'd spot yourself |
| Adversarial reviewer + `REVIEW.md` | Written self-check, one revise | A second model's reading is what the heavy run pays for; here the fixed questions carry most of it |
| `DECISIONS.md` | Folded into `PLAN.md` | One file is enough state for one track |
| 700-word worker return | 300 words | One coder's diff needs less telling |

## Red flags — you are drifting into a heavy run

- "I'll add a second coder for the tests" — tests belong to the coder who owns the code.
- "Let me get a reviewer to glance at it" — that is `teamwork`. Escalate or trust the self-check.
- "The worker can research this first" — you have not read the code yet. Read it.
- "It's small, Sonnet can do it" — Sonnet is for read-only sweeps (`low`) and line-by-line specs
  (`medium`). If the worker writes tests or error paths, Opus `low` costs 0,78 $ more a solved
  task and scores 9 points higher.
- "It's important, give it `high`" — if a gate catches the miss, `low` has the same code score at 70 %
  of the price. `high` is for open decisions, judgement and terminals.
- A Hard task sent to `terra medium`, `sol medium`, Sonnet or Opus `low` "to save money" — the revise
  round costs more than the judgement cell.
- A worker line in `PLAN.md` with a model but no grade + predicate — you picked by mood.
- Writing the plan without the self-check table "because it's small" — small is the whole
  premise; the table is what makes small safe.
