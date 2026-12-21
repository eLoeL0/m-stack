---
description: Start a new parallel task in its own isolated lane (worktree + branch off dev), optionally handing it straight to a coder agent.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

`$ARGUMENTS` = `<name> — <what to build>`. If no name is given, derive a short kebab-case one from the task. If nothing is given at all, ask for the task in one line and stop.

## The model you are working inside

| Branch | Role |
|---|---|
| `main` | production. Vercel prod + the box nightly cron. Never checked out, never pushed to directly. |
| `dev` | integration. The main checkout sits here permanently. `localhost:3000` and the SSO-walled Vercel dev URL both show this. |
| `feat/<name>` | one parallel task, in a worktree under `.claude/worktrees/lane-<name>/`. |

Lanes are cheap: they share the main checkout's `node_modules` by symlink and never run their own dev server or build. Only `dev` builds.

## Steps

1. **Open the lane and name this session — once.**
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/lane-new.sh" <name> <your-session-id>
   ```
   It prints the worktree path. The branch starts from current `dev`, so the lane already contains everything landed so far.

   `<your-session-id>` is the UUID in your own scratchpad path (`…/<project-slug>/<UUID>/scratchpad`, where the slug is the checkout path with every non-alphanumeric character turned into `-`). On an **unnamed** session it sets the name to `lane: <name>` by appending the same `custom-title` record `/rename` writes — the model cannot invoke `/rename` itself, and without it `/resume` is an unreadable pile of identical entries once several lanes are open. Never guess the id from "newest transcript": with parallel sessions that names somebody else's.

   **A session is named once and then never again.** If it already carries a name — from an earlier lane, or one the user typed with `/rename` — `lane-new.sh` leaves it alone and says so. Do not rename a session yourself by any other route: not on a second lane, not on landing, not at the end of a session. The name the user is navigating by must stay put.

2. **Check the lane does not collide.** Look at the other live lanes (`"$WF/status.sh"`, with the `WF=` line above). If this task would edit the same files as a lane already in flight, say so in one line and propose either (a) waiting for that lane to land, or (b) a narrower scope. Overlapping lanes are the only real source of conflicts — spending ten seconds here saves the merge.

3. **Do the work in the worktree, not the main checkout.** Every edit goes under `.claude/worktrees/lane-<name>/`. The main checkout is `dev` and must stay clean — a stray edit there ends up in the next ship.
   - For anything non-trivial, hand it to a coder subagent with `isolation` unset (the worktree already isolates it) and a brief scoped to that folder. Tier the model to the difficulty per the global rules.
   - Commit inside the lane as you go, Slovak `feat:`/`fix:` messages, author `Martin Hatlas <martin.hatlas@gmail.com>`.

4. **Do not push the lane, do not touch `dev` or `main`.** Landing is `/git:land`.

5. **Seeing it on localhost** *(ares only — the script skips it elsewhere)*. `localhost:3000` serves `dev`, so this lane is invisible there until landed. If the user wants to watch it live alongside the other lanes:
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/preview-watch.sh" &                 # syncs every lane's changed files into _preview
   cd .claude/worktrees/_preview && pnpm dev
   ```
   Copy-based, never a merge or a commit — the lane's history stays exactly what was written here.

6. **Report** in house style: lane name, branch, path, what it will change, and the one-liner to land it. Keep it to a few lines.

## In other repos

The same steps work in any git repo through `~/.claude/wf`: the lane opens under that repo's `.claude/worktrees/lane-<name>/` (add `.claude/worktrees/` to its `.gitignore`), on branch `feat/<name>` off its `dev`, and shares its `node_modules` only if it has one. The localhost preview is ares-only and is skipped. **A repo with no `origin/dev` branch refuses to open a lane** — a lane there has nowhere to land, and the scripts never fall back to `main`. Say so and offer the one-line fix the script prints (create `dev` from `main`).
