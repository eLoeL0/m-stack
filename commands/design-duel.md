---
description: Build two competing design variants of a UI (taste-skill vs hallmark), present both for approval, or merge the best of each into a final.
argument-hint: <component | page | route | design brief>
---

# /design-duel

Produce **two independent design variants** of the requested UI, judged side-by-side, then land only what the user approves. One variant is driven by the `design-taste-frontend` skill, the other by the `hallmark` skill — so we see two genuinely different design philosophies on the same brief instead of one model's default.

Target / brief: **$ARGUMENTS**

## Rules
- **Never touch the live files until the user approves a winner.** Build variants in isolation.
- This is a real tradeoff for the user to decide — present, don't auto-pick (per the global "push back / propose, don't ask" rules).
- Keep both variants functionally identical (same data, props, routes); only the **design** differs.

## Steps

1. **Scope the brief.** If the target is ambiguous (which component/route, mobile/desktop, light/dark, constraints), ask 1–3 sharp questions first. Otherwise restate the brief in one line and proceed.

2. **Build both variants in parallel, isolated.** Spawn two subagents, each in its own git worktree (`isolation: worktree`) so they can't clobber each other or the main checkout:
   - **Variant A — Taste:** instruct the agent to design strictly via the `design-taste-frontend` skill.
   - **Variant B — Hallmark:** instruct the agent to design strictly via the `hallmark` skill.
   Each implements the same brief end-to-end (component/page renders with real data on the dev server).

3. **Render both.** Start/verify the dev server on :3000 and capture screenshots of each variant at the relevant breakpoints (desktop + mobile 390×844 via the standalone headless-chromium harness — the Playwright MCP can't resize). Real data from `.env.local`.

4. **Present side-by-side.** Show both screenshots with a tight comparison: 3–5 bullets each (layout, typography, motion, density, how non-templated it feels), plus a one-line honest recommendation. Note any correctness/perf/a11y concerns either variant introduced.

5. **User decides — one of:**
   - **A** or **B** → land that variant into the real files, then run typecheck + the relevant verification.
   - **Merge** → synthesize the strongest elements of each into a single final implementation, render + present it once more for approval before landing.

6. **Land + verify only after approval.** Apply to the real files, `pnpm typecheck`, screenshot the final in place, and report. Do not commit/push unless explicitly asked (per the no-auto-push rule).

## Notes
- If either skill isn't loaded (fresh install needs a restart), say so before starting.
- Worktrees that end up unused are auto-cleaned; don't leave stray branches behind.
- Scale effort to the brief: a single component is one quick pass each; a full page warrants the full render + compare loop.
