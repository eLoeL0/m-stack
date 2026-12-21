---
name: teamwork-codex
description: Use when a task is large enough to need several agents AND you want a genuinely different model reading the problem - research sweeps, redesigns, audits, multi-track builds. Same boss-and-workers pipeline as teamwork, but the plan is made together with Astra and every worker is a Codex session (GPT-6.1 Terra medium for mechanical work, GPT-6.2 Sol medium to code and drive a terminal to a plan, GPT-6.2 Sol max to judge, GPT-6.2 Astra xhigh as plan partner and last escalation). The session model is the boss and nothing else. Falls back to Claude-only teamwork when the Codex account limit is reached.
---

# Teamwork · Codex

`teamwork` with Codex under the boss. **You are the boss** — architect and judge, at the session's
effort, never graded down — and **the boss is the only thing the session model does here.** The
plan is made *with Astra*, and every worker is a `codex exec` session picked from a four-cell pool
(three models, re-derived 10.12.2026 from Slopalytics code-only + intelligence scores).

## The model pool — nothing outside it is dispatched

| Seat | Who | Why |
|---|---|---|
| **Boss** | the session model (in Claude Code: **Opus 5.6** at effort `high`; in the Codex CLI: the Codex model the session runs on) | reads the user's words, writes briefs, judges every return |
| **Plan partner** | `astra xhigh` (`gpt-6.2-astra`) | 6,18 $/solve — the best OpenAI code cell (55,0) attacks and co-writes the plan before it is frozen |
| **Mechanical worker** | `terra medium` (`gpt-6.1-terra`) | 0,79 $/solve — line-by-line spec, codemod, rename, read-only sweep, inventory, micro-lookup; a gate catches a miss |
| **Coder + terminal worker** | `sol medium` (`gpt-6.2-sol`) | 1,15 $/solve — builds to the frozen plan (tests, error paths) and terminal work with a written plan (box operations, builds, pipeline runs) |
| **Judgement worker** | `sol max` (`gpt-6.2-sol`) | 2,56 $/solve — review, research where the finding is a judgement, builds the plan leaves open, terminal work that also leaves a decision open, the first escalation |
| **Escalation** | `astra xhigh` (`gpt-6.2-astra`) | 6,18 $/solve — hardest work, attacks on a design, migration or security claim, and the last step after a `sol max` miss |

- 🔴 **Claude models are never workers in this skill.** In Claude Code the Claude model is the
  boss and only the boss; coding, review and research go through Codex. The only place a Claude
  worker exists is `teamwork` (Claude-only) — which is where §Fallback sends the run when Codex is out.
- 🔴 **Run from the Codex CLI, the whole run is Codex** — boss, plan partner, workers. Same pool,
  same cells; the plan partner is a *fresh* `astra xhigh` session even when the boss is Astra,
  because the point is a second context with no stake in the draft.
- ⚪ Luna 6 (any effort), GPT-6 Sol, GPT-6.1 Sol, GPT-6 Astra, GPT-5.6 models and every `ultra` are
  not in the pool (Board 7 of `${CLAUDE_SKILL_DIR}/../teamwork/references/deepswe-routing.md` says why).
  `--model sol` means **GPT-6.2 Sol**, `--model astra` **GPT-6.2 Astra**, `--model terra`
  **GPT-6.1 Terra**. `--model luna` is refused (exit 64).
- 🔴 **Codex CLI ≥ 0.163.0** (0.175.0 on this Mac, 10.12.2026; all three slugs answered "OK" that day).
  Check `codex --version` before the first dispatch.

**Read `teamwork` first.** Its nine disciplines are the spine of this skill and are not repeated
here. This document is the delta: how the plan is made with Astra, how workers are chosen and
dispatched, and what happens when Codex runs out.

## Why swap the substrate

The whole argument of `teamwork` is *a fresh pair of eyes catching what the author cannot see*.
A Claude subagent reviewing Claude's design is a fresh context but the same priors. A Codex
reviewer is a different model family with different failure modes — the strongest version of the
same argument.

You pay for it in one currency: **a Codex worker inherits nothing from this conversation.** See
discipline C1.

## When to use this instead of plain `teamwork`

