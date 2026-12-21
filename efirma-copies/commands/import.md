---
description: Run or continue a data import — "with proxies" routes through the adaptive proxy system (lib/net); bare "import" asks proxies-or-direct first.
---

Run or continue a **data import** for this project. Source of truth for what can be
imported is `docs/import-todo.md` (the `/import-to-do` ledger). Proxy plumbing +
per-target profiles live in `lib/net` (`docs/proxy-import-system.md`).

`$ARGUMENTS` is the user's phrasing — interpret intent:

## Mode selection (the trigger rule)

- **If the user said "with proxies"** (e.g. `import with proxies`, `import IMP-013 with proxies`):
  → use the **proxy path** (`--proxy`) directly. **Do NOT ask** which mode.
- **If the user said just "import"** (no proxy mention):
  → **ASK first**, in one short question: **"With proxies or direct?"** Give a one-line
  recommendation from the target's `proxyHelpful` flag, then wait for the answer before running:
  - per-IP sources (ARES, notar.sk, FinStat) → recommend **proxies**
  - globally-throttled (RPO V1) or un-throttled (RÚZ/registeruz.sk) → recommend **direct**
- A code `import` statement is not this command — ignore that sense.

## Which import

1. If `$ARGUMENTS` names an `IMP-NNN` or a clear target, use it. Otherwise read `docs/import-todo.md`
   and propose the most relevant 🔴/🟡 entry (default: the one the user is discussing, else the
   longest/most-actionable), confirming in one line which you'll run.
2. Quote both ETAs from the ledger: the single-IP **ETA** and the **Proxy-ETA (N workers)**.

## Running

- **Proxy mode:** invoke the entry's script with `--proxy` (+ `--max-concurrency=N`). Start conservative
  and follow the **ramp protocol** (10 → 25 → 50 workers, watching the limiter's circuit trips) before a
  large run. The adaptive limiter (AIMD + circuit breaker) handles back-off automatically.
- **Direct mode:** the entry's existing direct command.
- **Long-run gate (always):** a small smoke / dry-run (e.g. `--limit=N`, no `--commit`) runs immediately.
  A **multi-hour full run needs an explicit user "go"** — present the smoke result + ETA and wait.
- **Checkpoint + verify:** report a per-tier funnel + factuality spot-check per the project import rules;
  update `docs/import-todo.md` (Checkpoint + Updated) as you progress.

Never `git push` unless asked. Editing the ledger locally is always fine.
