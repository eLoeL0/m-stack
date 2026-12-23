#!/usr/bin/env python3
"""PreToolUse hook: type-checks that agents start take turns.

One `tsc` of the ares repo needs 12 to 16 GB. On 23.12.2026 three at once
crashed this 48 GB Mac. This hook puts typecheck-turns.sh in front of a command
that looks like a type-check. That file holds the queue and makes the exact
decision, so a false match here is harmless.

The hook never sets `permissionDecision`, so it never approves a command.
"""

import json
import os
import re
import sys

TURNS = os.path.expanduser("~") + "/.claude/hooks/typecheck-turns.sh"

# A type-check word with no watch flag after it in the same call. A watch never
# ends, so it must not hold the lock. `pnpm -w typecheck` is not a watch.
TYPECHECK = re.compile(r"\b(?:tsc|typecheck)\b(?![^|;&\n]*\s(?:--watch|-w)\b)")

# The wait counts against the timeout of the tool, so the hook adds the wait.
DEFAULT_TIMEOUT_MS = 120_000
WAIT_MS = 300_000
MAX_TIMEOUT_MS = 600_000


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return  # Never break a tool call over a parse failure.

    if data.get("tool_name") != "Bash":
        return

    tool_input = data.get("tool_input") or {}
    command = tool_input.get("command") or ""
    if not TYPECHECK.search(command) or TURNS in command:
        return
    if not os.path.exists(TURNS):
        return  # A missing file must not break the command.

    # `updatedInput` replaces the whole input, so keep every other field.
    updated = {**tool_input, "command": f". {TURNS}\n{command}"}
    if tool_input.get("run_in_background") is not True:
        timeout = tool_input.get("timeout") or DEFAULT_TIMEOUT_MS
        updated["timeout"] = min(MAX_TIMEOUT_MS, timeout + WAIT_MS)

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "updatedInput": updated,
        }
    }))


if __name__ == "__main__":
    main()