| Use `teamwork-codex` | Use `teamwork` |
|---|---|
| Adversarial review of your own design | Everything is mechanical |
| Being wrong is expensive (scoring, legal, migration, security) | The work needs this conversation's context to make sense |
| A second opinion on a measurement or a claim | The Codex budget is spent (verdict `FALLBACK`) |
| Building to a frozen plan across disjoint files | One focused pass is faster than writing the briefs |

Do not use either one for a single-file change or a question. If you cannot name three workers
with non-overlapping jobs, do it yourself.

---

## Step 0 — preflight the budget, every batch, before anything else

```bash
${CLAUDE_SKILL_DIR}/scripts/codex-budget.sh --run <run>
```

Free — it reads telemetry already on disk and never spends a token. It prints a `verdict=` line:

| Verdict | What you do |
|---|---|
| `GO` | Dispatch as planned |
| `DEGRADE` | Budget nearly spent. Halve the batch. Keep the measured cells — send the `astra xhigh` plan partner and the `sol max` review first (the work only a second model family can do), keep the rest on `terra medium` / `sol medium`. Tell the user the run is degraded |
| `FALLBACK` | Codex is out. Do not attempt a dispatch — run the whole thing as Claude-only `teamwork`. See §Fallback |
| `UNKNOWN` | No telemetry found. Treat as `GO`, and say out loud that the budget is unknown |

Re-run it between batches, not just at the start.

It also prints `observed=<age> ago`. The payload has no timestamp of its own, so that age comes
from the file it was read out of — **a `GO` built on hours-old telemetry is a guess, not a
measurement.** Say which one it is when you report it. A stale `GO` is safe to act on anyway:
the first dispatch discovers the truth and exits `75`, which is handled.

---

## Step 1 — route each worker by price/performance

🔴 **Route on measured cost per solved task, not on raw score or token price.** The numbers and
their sources live in Board 7 of `${CLAUDE_SKILL_DIR}/../teamwork/references/deepswe-routing.md`
(Slopalytics = Artificial Analysis data per model and effort: the **code-only** score =
Terminal-Bench 4.0 + FrontierCode 2.0, and the **intelligence** score, each with cost per task —
read 10.12.2026). Read it; update that file, never this table, when a new board is published.

Each routed cell sits on the price/performance hull of **both** the code and the intelligence
curve. $/solve = code cost per task ÷ code score.

| Model | Slug | Cell | Code score @ $/task | Intelligence @ $/task | Time | $/solve | Role |
|---|---|---|---|---|---|---|---|
| **Terra 6.1** | `gpt-6.1-terra` | **medium** | 33,7 @ 0,27 $ | 38,2 @ 0,17 $ | 175 s | **0,79 $** | 🟢 **Mechanical worker**: line-by-line spec, codemod, rename, read-only sweep, inventory, micro-lookup |
| **Sol 6.2** | `gpt-6.2-sol` | **medium** | 47,3 @ 0,55 $ | 52,7 @ 0,41 $ | 195 s | **1,15 $** | 🟢 **Coder + terminal worker**: builds to the frozen plan, terminal work with a written plan. The knee of both curves (+8 code points over the cheaper hull cell for +0,14 $) |
| **Sol 6.2** | `gpt-6.2-sol` | **max** | 50,7 @ 1,30 $ | 57,3 @ 1,01 $ | 512 s | **2,56 $** | 🟢 **Judgement worker** + first escalation. Equals Astra 6.2 medium (51,4 / 57,0) at 70 % / 63 % of its cost. 🟠 The one routed `max`: Sol 6.2 max scores above its xhigh on both indices (+2,6 / +1,6), unlike the Claude cells behind the "never max" rule. Slow |
| **Astra 6.2** | `gpt-6.2-astra` | **xhigh** | 55,0 @ 3,40 $ | 61,6 @ 2,52 $ | 444 s | **6,18 $** | 🟢 **Plan partner**, attacks on a design, migration or security claim, hardest work, last escalation. Best OpenAI code cell |
| Sol 6.2 | `gpt-6.2-sol` | high / xhigh | 47,6 @ 0,70 $ · 48,1 @ 0,85 $ | 54,9 · 55,7 | — | 1,48 · 1,78 $ | ⚪ Not routed — +0,3–0,8 code points over medium for +29–56 % cost |
| Astra 6.2 | `gpt-6.2-astra` | medium / high | 51,4 @ 1,85 $ · 52,3 @ 2,85 $ | 57,0 · 60,1 | — | 3,60 · 5,44 $ | ⚪ Not routed — below the value line: Sol 6.2 max matches medium for less, xhigh beats high per $ |
| Astra 6.2 | `gpt-6.2-astra` | max | 52,9 @ 5,38 $ | 62,1 @ 4,00 $ | — | 10,18 $ | 🔴 Never — lower code score than xhigh at +58 % cost |
| Luna 6 | `gpt-6-luna` | max | 20,2 @ 0,20 $ | — | 728 s | 0,99 $ | 🔴 Retired — Terra 6.1 low (20,8 @ 0,11 $) beats it on both indices; Terra medium is +67 % score, 4× faster |
| GPT-6 Sol · GPT-6.1 Sol · GPT-6 Astra · GPT-5.6 * | — | any | — | — | — | — | 🔴 Retired — a GPT-6.2 or 6.1 Terra cell dominates each |

