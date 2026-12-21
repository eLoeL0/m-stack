---
description: Use when the user wants the maximum SAFE work on this machine in production now — /git:surgical-push, "ask every session what is safe and ship it", "push everything that is ready to prod" — and /git:push-full is too blunt because it commits other sessions' half-finished edits.
---

**Where the scripts are.** Every Bash call is a fresh shell, so every snippet starts with the same line:

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

## What it is

`/git:push-full` commits every dirty lane that nobody touched for 10 minutes. That window is its only protection. This command **asks the owner of each lane** for the newest commit that is safe, takes each live lane **only up to that commit**, adds all **committed** work of inactive lanes, and ships the lot with what is already on `dev`. It never commits a file for another session.

The user who types it **approves both the `dev` push and the production ship**. Do not ask again. Do not show a commit list and wait for review.

**Speed is a requirement.** Every independent call goes in ONE parallel block. Nothing waits on a poll. Repairs start inside the reply window, not after it.

| Phase | Budget |
|---|---|
| Survey + message every session | < 1 min, one parallel block each |
| Reply window | 5 min — closes early when every peer answered |
| Conflict repairs | start inside the window · cap: 10 min after the window closes |
| Sweep (merge, one gate, one push) + ship | the scripts' own time — Vercel builds dominate |

**Tools.** `SendMessage` and `ListAgents` can be deferred. If a call fails for that reason, load them first: `ToolSearch` → `select:SendMessage,ListAgents`.

## How a live lane is cut

`sweep.sh` merges branch **tips**. `surgical-push.sh` makes a branch `feat/cut-<lane>-<sha7>` at the claimed sha and passes `--except <lane>` for the original. The sweep merges the cut branch, then deletes it. The original lane, its worktree, its dirty files and every commit after the sha stay exactly as they were. The script also cuts an **inactive dirty** lane at its tip, so its committed part ships and its uncommitted files stay. A held lane keeps its cut branches out too. `--plan` prints the classification table and changes nothing except `feat/cut-*` refs.

## Steps

1. **Survey — one parallel block.**
   - `date '+%H:%M'`. `<DEADLINE>` = this time + 5 min. Never guess a time.
   - `ListAgents`. Its first line names THIS session (`<BOSS>`). Every peer gets the message, sessions of other repos included: they answer `SKIP`.
   - `"$WF/surgical-push.sh" --plan` — no claims yet. It shows inactive lanes, `SURGICAL_CONFLICT`, `SURGICAL_MIGRATIONS`.
   - `git -C <repo> status --porcelain -uno` — tracked dirt in the main checkout blocks `--land`. Name the files in the message (item 5).

   If THIS session owns a lane, commit its finished work now and claim it like any peer.

2. **Message every peer — one parallel block**, `SendMessage` with `notify_when_idle: true`, the **ask** text below **verbatim** with the placeholders filled. In the same block, arm the deadline: ONE background shell `sleep 300`. That is the only timer. Never poll `ListAgents`. If the window closes early, ignore the timer when it fires.

3. **Work while you wait.** Do not idle.
   - **Conflicts**: a repair always works on a cut branch, never in a lane worktree. If a ref in `SURGICAL_CONFLICT` is an inactive lane (not a `feat/cut-*`), record `--claim <lane>=<its tip sha>` and run `--plan` again, so it gets a cut branch. Then dispatch one repair agent per conflicting cut branch (brief below), all in one parallel block, `Agent({model: "opus", effort: "high"})`. Max 3 in flight: a fourth conflict waits for a free slot, still inside the cap.
   - **Migrations**: for every file in `SURGICAL_MIGRATIONS`, assess it with the CLAUDE.md migration approval rule and apply it now if it is safe (registry → `bindex`, accounts → `bindex_accounts` and `bindex_accounts_dev`). Then pass `--migrations-applied`. If you are not ≥ 99 % sure, `--hold` that lane and name it under 🟣. The rule allows only additive migrations, so a migration whose lane is later left behind does no harm. Name it in the report.
   - **After each READY**, expand the sha with `git rev-parse`, then run `--plan` again with every claim so far. A new conflict gets a repair agent at once. Pass every claim on every later run, or the script calls a repaired cut `stale cut`.

4. **Handle each reply when it arrives.** A reply is a `<cross-session-message from="…">`. One message can carry several lines, one for each lane.

   | Reply line | Action |
   |---|---|
   | `SURGICAL READY lane=… sha=…` | record `--claim <lane>=<full sha>` |
   | first `SURGICAL NONE` from a session | send the **pushback** text once |
   | second `SURGICAL NONE` | record `--hold <lane>` |
   | `SURGICAL SKIP` / `SURGICAL MAIN sha=…` | nothing to record (MAIN commits are already on `dev`) |
   | idle notice and no reply | send the **nudge** text once |
   | anything else | send the nudge once, then treat as silent |

   A peer has answered when it sent READY, SKIP or its final NONE. The window closes at `<DEADLINE>` or when every peer answered, whichever comes first. A silent session needs no action: the script holds every unclaimed lane touched in the last 10 minutes as `silent live`.

