---
description: Generate a session handoff document (typed state, not prose) so a fresh agent can continue this work without re-deriving context
argument-hint: [optional short label for this session, e.g. "auth-refactor"]
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git log:*), Bash(git status:*), Write
---

# Context
- Current git status: !`git status --short`
- Recent commits this session may relate to: !`git log --oneline -15`
- Uncommitted diff (if any): !`git diff`
- Project conventions (if present): @CLAUDE.md

# Task

Generate a **session handoff document** summarizing this session so a fresh agent (or the user) can continue safely without re-deriving context. Treat this as typed state, not a narrative recap — every section must be independently checkable, not just readable. Be honest rather than optimistic, especially about what was NOT verified.

Session label: $ARGUMENTS (if empty, infer a short slug from the work done this session)

Fill out every section below. If a section genuinely doesn't apply, write "N/A — [why]" rather than omitting it.

## 1. Goal of this session
One or two sentences, scoped narrowly to what this session actually attempted.

## 2. Current status
State one of: not started / in progress / blocked / done-pending-verification / done. Then one paragraph of plain-terms status.

## 3. Source of truth
Where the next agent verifies facts instead of trusting this doc: relevant files/paths/routes, relevant data sources or queries, prior deliverable files this builds on or supersedes.

## 4. Files changed
Every file touched this session with a one-line "why." If nothing changed (pure investigation), say so explicitly.

## 5. Commands run & verification evidence
Commands executed and what was actually observed as a result. Distinguish clearly between what was measured/tested and what was merely assumed to work — never let an unverified claim pass as a verified one.

## 6. Decisions made & rationale
Irreversible or hard-to-reverse choices (schema changes, deleted data, renamed/dropped fields, config changes) with reasoning. Flag anything that touched production or shared state explicitly.

## 7. Unverified assumptions
Things believed but not confirmed this session. This is the section most likely to get skipped — do not skip it. If root cause wasn't actually confirmed, say that plainly rather than implying it was.

## 8. Open questions / blockers
What's stopping completion, and which items need a decision from the user vs. which the next agent can resolve independently.

## 9. Explicit scope boundaries / exclusions
What was deliberately left out of scope this session and why, so the next agent doesn't assume it was forgotten.

## 10. Next safe action
The single next concrete step, recommended (not a menu of options). If genuinely ambiguous, name the ambiguity and the tradeoff.

## 11. Future-oriented outlook
- Where this fits in the bigger picture of the project's roadmap or other in-flight work.
- What this unlocks or unblocks downstream.
- What was deliberately NOT set up but should be anticipated later (monitoring, follow-up work, further research passes).
- Risks/decay to watch for if this isn't revisited soon.
- Suggested trigger/horizon for revisiting this.

## Project conventions
If a CLAUDE.md or similar project convention file exists, restate the conventions most relevant to this session verbatim at the end of the doc (e.g. testing discipline, deployment rules, style guides). If none exists, omit this section.

# Output

Write the completed document to docs/handoffs/handoff-$ARGUMENTS-<YYYY-MM-DD>.md (use today's date; if $ARGUMENTS is empty, omit that segment from the filename). Create the docs/handoffs/ directory if it doesn't exist. After writing, print the file path and a 3-line plain-text summary of sections 2, 8, and 10 so the user can see the state at a glance without opening the file.