| Task shape | Dispatch |
|---|---|
| Line-by-line spec, codemod, rename, read-only sweep, inventory, micro-lookup — findings are facts, a gate catches a miss | **`terra medium`** |
| Standard build to a frozen plan (+ tests, error paths) | **`sol medium`** |
| Terminal-heavy with a written plan: box operations, build or infra debugging, data-pipeline runs, long shell sessions | **`sol medium`** |
| Terminal-heavy work that also leaves a decision open | **`sol max`** |
| Hard build — the worker must decide something the plan leaves open | **`sol max`** |
| Review; research where the finding *is* a judgement | **`sol max`** |
| Plan partner (Step 1b); attack a design, plan, security claim, migration; frontier-hard work | **`astra xhigh`** |
| Escalation — `sol max` failed the gate or came back shallow | `astra xhigh` |

Rules that keep the routing honest:

- 🔴 **Stay on a measured hull cell.** Every effort of every routed model is measured on
  Slopalytics. The four routed cells are the hull of both curves; do not move Sol off medium or
  max, or Astra off xhigh, without a failed run. `--boost` is the only route between them.
- 🔴 **Escalate on evidence.** Ladder: `terra medium` → `sol medium` → `sol max` → `astra xhigh`,
  each step re-run **once** with the failure pasted into the brief (resume is not possible across
  models). A miss on `astra xhigh` goes to the boss, or to a Claude cell through §Fallback —
  nothing above it is worth its price.
- 🔴 **Log the verdict.** At Verify, append one row per worker to `~/.claude/teamwork-ledger.md`
  (`date · repo · shape · cell · verdict · reason`); the routing reference moves a shape one step
  when the ledger says so.
- 🔴 **`ultra` is never a routed rung** (not measured).

Write every pick into `<run>/ROUTING.md` with one line of reasoning **and its cost per solve**,
**before** dispatch. A routing decision you cannot justify in one line is one you guessed.

---

## Step 1b — make the plan with Astra, then freeze it

🔴 **Prevents: a Claude plan built by Claude workers with Claude's blind spots — the thing this
skill exists to avoid.**

The plan is not written alone and then reviewed; it is made in a round-trip with a second model
family, and only the frozen result goes to the coders.

1. **Draft.** You write `PLAN.md` yourself from `TASK.md`, `BASELINE.md` and the research
   returns: steps, file map, worker count, gates, and your own weakest point named.
2. **Send it to the plan partner.** Dispatch `astra xhigh`, `--sandbox read-only`, with a brief
   that carries the draft **and** `TASK.md` verbatim (C1 — it has seen nothing). The ask is fixed:
   *"attack this plan — where is it wrong, what does it miss against the task, what would you do
   instead; per finding: severity, the quoted line, the evidence, the fix; then one verdict line."*
   Its document lands in `<run>/plan-partner.md`.
3. **Reconcile.** Accept or reject each finding in `DECISIONS.md` with a one-line reason. Rewrite
   the plan where you accepted. A rejected BLOCKING needs a measured reason, not a preference.
4. **Freeze.** One more partner round only if the rewrite changed the shape of the plan (new
   files, new data shape, a step removed). Two rounds is the cap — a plan still moving after two
   rounds is under-specified, go back to research.
5. **Re-run the partner on evidence only.** A shallow or contradictory partner return re-runs
   once on `astra xhigh` (resume its thread, C2) with the failure named in the brief. A second
   miss is yours to settle — there is no higher Codex cell.

The plan partner is a seat, not a role the boss delegates to: **you still own the plan.** Astra's
findings are evidence you judge, exactly like a reviewer's.

