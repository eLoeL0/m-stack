---
description: Commit everything in flight and push it to dev (staging). Production is /git:ship — this command never touches main.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

## Presets (do not prompt)
- **Author**: `Martin Hatlas <martin.hatlas@gmail.com>`
- **Remote**: `origin` · **Target**: `dev` — never `main`

For every session's committed work at once, use `/git:land-full`; to also commit everything uncommitted everywhere — main checkout and every lane — `/git:push-full`.

This used to push straight to `main`. It no longer does. `main` is production *and* the branch the box nightly cron pulls and self-deploys, so it moves only through `/git:ship`, which gates it. Pushing here is safe and needs no approval: `dev` is SSO-walled and user-facing nothing.

## Pipeline

1. **Sweep the lanes.** For every worktree under `.claude/worktrees/lane-*` with uncommitted work, commit it on that lane's own branch (Slovak `feat:`/`fix:`, correct author). Then land each lane that has commits:
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/lane-land.sh" <name>
   ```
   Follow `/git:land` for conflict handling — both sides must survive; a genuine design clash stops and asks.
2. **Commit the main checkout.** It sits on `dev`. Stage only intended files — never `*.log`, `.env*`, credentials, or binary blobs.
3. **Build-breaker guard** *(ares only)*. `app/layout.tsx` must not import `cookies` from `next/headers` (breaks `/_not-found` under `cacheComponents: true`). Keep `lang="cs"`.
4. **Regression guard.** Read `git diff --cached`. If a hunk deletes or downgrades code already on `dev` and the user did not ask for that removal, it is a revert in disguise — stop and ask.
5. **Typecheck.** In ares: `pnpm typecheck` (TypeScript 7, ~20 s; never `npx tsc` — with a broken `node_modules` npx fetches the unrelated `tsc@2.0.4`, which prints a banner and exits 0) → fix every error. Elsewhere: the repo's own `typecheck` script, else `tsc --noEmit` when it has a `tsconfig.json`.
6. **Push.** `git push origin dev`. Never force-push. In ares the `pre-push` hook (`scripts/wf/hooks/pre-push`, step 3) gates a hand-push to `dev` by itself: `pnpm lint:admin` when the diff touches `components/admin/**`, the ESLint config or the dependencies, and `vitest --changed` against what `origin/dev` already has when it touches any script. The Vercel build stopped repeating `lint:admin` on 17.09.2026, so this hook and the land gate are the only places it runs — a red hook is a real error: **fix it, never `WF_FORCE=1`**. `lane-land.sh` and `sweep.sh` gate before they push and skip the hook's repeat with `WF_GATED=1`; that variable is theirs, never a hand-push override.
7. **Announce the deploy on its own line:**

   ```
   🔧 **dev** — pushed <hash> → https://ares-git-dev-nostressdigital.vercel.app
   ```

   The URL is ares only; elsewhere say `→ pushed to origin/dev`. 🔧 = dev, 👤 = production. Never let a deploy pass silently. If the work is meant for production, say so and point at `/git:ship` — do not ship it yourself.

## Hard rules
- Never `git push origin main`, never `git push origin dev:main` — that is `scripts/wf/ship.sh` only.
- Never force-push.
- Do not touch `cacheComponents` in `next.config.ts`; no `export const dynamic` — use `connection()` from `next/server`. *(ares only)*

## In other repos

Same pipeline, acting on the repo you are standing in: land its lanes with `"$WF/lane-land.sh"`, commit its checkout on `dev`, typecheck with what it has, `git push origin dev`. Skipped: the ares build-breaker guard, the pre-push hook (not installed there), the dev URL. **A repo with no `dev` branch: stop and say so** — never push to `main` instead.
