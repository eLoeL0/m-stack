---
description: Merge a finished lane into dev so it shows on localhost and the dev URL, then re-base every other lane on top.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

**Early start (29.10.2026).** In ares the `UserPromptExpansion` hook (`scripts/wf/early-start.sh`) may have started the script already, the moment the command was typed. If the context holds `wf early-start: <run-id>`, do not start the script again: run `scripts/wf/attach.sh <run-id>` with Bash `timeout: 600000` (again on exit 124), then continue from the step after the script call with its output. A script exiting 9 means another copy of it is running — attach to the run id it names.

`$ARGUMENTS` = lane name. Empty = land **every** lane that has commits, smallest first.

For every session's committed work at once, use `/git:land-full`; to also commit everything uncommitted everywhere, `/git:push-full`.

Landing puts work on `dev` only. `dev` is SSO-walled and never touches production, so **this needs no approval** — push it. Production is a separate, explicit step (`/git:ship`).

## When to land — MANUAL ONLY

**Landing is never self-triggered.** It happens only when the user asks for it. There is no exception for size, quality, or urgency.

| | |
|---|---|
| 🟢 **Land** | The user asked — `/git:land`, or "land it" / "ship it" / "push it" / "it's done, merge it". |
| 🟡 **Wait** | Everything else. Any feature, any size, finished or not, green or not. Finish it, verify it, say in one line that the lane is ready, and stop. |
| 🟡 **Wait** | Another lane is blocked on this work — say so and ask. Do not land to unblock it yourself. |
| 🔴 **Never** | `tsc` / build / tests red, or mid-refactor — even if asked. Say what is broken instead; a broken `dev` blocks every other session. |

Calibration: a session lands **zero** times unless the user says to. A green, finished, unlanded lane is the correct end state.

## Steps