```
🔵 **Astra 6.2 · xhigh** · plan-partner · read-only — attacking PLAN.md v1   (6,18 $/solve)
🟢 **Astra 6.2 · xhigh** plan-partner done — 4 findings, 2 BLOCKING (thread 019f…)
🔵 **Boss** — accepted 3, rejected 1 (measured: the index exists) → PLAN.md v2 frozen
```

---

## Step 2 — no automatic boost

`codex-worker.sh` **dispatches the rung you picked.** The old "+1 rung" rule is gone: it moved every
worker off the hull cell it was routed to onto a pricier one that the hull already rejected.

```bash
${CLAUDE_SKILL_DIR}/scripts/codex-worker.sh --print-rung --model sol --effort medium
# model=gpt-6.2-sol
# effort=medium
```

`--boost` still exists and adds one effort notch **inside the same model** (never a model change).
Use it only for a worker that already failed once on its measured cell and record why in
`DECISIONS.md`.

---

## Step 3 — dispatch

```bash
${CLAUDE_SKILL_DIR}/scripts/codex-worker.sh \
  --run   .ai-workflow/runs/<slug> \
  --name  reviewer \
  --model sol --effort max \
  --sandbox read-only \
  --brief .ai-workflow/runs/<slug>/briefs/reviewer.md
```

The worker writes its document to `<run>/reviewer.md` and its resume handle to
`<run>/reviewer.thread-id`.

Exit codes are the contract you branch on:

| Code | Meaning | What you do |
|---|---|---|
| `0` | Done | Read the summary; open the file only if you need detail |
| `64` / `69` | Bad invocation / missing tool | Your bug. Fix and re-dispatch |
| `70` | Codex failed — crash, failed turn, no completion | **Resume the thread id**, do not restart from zero |
| `75` | **Rate limited** | Stop dispatching. Go to §Fallback |

A `SOFT_LIMIT=1` on stderr means ≥85% of the window is spent — finish the batch, then re-check
the budget before opening another.

---

## Step 4 — everything else is `teamwork`

Intake, baseline, coverage map, your own findings first, provenance on every measurement,
disjoint file ownership, the reviewer attacking rather than admiring, your re-run being the
evidence, and the closing self-audit against the user's original words. All nine apply unchanged.
Do not reinvent them here.

---

## The four disciplines that exist only because the worker is Codex

### C1 · The brief is the only channel — write it as if to a stranger

🔴 **Prevents: a worker confidently solving a different problem.**

A Claude subagent inherits this conversation. **A `codex exec` process starts from zero** — it
has never seen the user's request, your baseline, the earlier workers, or a single thing you
worked out. Anything you leave implicit is simply absent.

Every brief states, in full: the repo root and run directory, the exact files it owns and the
exact files it must not touch, the acceptance criterion **copied verbatim from `TASK.md`**, the
repo traps it will otherwise each rediscover separately, the gates to run, and where to write.
This is `teamwork`'s brief template with nothing assumed. It is the single largest cause of
wasted Codex runs.

### C2 · A dead worker is resumable — resume it, do not restart it

🔴 **Prevents: paying twice for the same reasoning.**

Codex persists a thread. When a worker exits `70`, its thread id is already in
`<run>/<name>.thread-id` — the dispatcher writes it *before* any failure exit precisely so a
crashed session stays recoverable. Re-dispatch with `--resume "$(cat <run>/<name>.thread-id)"`
and a short brief naming what went wrong. Restarting throws away everything it had worked out.

This is a real advantage over Claude subagents, where a dead agent is dead. Use it.

### C2b · A worker can measure, not only write code

🟢 **What this buys: a worker's finding can be a measurement rather than a reading of the code.**

Because the dispatcher runs without an OS sandbox (C3), a worker here can do what a Claude worker
can: reach the registry over the local tunnel, call production over HTTPS, run `tsc`/`vitest`,
drive a browser. Measured 11.09.2026 from a lane — database connect 404 ms, a `count(*)` over
`screener_index` 1 376 ms, `https://efirma.sk` 200 in 254 ms, all inside one `tsx` process.

🔴 **Do not plan a run around "Codex cannot measure".** That limit is real but belongs to the
`mcp__codex__codex` MCP tool, which does run a sandbox and does refuse local sockets. Two routes,
two different answers — so every capability claim must say which route produced it.

