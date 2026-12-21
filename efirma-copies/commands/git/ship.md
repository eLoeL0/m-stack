---
description: "Consolidate prod with dev — gate everything on dev, fast-forward main, verify the deploy, roll back if it regressed."
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

**Early start (29.10.2026).** In ares the `UserPromptExpansion` hook (`scripts/wf/early-start.sh`) may have started the script already, the moment the command was typed. If the context holds `wf early-start: <run-id>`, do not start the script again: run `scripts/wf/attach.sh <run-id>` with Bash `timeout: 600000` (again on exit 124), then continue from the step after the script call with its output. A script exiting 9 means another copy of it is running — attach to the run id it names.

The **only** way code reaches production. Triggered by `/git:ship` or by the user saying *"consolidate prod with dev"* / *"push dev to prod"*.

This is the approval gate. The user asking for it **is** the approval — do not ask again, and do not ship without being asked.

## Why it is shaped this way

`main` is never checked out. It moves only by fast-forward push, so history can never be rewritten and a divergence fails loudly instead of quietly. The box nightly cron pulls `origin/main` and self-deploys, so anything that reaches `main` also runs the data pipeline — that is why the gates are not optional.

## Steps

1. **What goes live** — `ship.sh` prints the pending commits itself (and exits 0 with "nothing to ship" when there are none), so do not run `status.sh` first: it only delayed the ship (~19 s, W3 29.10.2026).

2. **Lanes left behind** — after the ship, name every lane that still has commits (`"$WF/status.sh"`) in the report. Do not ask before shipping; the owner typing `/git:ship` is the approval.

3. **Run the gates and promote.**
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/ship.sh"
   ```
   Order is fail-fast (ares): build-breaker guard → `tsc --noEmit` → `pnpm test` → **build proof** → fast-forward push. Any failure leaves production **untouched**.

   **Gate 4 no longer builds on this machine (17.09.2026).** Every sha reaching `main` was already built once by Vercel when it landed on `dev` — same 4-core / 8 GB builder, same `pnpm build` — so the gate asks the Vercel API for a **READY build of this exact sha** (matched on `githubCommitSha`, any ref) and passes on that, printing which deployment it reused and how long that build took. The local `pnpm build` (2,5–17 min on this laptop, and where both 16.09 ships stalled) runs **only as the fallback**: no token, a rejected token, a docs-only tip the Ignored Build Step skipped, or a `--from` hotfix that never touched `dev`.
   - Fix failures and re-run. Cap at 3 fix attempts, then stop and report exactly what still fails.
   - `--dry-run` runs every gate without moving `main`.

   **Build server (ares only).** `main` builds on the Hetzner build server when its mode is `live` (`builderctl mode main live`, runbook `docs/runbooks/build-on-hetzner.md`); there is no ship flag for it.

4. **If gate 4 fell back to the local build, find out why before trusting it.** *(ares only — steps 4–6 are skipped elsewhere.)* A green local build proves the code compiles; it does not prove the **builder** can — production compiles on the same 4-core / 8 GB Vercel machine as `dev`, near its memory ceiling. The fallback fires when there is no green Vercel build of the sha being shipped, and the usual reason is that `dev` did not build green. Check:
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-watch.sh" dev
   ```
   If `dev` cannot build, production will not either — fix that first rather than discovering it on `main`, where the same commit also feeds the nightly data pipeline. (Exit 3 on a docs-only tip is the Ignored Build Step, not a failure — there the fallback is correct.) `/git:land` step 5 carries the full duration-based triage table and the memory levers; do not lower the `NODE_OPTIONS` heap without redoing the budget in `next.config.ts:144-176`.

5. **🔴 Confirm the push actually produced a production build.** `ship.sh` pushes `main`; it does not deploy. Vercel deploys on the push event, and that event can be lost — on 17.08.2026 a GitHub outage swallowed it, no build was ever started, and production kept serving the previous release. `ship.sh` prints this line with the sha filled in; run it verbatim:
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-watch.sh" main --sha=<the sha ship.sh printed>
   ```
   **Exit 3 = no build exists for that commit.** That is not a slow build and it is not green — the fix is the retrigger command the script prints, or the repo's own precedent of an empty `chore: retrigger Vercel build` commit. Never substitute the newest deployment on `main`; that was the false green this check replaced. On exit 0 the script also prints which domains point at the build, because a READY build whose alias went to another session's CLI deploy is still not the live site.

6. **Prove production is healthy** — a green build is not a working site:
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/smoke.sh"
   ```
   It waits for the production deploy, then checks nine journeys return 200 **and** contain content only a real render produces. On failure it prints the exact rollback command — surface that to the user immediately and offer to run it.

7. **Announce the deploy on its own line**, before anything else in the report:

   ```
   👤 **prod** — shipped N commit(s) → https://www.efirma.sk
   ```

   The URL is ares only; elsewhere the script prints `→ pushed to origin/main`. 👤 is the production channel marker (real users). 🔧 is dev. Never let a deploy pass silently.

8. **Report** in house style: what shipped, gate results, smoke results, the commit hash, and — if any DB migration is pending — the **🟣 ACTION REQUIRED** block, because `git push` runs zero migrations (`plan-storage/unmigrated-db.md`).

## Hard rules

- Never `git push origin main` by hand; only `scripts/wf/ship.sh` moves production.
- Never force-push `main` except the printed rollback command, and only with the user's word.
- Never skip a gate to "save time".
- If `main` has diverged, merge `origin/main` into `dev` first and re-run — never rebase or force.

## In other repos

Through `~/.claude/wf` it ships the repo you are standing in: `dev` must be a fast-forward of `origin/main`, the `dev` tip is gated in a clean throwaway worktree with what the repo has (its `typecheck` script, else `tsc --noEmit` with a `tsconfig.json`; `lint:admin` only if defined), then `dev` is fast-forward pushed to `main`. `--dry-run` gates without moving `main`. Skipped, named in one line: the test-suite baseline, the Vercel build proof, the deploy watch, the smoke test, the efirma URL. **A repo with no `origin/dev` branch refuses** and touches nothing.
