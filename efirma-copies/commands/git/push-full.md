---
description: Capture everything on this machine and put it in front of real users: commit all uncommitted work in the main checkout and every lane, merge every lane into dev locally, gate once, push once, then promote dev to production.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

**Early start (29.10.2026).** In ares the `UserPromptExpansion` hook (`scripts/wf/early-start.sh`) may have started the script already, the moment the command was typed. If the context holds `wf early-start: <run-id>`, do not start the script again: run `scripts/wf/attach.sh <run-id>` with Bash `timeout: 600000` (again on exit 124), then continue from the step after the script call with its output. A script exiting 9 means another copy of it is running — attach to the run id it names.

## Presets (do not prompt)
- **Author**: `Martin Hatlas <martin.hatlas@gmail.com>`
- **Remote**: `origin` · **Target**: `dev`, then `main`

This is the "clean slate" command. `/git:land-full` sweeps only what is already committed and stops at `dev`; this one **also commits the uncommitted work sitting in other sessions' lanes**, and in the main checkout, and **then promotes `dev` to production**. Say that plainly when you report — it is exactly what the user asked for, but it means another session's half-finished edits are now committed on that session's own branch, merged into `dev`, and live on `efirma.sk` (in ares; elsewhere on that repo's `main`).

Invoking `/git:push-full` **is** the approval for both halves. Do not ask twice.

## One merge, one push, one build

`sweep.sh` does **not** loop over `lane-land.sh` any more (rewritten 02.09.2026 — that loop cost one cold typecheck *and one Vercel build* per lane, on a single build slot, plus O(N²) rebases). The phases are:

| Phase | What |
|---|---|
| A | commit the main checkout + every dirty lane **a session is not actively editing**, then merge every lane into `dev` **locally** — no gate, no push |
| B | run `tsc --noEmit` + `lint:admin` + the corner-radius guard **once**, on the combined tip |
| C | **one** `git push origin dev` → **one** Vercel build |
| D | rebase the survivors once, retire the landed worktrees |
| E | prove the machine is clean |
| F | `--ship`: fast-forward `main` to the same sha through `ship.sh` — its build gate reuses the green Vercel build phase C produced (matched by sha), so a normal push-full never runs `pnpm build` on this machine; it does only when that build is missing or red (see `/git:ship` step 3) |

A red combined gate does not sink the sweep: phase B rewinds to the pre-sweep tip and re-merges lane by lane with a gate each, so the red lane stays unlanded **and named** while every other lane still goes up in the single push.

### What reaches dev is the machine as it stood when you ran the command

Not because of any snapshot machinery, but because of the ordering: phase A enumerates and merges in **one pass**, and the gate and the push both come afterwards. A session that commits while the gate is running cannot reach this push — its work stays on its branch and the summary names it under *took NEW commits mid-sweep*.

A snapshot-sha merge was built for this on 02.09.2026 and removed the same hour: it guards a sub-second window (ref read seconds after sha recorded) and it cost a real bug — `--push` commits a lane's files and then merged the *pre-commit* sha, capturing nothing. The snapshot survives only where the window is genuinely minutes: the clean-state verification.

### It runs while other sessions are working

Five sessions share this machine, so lanes appear, move and get retired *during* a sweep. All of it is reported, none of it fails the run:

- **a worktree touched in the last 10 minutes is left alone** — committing a file somebody is halfway through writing produces a commit that does not typecheck and gets a lane blamed whose owner never asked to land. `--include-live` overrides; `WF_LIVE_WINDOW_MIN` changes the window (`0` disables the guard);
- **a lane that takes a new commit, or is created, after phase A** is named and ignored — it is not this run's business;
- **a branch another session retires mid-sweep** is reported as gone, not misdiagnosed as a merge conflict;
- **a worktree a session is in is never retired**, even once its work is safely on `dev`;
- **`--except <lane>` keeps a named lane out entirely** (repeatable) — for when the session that owns it says it is not ready, which no gate can express.

**Only two things block production:** the machine state could not be proved clean, or the push failed. A lane left behind — red gate, conflict, live session — does **not** stop the ship: what is on `dev` passed the gate, and holding 56 finished commits behind one unrelated conflict is the failure this rule exists to kill.

## Steps

1. **Sweep and ship.**
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/sweep.sh" --push --ship
   ```
   Drop `--ship` only if the user explicitly said "dev only".

2. **Exit 2 — one or more lanes did not land.** Everything else *did*, is on `dev`, **and has already been shipped** — exit 2 does not block `--ship`. Name the lanes and which kind of failure each was: gate red (`/tmp/wf-sweep-tsc.log`, `/tmp/wf-sweep-lint.log`) or merge conflict (aborted, nothing left in the tree). They are the only work not swept.

3. **Exit 3 — merge conflict left in the tree.** Rare now: phase A aborts a conflicting lane rather than stranding `dev` mid-merge. If it does happen, resolve per `/git:land` step 2 — read both sides, **both sides survive**, never `-X ours` / `-X theirs` — then `git add` + `git commit --no-edit` and re-run.

4. **Exit 5 — the clean-state verification failed.** The work landed but the machine is not provably clean. **Do not say done.** Print the table and name the failing row: a lane still dirty (a file the banned-path filter left behind, or one written *after* the sweep read it), or `origin/dev != dev` (the push failed — offline, or the remote moved). Lanes deliberately left behind are **not** failures and are reported as such.

5. **Exit 6 — the sweep landed, production did not move.** `dev` is correct and pushed; `ship.sh` refused or one of its gates failed. Name the gate. Production is unchanged, which is the safe outcome — do not retry blindly.

6. **🔴 Confirm both deploys.** *(ares only — the script skips it elsewhere.)*
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-watch.sh" dev
   "$WF/deploy-watch.sh" main --sha=<sha ship.sh printed>
   ```
   The gates never run `pnpm build` for `dev`, so a builder-only failure appears solely as a red deploy. Triage per `/git:land` step 5 — the duration table, the single build slot, the memory levers. `exit 3` means Vercel never started a build for that commit.

7. **Report**, in this shape:
   - the clean-state table the script printed, **verbatim** — it is the proof, do not paraphrase it;
   - both channel lines, each on its own line (URLs are ares only; elsewhere `→ pushed to origin/dev` / `→ pushed to origin/main`):
     ```
     🔧 **dev** — swept <N> lanes → https://ares-git-dev-nostressdigital.vercel.app
     👤 **prod** — shipped <N> commits → https://www.efirma.sk
     ```
   - which lanes' uncommitted work you committed on their behalf, and any path the banned filter left unstaged;
   - what localhost is showing, measured, never guessed *(ares only)*:
     ```bash
     WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
     source "$WF/common.sh" && localhost_sentence
     ```

## Hard rules
- Never `git push origin main` by hand — only `scripts/wf/ship.sh`, which `--ship` calls.
- Never force-push.
- A merge is non-destructive: **both sides survive**. `-X ours` / `-X theirs` are banned.
- A red gate is not a reason to `SKIP_GATE=1` past it. Fix it or report it.

## In other repos

Through `~/.claude/wf` it sweeps the repo you are standing in, then ships it: the same phases A–E against that repo's `dev`, gated with what it has (its `typecheck` script, else `tsc --noEmit` with a `tsconfig.json`; `lint:admin` only if defined), then phase F gates the `dev` tip in a clean throwaway worktree and fast-forwards its `main`. Skipped, named in one line each: the Vercel build proof, deploy watch and prune, the test-suite baseline, the smoke test, the localhost sentence, the ares/efirma URLs. **A repo with no `origin/dev` branch refuses** and touches nothing — never a fallback to landing into `main`.
