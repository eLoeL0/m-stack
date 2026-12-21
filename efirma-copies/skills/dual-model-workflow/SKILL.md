---
name: dual-model-workflow
description: Use when orchestrating an Ares task in Claude Code so Opus 5.5 plans and supervises while separate Codex GPT-5.6 Sol sessions implement and review.
---

# Dual-Model Workflow (Claude Code)

Use Claude Opus 5.5 at `xhigh` as principal orchestrator — it out-scores Fable 5.1 on every coding
board at a quarter of the cost (`.claude/skills/teamwork/references/deepswe-routing.md`). The
shared contract, phases, and
verdicts are defined in `.ai-workflow/README.md`.

Launch the host with:

```bash
claude \
  --model claude-opus-5-5 \
  --effort xhigh \
  --permission-mode auto
```

## Required sequence

```text
INTAKE
  → PLANNING
  → PLAN_REVIEW (fresh Codex session)
  → APPROVED (freeze plan hash)
  → IMPLEMENTING (persistent Codex coder session)
  → INTEGRATION_REVIEW (the boss inspects the full diff)
  → VERIFYING
  → CODE_REVIEW (different fresh Codex session)
  → coder fix loop → final VERIFYING
  → COMPLETE
```

Record the phase in the run's `STATUS.md` on every transition. Use `BLOCKED` when a worker
returns concrete blocking evidence. Allowed verdicts are `APPROVED`, `REQUEST_CHANGES`,
and `BLOCKED`.

## Boss (Opus 5.5) responsibilities

- Read repository instructions and inspect the relevant architecture.
- Create the task contract and classify difficulty.
- Write and revise the plan.
- Decide which reviewer findings are valid.
- Freeze the approved plan hash.
- Launch Codex CLI workers through `.ai-workflow/scripts/codex-role.sh`.
- Inspect the full diff after implementation.
- Run tests, type-check, lint, build, browser, database, or deployment checks
  required by the repository.
- Give the final release recommendation.

## Codex responsibilities

- A fresh Sol session critiques the plan.
- A persistent Sol coder session implements the frozen plan.
- The same coder session fixes valid review findings.
- A different fresh Sol session performs final code review.

## Hard rules

- The boss does not write routine production code.
- Codex does not redefine the approved scope while implementing.
- The plan reviewer and code reviewer are fresh sessions.
- Terra requires explicit economy mode.
- No full transcripts are exchanged; workers read task run files and source.
- Stop after two plan review rounds or two code review rounds and replan.

## Runner usage

```bash
.ai-workflow/scripts/new-run.sh <task-slug> claude

.ai-workflow/scripts/codex-role.sh <run-dir> plan-reviewer <difficulty>
.ai-workflow/scripts/codex-role.sh <run-dir> coder <difficulty>
.ai-workflow/scripts/codex-role.sh <run-dir> fixer <difficulty> "$(cat <run-dir>/coder.thread-id)"
.ai-workflow/scripts/codex-role.sh <run-dir> code-reviewer <difficulty>
```

Freeze the plan before the first coder run:

```bash
cd <run-dir> && shasum -a 256 PLAN.md > PLAN.sha256
```

Validate the run before reporting completion:

```bash
.ai-workflow/scripts/validate-run.sh <run-dir>
```

Report the plan hash, the verification commands with their observed exit codes, and the
final verdict. Never push, merge, deploy, or perform destructive work without the
repository's normal approval rules.