Three things make a capable worker *look* incapable. Name them in the brief or you will read a
false negative:

- 🔴 **A worktree does not carry the local configuration the main checkout has** — it is
  gitignored, so it is simply absent there. A brief that assumes otherwise makes the worker fail
  with `ENOENT` and report "no database access", which is indistinguishable from a sandbox
  refusal. Give absolute main-checkout paths in the brief, whatever tree the worker runs in, and
  do not try to duplicate that file into the lane.
- 🟠 `tsx -e` compiles to CJS, so a top-level `await` fails to transform. Wrap probes in
  `(async () => { … })()`.
- 🟠 `count(*)::bigint` arrives through node-postgres as a **string**, so a `typeof === "number"`
  check on it is false.

### C3 · Workers run without an OS sandbox — file ownership is the only guardrail

🔴 **Prevents: two workers silently destroying each other's work, with nothing to catch it.**

The dispatcher runs Codex with `--dangerously-bypass-approvals-and-sandbox`, because this host's
sandbox broker crashes mid-run and takes the session with it. Isolation is therefore enforced by
the **brief and your diff review**, not by the operating system.

Consequences, all mandatory:

- **Never run two `workspace-write` workers in the same tree.** Give each its own git worktree,
  or serialise them. This is not a preference.
- `--sandbox read-only` is recorded as intent for the log; it does not restrain the process.
  Read-only workers are read-only because their brief says so and because you check.
- For a large shared file, partition *within* it by named region and say so explicitly:
  *"use targeted edits with unique anchors; never rewrite this file wholesale."*

### C4 · Verify what actually ran, not what you asked for

🔴 **Prevents: reporting a Sol-max review that was a Terra-medium review.**

The dispatcher prints `model=`, `effort=` and `boosted_from=` from the invocation it really made,
and the JSONL log records it. Check it against `ROUTING.md` before you trust a finding's weight.
A misrouted worker is not a wrong answer — it is a *differently-calibrated* answer, which is
harder to spot and easier to over-trust.

---

## Fallback — when Codex runs out, the run does not stop

🔴 **Codex limits are account-wide** (`limit_id: "codex"`), not per-model. Dropping Astra → Terra
after a hard limit restores nothing; it only stretches a budget that is *nearly* spent. This is
the fact that makes a substrate fallback necessary rather than a routing tweak.

**Trigger:** a `codex-budget.sh` verdict of `FALLBACK`, or any worker exiting `75`.

**What you do, in order:**

1. **Stop dispatching to Codex.** Let in-flight workers finish or fail on their own — they write
   to disk continuously, so check the tree before assuming their work is lost.
2. **Announce it on its own line**, with the reset time so the user knows when Codex returns:
   ```
   🟠 **Codex limit reached** · resets 10.08.2026 07:30 — remaining workers switch to Claude-only teamwork
   ```
3. **Switch the run, not the plan.** `TASK.md`, `BASELINE.md`, `DECISIONS.md`, `ROUTING.md`, the
   coverage map, every brief and every completed worker document are model-agnostic and stay
   exactly as they are. Only the substrate changes: the run continues as **`teamwork`
   (Claude-only)** — re-dispatch the *same brief file*, verbatim, on the `teamwork` cell that
   matches the Codex seat. This is why briefs live on disk.
4. **Map each Codex seat to its `teamwork` cell** — dispatched with the Agent tool and an explicit
   `effort`:

   | Codex seat | `teamwork` cell | $/solve |
   |---|---|---|
   | `terra medium` — line-by-line spec (no terminal) | **Sonnet 5.6 · `medium`** (`Agent({model: "sonnet", effort: "medium"})`) | 1,48 $ |
   | `terra medium` — read-only sweep, inventory | **Sonnet 5.6 · `low`** (`Agent({model: "sonnet", effort: "low"})`) | 1,25 $ |
   | `sol medium` coder — standard build (tests, error paths) | **Opus 5.6 · `low`** (`Agent({model: "opus", effort: "low"})`) | 2,26 $ |
   | `sol medium` terminal worker · `sol max` judgement | **Opus 5.6 · `high`** (`effort: "high"`) | 3,21 $ |
   | `astra xhigh` plan partner / hardest / escalation | **Opus 5.6 · `xhigh`** (`effort: "xhigh"`) | 5,45 $ |

   🔴 This mapping is the *only* place a Claude worker appears in this skill, and it exists only
   because the run has become a `teamwork` run. The five cells of `teamwork` are the whole list: no Haiku, no Fable, no 5.5 model.
   🔴 **Inside the Codex CLI there is no Claude fallback** — the run pauses until the window
   resets; say the reset time and stop.