5. **Wait for the repair agents** until 10 min after the window closed. Stop an agent that misses the cap, remove its `repair-<lane>` worktree yourself (`git -C <repo> worktree remove --force <path>`), and `--hold` its lane. Read each return against its brief: `merge-tree` exit 0 and the worktree removed, or the lane is held.

6. **Go — one background shell**, then wait on it (no polling):
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/surgical-push.sh" --go --ship [--migrations-applied] --claim <lane>=<sha> … --hold <lane> … > /tmp/wf-surgical.log 2>&1
   ```
   Read `$?` and the log. The exit codes are the sweep's:

   | Exit | Meaning | Do |
   |---|---|---|
   | 0 | landed and shipped | step 8 |
   | 2 | lanes left behind (gate red or conflict, named) — the rest is on `dev` and shipped | step 7 |
   | 3 | conflict left in the tree | `/git:land` step 2, then step 6 again |
   | 5 | clean-state check failed | `/git:push-full` step 4 — do not say done |
   | 6 | `dev` pushed, production did not move | name the ship gate, fix it, then `/git:ship` |
   | 7 | new migrations, not applied — nothing was pushed | apply them (step 3 rule), run the printed `git reset --hard <base>`, then step 6 with `--migrations-applied`. This is not the follow-up round. |
   | 8 | origin refused the push | run the printed merge + push line, then `/git:ship` |

7. **One follow-up round, only for exit 2.** It costs one more `dev` build and one more production build. For each lane left behind:
   - a live session owns it → send the **fix** text. Its new READY replaces that lane's claim. The fix deadline is 10 min.
   - an inactive lane → claim it at its tip and give its cut branch a repair agent.

   Then run step 6 once more with every claim (landed claims show `already on dev`). Never a third round. A lane that is still red stays behind and goes in the report.

8. **Confirm the deploys** (ares):
   ```bash
   WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
   "$WF/deploy-prune.sh" dev && "$WF/deploy-watch.sh" dev
   "$WF/deploy-watch.sh" main --sha=<sha ship.sh printed> && "$WF/smoke.sh"
   ```
   Triage a red or missing build with `/git:land` step 5. Exit 3 = Vercel never built that sha.

9. **Tell every session that sent READY or NONE — one parallel block**, the **shipped** or **not shipped** text. A SKIP session gets nothing.

10. **Report**, in this shape:
    - one table: session · lane · claimed sha · result (🟢 shipped / ⚪ held — why / 🔴 left behind — why);
    - inactive lanes that shipped **with no owner sign-off**, and dirty inactive lanes cut at their tip;
    - migrations applied, and whether their lane shipped;
    - the clean-state table the sweep printed, **verbatim**;
    - both channel lines, each on its own line:
      ```
      🔧 **dev** — <N> lanes (<M> cut by session) → https://ares-git-dev-nostressdigital.vercel.app
      👤 **prod** — shipped <N> commits → https://www.efirma.sk
      ```
    - what localhost shows: `source "$WF/common.sh" && localhost_sentence`.

## Message texts (send verbatim)

**Ask** (step 2):
```
🔴 PRODUCTION PUSH — reply by <DEADLINE> with the newest commit on your lane that is safe to ship.

From <BOSS> (/git:surgical-push). The user wants the MAXIMUM safe work on this machine in production now. Do this before you continue your task:

1. Commit every finished piece of your work now, on your own lane, even if your task is not finished. Stage only finished files (git add <file>). Leave half-written files uncommitted. One finished fix, test, doc or helper is enough for a commit.
2. Safe means: up to that commit, your lane compiles and breaks no page, API or job. Do not run tsc or the test suite for this. I run one combined gate for all lanes.
3. Do not land, push, rebase, reset or stash. The stash is shared by all worktrees.
4. Reply with SendMessage to "<BOSS>", one line for each lane you own, all lines in one message:
   SURGICAL READY lane=<name> sha=<full sha>
   SURGICAL NONE lane=<name> reason=<one line>
   SURGICAL SKIP reason=<one line>    (you work outside <repo>, or you own no lane)
   Add migration=<file> to a READY line if the commit adds a DB migration.
5. Tracked files are uncommitted in the main checkout (<repo>, branch dev): <files or "none">. If they are yours, commit the finished ones on dev now and send: SURGICAL MAIN sha=<sha>. The push cannot run while they are dirty.

