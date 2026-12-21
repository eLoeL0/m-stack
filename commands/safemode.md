---
description: Process-safety audit before executing a task (mirrors Cursor's !safemode)
---

Before executing the task described in `$ARGUMENTS` (everything after `/safemode`), run the audit defined in `.cursor/rules/safemode.mdc`. Read that file first for the full pipeline.

Audit pipeline:

1. **Discover running processes** — list terminal files, read their headers, identify ones without `last_exit_code` (still running)
2. **Classify each active process** — terminal ID, PID, command, type (dev-server / build / db-migration / import-script / sync-script / test / watcher / other), state, writes-to (DB tables, filesystem, git refs, ports), duration
3. **Analyse the requested task** — what files/DB tables/git refs/ports/scripts will it touch
4. **Conflict detection** — DB↔DB, build↔build, git↔git, port↔port, file↔file, chain dependencies
5. **Chain analysis** — if A → B → task forms a chain, the whole chain is a blocker
6. **Verdict** — print one of:
   - **✅ SAFE** — print active processes count and proceed with the task
   - **🛑 BLOCKED** — print blocking processes, conflict descriptions, dependency chain, recommendation to wait; do NOT execute
   - **⚠️ RISKY** — print low-risk conflicts and proceed with caution

Rules:
- The audit completes before any task execution
- Dev servers in `idle-healthy` state are not blockers unless the task restarts them
- Never kill processes as part of the audit — only observe
- Keep audit output concise (max 10–15 lines unless chains are complex)
