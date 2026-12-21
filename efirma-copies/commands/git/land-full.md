---
description: Land EVERY lane whose work is committed into dev in one sweep — the counterpart of the 💾 local-commit convention. Lanes with uncommitted edits are left alone.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

**Early start (29.10.2026).** In ares the `UserPromptExpansion` hook (`scripts/wf/early-start.sh`) may have started the script already, the moment the command was typed. If the context holds `wf early-start: <run-id>`, do not start the script again: run `scripts/wf/attach.sh <run-id>` with Bash `timeout: 600000` (again on exit 124), then continue from the step after the script call with its output. A script exiting 9 means another copy of it is running — attach to the run id it names.

Every session ends its task with a local commit on its own lane and stops there. That leaves the machine holding a pile of finished, committed, unlanded work. This folds all of it into `dev` at once, instead of paying a full land per task.

Landing puts work on `dev` only. `dev` is SSO-walled and never touches production, so **this needs no approval** — run it. Production is a separate, explicit step (`/git:ship`).

## When to sweep — MANUAL ONLY

Same rule as `/git:land`, and it is not relaxed by there being many lanes: **a sweep is never self-triggered.** It happens only when the user asks — `/git:land-full`, or "land everything" / "fold it all in" / "sweep the lanes".

| | |
|---|---|
| 🟢 **Sweep** | The user asked. |
| 🟡 **Wait** | Everything else. A session that just finished a task commits it (💾) and stops. |
| 🔴 **Never** | Do not sweep to unblock your own lane, to tidy up before a session ends, or because several lanes have piled up. |

**Lanes with uncommitted edits are skipped on purpose** — another session may be mid-edit, and committing someone else's half-written file is not this command's job. To capture those too, that is `/git:push-full`.

## Steps

1. **Sweep.**
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/sweep.sh" --land
   ```
   **One merge, one push, one build** (rewritten 02.09.2026 — it no longer loops over `lane-land.sh`, which cost a cold typecheck *and a Vercel build* per lane on a single build slot). It refuses a main checkout with tracked changes, or with an untracked file a gate reads — a `.ts`/`.tsx`/`.mts`/`.cts` in the tsc scope, anything under `components/admin/` (say so and point at `/git:push-full`). Other untracked files, such as `.teamwork/` run state, are counted and ignored (since 28.10.2026). It skips dirty and level-with-dev lanes, merges every remaining lane into `dev` **locally**, then gates the combined tip **once** with `tsc --noEmit` + `lint:admin` + the corner-radius guard (since 25.09.2026), pushes **once**, rebases the survivors once and retires what landed.

   **Stacked lanes land once.** A clean lane whose tip is already an ancestor of another lane the sweep will merge is not merged on its own — it prints `⚪ contained in <container> — lands with it`. If the container lands, the contained lane is retired with it (same live/dirty safety rules) and listed as `landed (via <container>)`. If the container conflicts or goes red, the contained lane stays **untouched** (not even rebased) and is named under the container's failure. 15.09.2026: 12 of 16 lanes sat inside one integration branch and each hit the same conflicts separately.

   **Collision warnings after the merges** (never block): `⚠ migration prefix NNNN is now used by more than one file` and `⚠ docs/legal-risk-register.md: ### LR-NNN now appears more than once` — only duplicates this sweep introduced, not ones already on `dev`. Renumber on the lane side (fast path in `/git:land`).

   A red combined gate does not sink the sweep: it rewinds to the pre-sweep tip and re-merges lane by lane with a gate each, so the red lane stays unlanded **and named** while every other lane still goes up in the single push.