1. **Land it.**
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/lane-land.sh" <name>
   ```
   The script commits any work-in-progress on the lane's own branch, merges into `dev`, runs `pnpm install` only if the lockfile moved, clears `.next/dev` only if a `use cache` surface changed (both ares only — the script skips them elsewhere), pushes `dev`, re-bases every other lane onto the new `dev`, and retires the landed worktree.

2. **If it exits 3, there is a real conflict** and the markers are left in the tree on purpose. Resolve them properly — never `-X ours` / `-X theirs`, never drop a side:
   - Read **both** sides plus enough context to understand intent.
   - 🟢 Both added different things → keep both, sensible order. Just do it.
   - 🟡 One side is strictly a later/better version of the same logic → keep it, note `file:line` + one-line reason.
   - 🔴 Both implement the same thing incompatibly → **stop and ask**, showing a tight side-by-side and your recommendation with a reason.
   Then `git add` the files, `git commit --no-edit`, and re-run the land script to finish the rebase sweep.

   A conflict that is more than a few lines, or several lanes conflicting at once → use **When lanes conflict — fast path** below instead of resolving mid-merge in the main checkout.

   **Exit 7 — the push carries a NEW migration file** (any repo with `lib/db/migrations/`; the database steps below are ares only). Before pushing, the script lists every `lib/db/migrations/*.sql` (rollbacks excluded) added in `origin/dev..dev`. dev's Vercel deployment reads the **production** accounts DB, so an accounts migration landed before it is applied breaks dev login (15.09.2026: ~6 min of `column tier_grant does not exist`). The lane is merged into `dev` **locally only**: nothing pushed, lane not retired. The script prints the exact push command plus a reset-and-re-land line.
   - Apply the migration first — accounts → `bindex_accounts`, registry → `bindex` (CLAUDE.md → *Applying migrations*; the migration approval rule still decides whether you may apply it without asking).
   - Then run the printed `git reset --hard <before> && WF_MIGRATIONS_APPLIED=1 scripts/wf/lane-land.sh <name>` (nothing was pushed, so the reset is free and the re-run retires the lane), or push with the printed command (the lane then stays un-retired).
   - `WF_MIGRATIONS_APPLIED=1` confirms the migration **is applied**. It is never an override.

   **Exit 8 — `origin` refused the push.** Usually another machine landed into `origin/dev` first (non-fast-forward); auth or a hook are the other causes, and the script prints git's own message. The lane is merged into **local** `dev` only and is not on the dev URL. Run the printed fix line (`git -C <repo> merge --no-edit origin/dev && git -C <repo> push origin dev`), then the deploy watch. Until 23.09.2026 this printed "offline?" and exited 0, so the deploy watch measured the other machine's commit. A truly unreachable remote is still a warning with exit 0 — local `dev` is correct, push later.

3. **If a sibling lane is reported as needing a manual rebase**, that lane conflicts with what just landed. Say which lane and which files; offer to rebase it now. Do not leave it silently stale.

4. **Verify it is actually visible** *(ares only)*. Turbopack serves stale compiled output and cached RSC segments persist across restarts, so "it merged" is not "it renders". If the dev server is up, curl a string that only the new code produces:
   ```bash
   curl -s http://localhost:3000/<changed-route> | grep -c '<signature from the new code>'
   ```
   If it does not appear, `rm -rf .next/dev` and let it recompile before claiming the change is live.

5. **🔴 Confirm the Vercel deploy actually built. A land is not finished until it is green.** *(ares only — the script skips it elsewhere.)*
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-watch.sh" dev
   ```
   **Why this step is not optional:** the land gate runs `tsc --noEmit`, `pnpm lint:admin` and the corner-radius guard (`__tests__/radius-scale-guard.spec.ts`, since 25.09.2026) — it never runs `pnpm build`. Anything that only breaks on the *builder*, above all its memory ceiling, sails through the gate and shows up solely as a red deploy. On 11.08.2026 nobody checked and `dev` sat red for **18 hours across nine consecutive failures**, every one of them landed on top of the last.

   The script waits for a terminal state, prints the duration, cancels nothing by default, and on failure tells you which shape it is. Pass `--cancel-superseded` to also kill queued builds whose sha is an ancestor of a newer queued one.

   **It resolves the build by COMMIT SHA** (tip of `origin/dev` by default, or `--sha=<sha>`), and **exit 3 means no build exists for that commit** — the push never reached Vercel, which is what a GitHub outage or a dropped webhook looks like. Do not treat that as green and do not go looking for the newest deployment on the branch instead: that is precisely the false green this replaced on 17.08.2026, when it reported a 2 h 26 min old production build as the verification of a fresh ship. On exit 3 the script prints a ready-to-paste API call that both probes the Vercel↔GitHub integration and retriggers the build.

   **Triage by DURATION — it is the fastest signal, and each shape has a different fix:**

   | Duration | Meaning | What to do |
   |---|---|---|
   | 🟢 3–7 min | healthy | nothing |
   | 🔴 **~46 min** | the 45-min **build timeout**; log stops dead at `Creating an optimized production build` | builder out of memory, webpack thrashing. **Not a code bug and retrying never helps** — pull a memory lever |
   | 🔴 3–4 min | OOM kill — `routes-manifest.json couldn't be found` + an `Out of Memory` line in the build-system report | same cause, faster death |
   | 🔴 < 30 s | an early build step — `sync-scalar-assets`, `sync-plan-storage`, the install — **not** OOM (the build stopped running `lint:admin` on 17.09.2026; that gate now lives only in `lane-land.sh` / `sweep.sh` and the pre-push hook) | read the log; a redeploy fails identically |

   Memory levers in order: `NODE_OPTIONS` heap in `vercel.json` (**already at 4096 — do not lower further without redoing the budget in `next.config.ts:144-176`**) → `VERCEL_FORCE_NO_BUILD_CACHE=1` on the project → Enhanced Builds (billing, so the user's call).

   **One concurrent build slot.** A stuck build blocks every other session's deploy, so cancel it *first* — a redeploy just queues behind it. The CLI has **no `cancel` subcommand** as of 58.9.1 (`vercel rm` deletes instead); use the API:
   ```bash
   curl -X PATCH -H "Authorization: Bearer $TOK" \
     "https://api.vercel.com/v12/deployments/<dpl_id>/cancel?slug=nostressdigital"
   ```

   **To prove a risky build fix before it touches `dev`**, deploy the lane itself as a throwaway preview — copy `.vercel/` into the worktree, then `vercel deploy --scope nostressdigital --yes`. Verified 12.08.2026 that the CLI's default ignore does not upload `.env.local`.

## When lanes conflict — fast path

15.09.2026: a 2-day-stale pile of 16 lanes turned a 10-minute land into ~2 hours, all of it conflict resolution — the gates were never the slow part.

- **Resolve in a separate worktree branched from `dev`** — never mid-merge in the main checkout, where every other session's land waits until you finish.
- **Merge `dev` INTO the stale lane**, not the lane into `dev`. The lane owns the conflict; `dev` stays pushable throughout.
- **Split conflicted files across parallel resolvers on disjoint files** — one resolver per file set, never two on one file.
- **Land each ready unit with its own push** instead of waiting for all of them.
- **Checks for a conflict-resolution land:** full `tsc --noEmit` + `pnpm lint:admin` + the tests next to the conflicted files — not the full suite.
- **Colliding migration / LR ids:** renumber on the **lane** side with a dated note (e.g. `-- renumbered 0265→0268 on 15.09.2026, collided with feat/<other>`). The sweep prints `⚠ migration prefix …` / `⚠ … ### LR-… now appears more than once` after merging — warnings, not blockers.
- **A renamed migration already applied under its old name:** prove it with a read-only probe before re-applying — `SELECT to_regclass('public.<table>')` (or `information_schema.columns` for an added column). Non-null = applied; do not run it again.
- **Prevention:** land a lane when its task finishes, or sweep daily. Staleness is what makes lanes conflict.

6. **Report:** what landed, what re-based cleanly, what needs attention, the deploy result, and where to look on `localhost:3000`. Do not summarise the code.

7. **Announce the deploy on its own line** — the script prints it, repeat it in your reply so it is visible without reading tool output:

   ```
   🔧 **dev** — landed <name> → https://ares-git-dev-nostressdigital.vercel.app
   ```

   The URL is ares only; in other repos the line is `🔧 **dev** — landed <name> → pushed to origin/dev`.

   🔧 is the dev channel marker. Never let a deploy pass silently.

## In other repos

Through `~/.claude/wf` the land acts on the repo you are standing in. **What runs:** the WIP commit, the gate, the merge into `dev`, the push to `origin/dev`, the rebase of the other lanes, the retire. The gate is what that repo has — its `typecheck` script (else `tsc --noEmit` when it has a `tsconfig.json`, else none), `lint:admin` only if defined, run with its own package manager (pnpm / yarn / bun / npm from the lockfile); the migration refusal only if it has `lib/db/migrations/`. **What is skipped** (the script prints one line naming it): `pnpm install`, the `.next/dev` reset, the localhost sentence, the Vercel deploy watch and the ares dev URL. **A repo with no `origin/dev` branch refuses to land** and touches nothing — never a fallback to `main`.