5. **Record it in `DECISIONS.md`**: which worker tripped the limit, the reset timestamp, and
   which workers ran on which substrate. A run whose findings came from two model families must
   say so — otherwise a later reader compares incomparable evidence.
6. **Do not switch back mid-run**, even if the window resets. A run that flip-flops substrates
   produces findings that cannot be weighed against each other. Finish on Claude; the next run
   preflights fresh.

**Degraded mode** (verdict `DEGRADE`) is the softer version and is worth taking before you are
forced to: halve the batch, keep every worker on its measured cell, and put the most valuable single
worker — almost always the adversarial reviewer — through Codex first. Spend the last of the
budget on the job only a different model family can do.

---

## Live narration — the user must always see which model is working

Emit a status line as **its own line** at two moments for every worker: on dispatch, and when the
result lands. Never run a worker silently.

```
🔵 **Sol 6.2 · max** · reviewer · read-only — attacking the score design   (2,56 $/solve)
🟢 **Sol 6.2 · max** reviewer done — 5 findings, 3 BLOCKING (thread 019f…)
🔵 **Boss** — judging those 5 myself; recording accept/reject
🔵 **Sol 6.2 · medium** · coder · workspace-write — implementing the frozen plan (1,15 $/solve)
🟠 **Codex limit reached** · resets 10.08.2026 07:30 — switching to Claude-only
🔵 **Opus 5.6 · low** · coder — same brief, Claude substrate via the Agent tool (2,26 $/solve)
```

Lead a result line with its outcome marker instead of 🔵 — 🟢 done, 🟠 changes requested,
🔴 blocked or failed — and include the thread id whenever a Codex worker ran, because that is the
handle for resuming it.

Keep a phase tracker current so the whole journey stays visible:

```
🟢 INTAKE → 🟢 BASELINE → 🟢 RESEARCH(Terra×2) → 🟡 PLAN(boss + Astra·xhigh) ← current → ⚪ BUILD(Sol·medium) → ⚪ VERIFY → ⚪ AUDIT
```

---

## Run state on disk

Runs live under `.ai-workflow/runs/<slug>/` — gitignored in full, so nothing here reaches a
commit. `teamwork`'s files, plus four that exist because the workers are separate processes:

```
<run>/TASK.md               the contract, transcribed before any thinking
<run>/BASELINE.md           what was already broken
<run>/DECISIONS.md          your findings, recorded BEFORE workers report; every override; the substrate switch
<run>/ROUTING.md            every dispatch: rung, cost per solve, one line of why
<run>/briefs/<worker>.md    the brief — the ONLY channel to a context-less process (C1)
<run>/plan-partner.md       Astra's attack on the draft plan (Step 1b)
<run>/<worker>.md           the worker's document, written by codex -o
<run>/<worker>.thread-id    resume handle (C2)
<run>/logs/*.jsonl          raw event log — local only, never committed
<run>/.codex-budget.json    last observed rate-limit telemetry
<run>/REVIEW.md             the critique, plus your accept/reject on each finding
<run>/REPORT.md             plain-language close-out
```

`new-run.sh <slug> codex` from `.ai-workflow/scripts/` scaffolds the `teamwork` half if you want
the templates; `briefs/` and `ROUTING.md` you create.

---

## Practical limits

- **3–4 workers per batch.** Wide fan-out degrades the session and burns the shared budget faster
  than you can read the results.
- **Batch with yourself in the loop** — research, then plan-with-Astra, then build. The entire
  value is reading the measurements *before* you design and Astra's attack *before* you freeze.
- **`--dry-run` and `--print-rung` are free.** Preview a dispatch before spending on it.
- **Budget is shared, so route by cost per solve.** `astra xhigh` on an inventory task costs ~13×
  what `terra medium` costs per task for the same answer, and steals budget from the plan attack
  that needed Astra. Climb the ladder on a miss; never pre-pay for Astra "to be safe".
- **The logs are raw transcripts.** When a worker's returned summary is truncated, read
  `<run>/<worker>.md` — never paste a JSONL log into your context.