2. **Exit 7 — the push carries NEW migration files.** Two checks, two cures:
   - **Early** (since 29.10.2026, before phase A): a committed migration in dev or in a lane the sweep will merge stops it with nothing merged, gated or pushed. Apply the migration(s), then re-run the printed `sweep.sh … --migrations-applied`. No reset is needed.
   - **Late** (before the one push): a migration in a file `--push` committed in phase A. `dev` is merged **locally only** — nothing pushed, rebased or retired. Apply the migrations (CLAUDE.md → *Applying migrations*), then run the printed `git reset --hard <base> && scripts/wf/sweep.sh … --migrations-applied` (env `WF_MIGRATIONS_APPLIED=1` works too). The reset is free because nothing was pushed, and the re-run finishes retire + rebase.

   Both list every `lib/db/migrations/*.sql` added in `origin/dev..dev` (rollbacks excluded). dev's Vercel deployment reads the **production** accounts DB, so an accounts migration pushed before it is applied breaks dev login (15.09.2026). `--dry-run` prints the same notice and changes nothing. The flag confirms the migrations **are applied** — never an override. (Exit 7 also still means `--ship` failed after a green sweep; the message says which.)

   **Exit 8 — `origin` refused the push** (another machine landed first, auth, or a hook — the sweep prints git's message). The swept lanes are merged into **local** `dev` only. Run the printed `git -C <repo> merge --no-edit origin/dev && git -C <repo> push origin dev`, then the deploy watch. A `--land` run used to exit 0 here with "offline?".

3. **Exit 3 — merge conflict left in the tree.** Rare now: a conflicting lane is aborted and named rather than stranding `dev` mid-merge. If it does happen, resolve it exactly as `/git:land` step 2 says — read both sides, **both sides survive**, never `-X ours` / `-X theirs`, a genuine design clash stops and asks. Then `git add` the files, `git commit --no-edit`, and **re-run the sweep**.

4. **Exit 2 — one or more lanes did not land.** Everything else *did*. Name each lane and its failure kind: gate red (`/tmp/wf-sweep-tsc.log`, `/tmp/wf-sweep-lint.log`), merge conflict (aborted, nothing left in the tree), or contained in a container that did not land. Do not re-run the sweep for a red lane until it is fixed — it will fail identically.

   **When lanes conflict — fast path** (full list in `/git:land`): resolve in a separate worktree branched from `dev`, never mid-merge in the main checkout · merge `dev` INTO the stale lane, not the lane into `dev` · split conflicted files across parallel resolvers on disjoint files · land each ready unit with its own push instead of waiting for all · checks for a conflict-resolution land are full `tsc` + `pnpm lint:admin` + tests next to the conflicted files, not the full suite · renumber colliding migration/LR ids on the lane side with a dated note · prove a renamed migration is already applied with a read-only `to_regclass` probe.

   **Prevention:** land lanes when their task finishes, or sweep daily — a 2-day-stale lane turned a 10-minute land into 2 hours on 15.09.2026.

5. **Sibling lanes needing a manual rebase.** The sweep prints them under `⚔ needs manual rebase`. Say which lane and offer to rebase it now; do not leave one silently stale.

6. **🔴 Confirm the deploy. A land is not finished until it is green.** *(ares only — the script skips it elsewhere.)*
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-watch.sh" dev
   ```
   The gate never runs `pnpm build`, so a builder-only failure (above all its memory ceiling) shows up solely as a red deploy. Full triage — the duration table, the one concurrent build slot, the memory levers — is in `/git:land` step 5; follow it there rather than repeating it. A sweep now pushes **once**, so there is exactly one sha to watch and no superseded builds to cancel.

7. **Report**, in this shape:
   - the clean-state table the script printed, **verbatim** — it is the evidence, do not paraphrase it;
   - the 🔧 dev line on its own, repeated so it is visible without reading tool output:
     ```
     🔧 **dev** — landed <N> lanes → https://ares-git-dev-nostressdigital.vercel.app
     ```
   - which lanes were skipped and why (uncommitted / nothing new / gate red / contained in another lane) — a skipped lane the user does not know about is the failure mode here;
   - and what localhost is showing, measured, never guessed *(ares only)*:
     ```bash
     WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
     source "$WF/common.sh" && localhost_sentence
     ```

   Do not summarise the code that landed.

## In other repos

Through `~/.claude/wf` the sweep acts on the repo you are standing in: same one merge per lane, one gate, one push to `origin/dev`, same retire and clean-state table. The gate is what that repo has (its `typecheck` script, else `tsc --noEmit` with a `tsconfig.json`, `lint:admin` only if defined); migration and legal-register collision checks run only where `lib/db/migrations/` / `docs/legal-risk-register.md` exist. Skipped, named in one line: `pnpm install`, the `.next/dev` reset, the localhost sentence, the Vercel deploy watch, the ares dev URL — the 🔧 line reads `🔧 **dev** — landed <N> lane(s) → pushed to origin/dev`. **A repo with no `origin/dev` branch refuses** and touches nothing — never a fallback to `main`.
