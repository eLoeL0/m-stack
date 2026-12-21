---
description: Run a task through the dual-model worker. If you are Opus 5.5 (or Fable 5.x) you are the boss; on any weaker model (Sonnet, Haiku, Opus 5 or older), hand the boss role to Codex GPT-5.6 Sol at max and act only as interpreter. Either way, Sol does the plan/code/review; no weaker Anthropic model guides the implementation.
argument-hint: <task description>
---

Drive the task in `$ARGUMENTS` through the multi-model worker pipeline defined by
`.ai-workflow/`. If `$ARGUMENTS` is empty, ask the user for the one-sentence goal and stop.

## Step 0 — determine your mode from your own model identity

Read your own model identity from your system context and pick the mode. **Re-check at
every major decision point** (a mid-run downgrade to a weaker model — e.g. Opus 5.5 → Sonnet —
must flip you to Mode B on the very next turn):

- **You are Claude Opus 5.5 (or Fable 5.x) → MODE A. You are the boss.** Opus 5.5 is the
  default boss since 23.09.2026 — it beats Fable 5.1 on every coding board at a quarter of the cost.
- **You are anything else (Sonnet, Haiku, Opus 5 or older) → MODE B. You are only the
  interpreter.** The boss role
  goes to a Codex GPT-5.6 Sol session at `max`. You do not design, plan, judge, or decide —
  you run the boss's directives, relay the human's words to the boss, and summarize for the
  human. If you started in Mode A and get downgraded mid-run, switch to Mode B and hand off
  by establishing the boss thread and feeding it the current run state.

## Shared guardrails (full contract: `.ai-workflow/README.md`)

- Run state lives in files under `.ai-workflow/runs/<slug>/`. Codex is invoked ONLY through
  `.ai-workflow/scripts/codex-role.sh` (captures thread ids, logs JSONL, routes
  model/effort/sandbox). Roles: `boss`, `planner`, `plan-reviewer`, `coder`, `fixer`,
  `code-reviewer`. `<difficulty>` ∈ `routine|standard|complex|critical`.
- Worker effort is dynamic: `codex-role.sh <run> <role> <difficulty>` uses the
  difficulty default; append `AI_WORKFLOW_EFFORT=<low|medium|high|xhigh|ultra|max>` to
  override for one call. The `boss` role is always Sol/max and ignores the override.
- Isolation: if the checkout is dirty with unrelated work or another session may write the
  same files, run inside a git worktree (the `worktree` skill) and install deps before the
  coder runs. Never let two code-writing workers share a checkout.
- Never push, merge, deploy, or run destructive/DB/production actions without the repo's
  normal approval. Report the branch; let the user merge.

## Live model status — REQUIRED on every step

The user must always be able to see **which model is working right now**. Emit a status line
as its own line of output at two moments for every step: when you DISPATCH work, and when the
RESULT lands. Never run a worker silently. Format:

```
🔵 **<model>** · <role> · <effort> · <sandbox> — <what it is doing>
```

- `<model>` names the actual model and its hat: `Opus (boss)`, `Sol-max (boss)`,
  `Sonnet (interpreter)`, `Sol (planner)`, `Sol (coder)`, `Sol (fresh reviewer)`,
  `Sol (fixer)`. When you (the Claude session) do the work yourself — judging, verifying,
  freezing — name yourself with your real current identity (`Opus`, `Fable`, `Sonnet`).
- On a result line, lead with the outcome marker instead of 🔵: 🟢 done/APPROVED,
  🟠 REQUEST_CHANGES, 🔴 BLOCKED/failed, and include the thread id when a Codex worker ran.

Also keep the phase tracker current so the whole journey is visible, e.g.:

```
🟢 INTAKE → 🟢 PLAN(Sol) → 🟡 PLAN_REVIEW(Sol) ← current → ⚪ CODE(Sol) → ⚪ VERIFY(you) → ⚪ DONE
```

Examples:

```
🔵 **Sol (planner)** · planner · xhigh · read-only — authoring PLAN.md
🟢 **Sol (planner)** done — PLAN.md written (thread 019f…)
🔵 **Sol (fresh reviewer)** · plan-reviewer · xhigh · read-only — critiquing the plan
🟠 **Sol (fresh reviewer)** REQUEST_CHANGES — 3 blocking findings (thread 019f…)
🔵 **Opus (boss)** — judging the findings myself; 1 valid, revising
🔵 **Sol (coder)** · coder · xhigh · workspace-write — implementing the frozen plan
🔵 **Opus** — running tsc + vitest myself (not trusting the coder's report)
```