NONE is almost always wrong. Before you send it, look again for one finished piece that you can commit alone.

I take your lane only up to your sha, through a copy branch. Your worktree, your branch and every commit after your sha stay as they are. Then continue your task.
```

**Pushback** (first NONE):
```
NONE is not accepted on the first ask — the production push closes at <DEADLINE>.
Read your `git log dev..HEAD` and `git status`. Commit any finished file, test or doc on its own, then reply: SURGICAL READY lane=<name> sha=<sha>. If nothing at all is finished, send SURGICAL NONE again with the reason, and I accept it.
```

**Nudge** (idle, no reply):
```
Reply needed now, one line to "<BOSS>": SURGICAL READY lane=<name> sha=<sha> · SURGICAL NONE lane=<name> reason=… · SURGICAL SKIP reason=…. The window closes at <DEADLINE>.
```

**Fix** (step 7):
```
🔴 Your lane <name> did not ship: <gate red | merge conflict> at sha <sha7>. Log: /tmp/wf-surgical.log, /tmp/wf-sweep-tsc.log, /tmp/wf-sweep-lint.log.
Fix it on your lane now. You may run tsc on your lane for this fix. Commit the fix, then reply to "<BOSS>" by <FIX DEADLINE>: SURGICAL READY lane=<name> sha=<new full sha>, or SURGICAL NONE lane=<name> reason=<one line>. There is one more push, no third.
```

**Shipped** (step 9):
```
SURGICAL DONE — lane <name> is in production up to <sha7> (main @ <sha7>). Your branch and worktree did not change. Commits after your sha go with the next push.
```

**Not shipped** (step 9):
```
SURGICAL DONE — lane <name> did NOT ship: <reason>. Your branch and worktree did not change.
```

## Repair agent brief (step 3 and step 7)

```
Work only inside <repo>.
Use absolute paths for every read. Never `cd` then read a relative path.
Use localhost:3000 if it serves the need. Do not start another dev server unless it is strictly necessary, and kill it when done.
Paste the REAL gate output. Never claim a pass that you did not see.

Intent: make <cut branch> merge cleanly into dev, with both sides kept. Done = `git -C <repo> merge-tree --write-tree dev <cut branch> >/dev/null; echo $?` prints 0, and the worktree you used is removed. Do not use `--quiet`: in git 2.55 it exits 0 on some merges that conflict.
1. git -C <repo> worktree add <repo>/.claude/worktrees/repair-<lane> <cut branch>. Never edit feat/<lane> or its worktree.
2. In that worktree: git merge --no-ff dev. Resolve every conflict so that both sides survive. Never -X ours or -X theirs. If the two sides are a real design clash, stop and report it.
3. Run the tests next to each conflicted file and eslint on the conflicted files. Do NOT run full tsc: the boss runs one combined gate, and three parallel tsc runs exhaust memory.
4. Commit the merge as Martin Hatlas <martin.hatlas@gmail.com>, message in Slovak: "merge(<lane>): zlúčenie dev do vetvy pred surgical-push".
5. git -C <repo> worktree remove <repo>/.claude/worktrees/repair-<lane>. The sweep holds a cut branch that a worktree has checked out.
Make the smallest change that fully delivers this. Edit only the conflicted files. Do not push, land or touch any other branch.
Report: each file, how you resolved it, and the merge-tree exit code.
```

## Hard rules

- Never `sweep.sh --push` or `--include-live` here. They commit other sessions' files.
- Never edit, rebase, reset or retire a claimed lane. Only its cut branch moves.
- Never `git stash` — it is shared by every worktree.
- Production moves only through `ship.sh` (`--go --ship` calls it). Never push `main` by hand. Never force-push.
- A merge keeps both sides. `-X ours` / `-X theirs` are banned.
- A red gate is never skipped with `SKIP_GATE=1`.

## Red flags

| Thought | Reality |
|---|---|
| "Pushing sessions to commit is rude, I keep it to the deadline" | The user asked for pushy. Send the ask, the pushback and the nudge verbatim. |
| "Each session should run tsc before it answers" | That costs minutes per session. One combined gate runs for all lanes. |
| "I check for replies every minute" | Replies and idle notices arrive by themselves. One deadline timer. |
| "This lane has unfinished work after its safe commit, I `--except` it" | Cut it at the claimed sha. That is the point of the command. |
| "This inactive lane is dirty, the sweep skips it" | The script cuts it at its tip. Its committed work ships. |
| "Let me show the commit list and wait for an OK" | Typing the command is the approval for dev and production. |
| "A repair is slow, I start the sweep and let it finish" | A held lane waits for the next push. Never sweep a branch that an agent is editing. |
