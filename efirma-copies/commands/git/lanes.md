---
description: Show every parallel lane, what is staged on dev, what production has, and whether localhost is live.
---

**Where the scripts are.** These commands are installed user-wide and work in any repo. Every Bash call is a fresh shell, so every snippet starts with the same line: it takes the repo's own `scripts/wf` when it has one (ares), else the user-wide `~/.claude/wf`, which acts on the repo you are standing in.

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
```

Run it and read it back plainly:

```bash
WF="$(git rev-parse --show-toplevel)/scripts/wf"; [ -f "$WF/common.sh" ] || WF="$HOME/.claude/wf"
"$WF/status.sh"
```

Then add, in at most a few lines:

- 🔴 any lane with **uncommitted** work (it is one `rm -rf` from being lost)
- 🟠 any lane more than ~20 commits behind `dev` (it has drifted; rebase or drop it)
- 🟡 anything staged on `dev` but not shipped, with the one-liner to ship it
- 🔵 whether `localhost:3000` is serving `dev` *(ares only — the script skips it elsewhere)*

Do not restate the raw output — the user can already see it. Say only what needs a decision.

## In other repos

Through `~/.claude/wf` it reports the repo you are standing in: its `origin/main`, its `dev`, its own lanes. The localhost check is ares-only and is replaced by one line saying it was skipped.