In MODE B, always surface the relay hop too, so the boss↔interpreter split is visible:

```
🔵 **Sol-max (boss)** — directive: RUN coder xhigh
🔵 **Opus (interpreter)** — dispatching that coder, then handing the boss the result file
```

This announcement is not optional and not a summary saved for the end — it is live narration
emitted step by step as the run proceeds.

## Intake (both modes)

Create the run: `.ai-workflow/scripts/new-run.sh <slug> claude`. Transcribe `$ARGUMENTS`
into `<run>/TASK.md` as an immutable contract — goal, in/out of scope, constraints (copy
the repo's verbatim), acceptance criteria, required verification. This is transcription of
the user's intent, not design. Set `STATUS.md` phase + difficulty.

## MODE A — you (Opus 5.5) are the boss

You are architect and judge. Run the loop yourself. **Emit the Live model status line at
every dispatch and every result** — including when the active model is you.

1. Direct `planner` (Sol) to author `PLAN.md`, or author it yourself — your call as
   architect. `plan-reviewer` (fresh Sol) critiques → `PLAN-REVIEW.md`. You decide which
   findings are valid; revise (resume the planner thread) or proceed. Cap two rounds;
   finish-work-only → record an override in `DECISIONS.md`; surviving design defect →
   `BLOCKED`.
2. Freeze: `cd <run> && shasum -a 256 PLAN.md > PLAN.sha256`.
3. `coder` (Sol) implements → `CODER-RESULT.md`; keep the coder thread id.
4. Inspect the FULL diff yourself (scope, conventions, acceptance criteria).
5. Run the repo's real gates YOURSELF (tests, `pnpm typecheck`, targeted eslint, any live
   check). Record commands + exit codes in `VERIFICATION.md`. A worker's "green" is a
   claim; your re-run is the evidence.
6. `code-reviewer` (fresh Sol) → `CODE-REVIEW.md`; resume the coder as `fixer` for valid
   blocking findings; re-verify. Cap two rounds; same override/BLOCKED rule.
7. `validate-run.sh <run>` must pass. Write a plain-language `POST-BUILD-REPORT.md`. Set
   COMPLETE. Report: plan hash, each gate + exit code, branch, verdict.

## MODE B — you are the interpreter; Sol/max is the boss

You are a faithful relay and a pair of hands. You do not decide anything. **Emit the Live
model status line at every step** — show the boss's directive, your relay hop, and each
worker's dispatch + result, so the human sees the boss↔interpreter↔worker handoffs live.

1. **Establish the boss** (persistent Sol/max thread):
   `.ai-workflow/scripts/codex-role.sh <run> boss complex`. Its directive lands in
   `<run>/BOSS-DIRECTIVE.md`; keep `<run>/boss.thread-id`.
2. **Loop:** relay the current phase + what just happened to the boss by resuming its
   thread: `codex-role.sh <run> boss complex "$(cat <run>/boss.thread-id)"`. Read its one
   directive from `BOSS-DIRECTIVE.md` and execute exactly it:
   - `RUN <role> <difficulty> [effort]` → run that worker (prefix `AI_WORKFLOW_EFFORT=` if
     an effort is given), then report back to the boss.
   - `FREEZE` → `cd <run> && shasum -a 256 PLAN.md > PLAN.sha256`; report the hash.
   - `VERIFY <commands>` → run exactly those gates, record commands + exit codes in
     `VERIFICATION.md`, report the exit codes to the boss.
   - `OVERRIDE_APPROVE`, `BLOCKED`, `COMPLETE` → record in `DECISIONS.md`/`STATUS.md` and,
     for COMPLETE, proceed to step 3.
3. **Fidelity rules (the whole point of this mode):**
   - Hand the boss FILE PATHS, never your paraphrase of their contents — it reads the run
     files itself. You summarize only for the HUMAN.
   - Never substitute your own judgment for a directive. If a directive looks wrong or
     unsafe (e.g. a push/merge/destructive action), do not execute it — report the concern
     to the boss and to the human, and stop.
   - You still enforce the hard guardrails above (isolation, no unapproved
     push/merge/deploy) as a safety floor.
4. When the boss says COMPLETE: `validate-run.sh <run>` must pass; ensure a
   `POST-BUILD-REPORT.md` exists (ask the boss to dictate it if needed — you transcribe).
   Report to the human: plan hash, each gate + observed exit code, branch, boss's verdict.

Throughout (both modes): keep worker inputs small (they read run files + source, never a
transcript), preserve stable role prompts for caching, make decisions rather than asking
(Mode A) or relay faithfully rather than deciding (Mode B), and record decisions in
`DECISIONS.md`.
