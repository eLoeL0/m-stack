#!/usr/bin/env python3
"""PreToolUse guard: refuse wide filesystem scans outside the project.

Replaces the `Read()` deny rules that were removed on 03.09.2026, whose mere
presence made every `cd <dir> && <read a relative path>` command stop and ask
the user. This guard blocks silently instead — it never raises a prompt.

Scope, deliberately narrow so normal work is never touched:
  * only fires on SEARCH commands (grep, rg, find, fd, du, ...) — reading one
    named file outside the project with cat/head stays allowed, exactly as the
    file-access boundary rule in ~/.claude/CLAUDE.md permits;
  * only when that search is pointed at home, Library, iCloud, /Volumes,
    /System, or the filesystem root.
Anything inside /Users/martinhatlas/Projects is ignored outright.
"""

import json
import re
import sys

HOME = "/Users/martinhatlas"

# A search/scan command is the only thing that can thrash the disk.
SCANNERS = re.compile(
    r"(?:^|[|;&(]|\s)(grep|egrep|fgrep|rg|ripgrep|find|fd|fdfind|ack|ag|du|tree|locate|mdfind)\s"
)

# Directories that cost real money to walk: iCloud downloads, swap thrash.
FORBIDDEN = [
    "~/Library", "~/Documents", "~/Desktop", "~/Downloads",
    "~/Pictures", "~/Movies", "~/Music", "~/Applications",
    f"{HOME}/Library", f"{HOME}/Documents", f"{HOME}/Desktop",
    f"{HOME}/Downloads", f"{HOME}/Pictures", f"{HOME}/Movies", f"{HOME}/Music",
    "$HOME/Library", "$HOME/Documents", "$HOME/Desktop", "$HOME/Downloads",
    "$HOME/Pictures", "$HOME/Movies", "$HOME/Music",
    "Mobile Documents", "/Volumes/", "/System/", "/Library/",
]

# `grep -r foo ~`, `find / -name ...`, `du -sh $HOME` — a bare top-level root.
BARE_ROOT = re.compile(
    r"(?:grep|egrep|fgrep|rg|ripgrep|find|fd|fdfind|ack|ag|du|tree)\b[^|;&]*?\s(~|\$HOME|/)(?:\s|$)"
)


def deny(reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return  # Never break a tool call over a parse failure.

    if data.get("tool_name") != "Bash":
        return

    command = (data.get("tool_input") or {}).get("command") or ""
    if not command or not SCANNERS.search(command):
        return

    hit = next((root for root in FORBIDDEN if root in command), None)
    if hit is None and BARE_ROOT.search(command):
        hit = "the filesystem root or your home folder"

    if hit is None:
        return

    deny(
        f"Blocked: wide scan of {hit}. This machine has limited RAM and disk — "
        "scanning there causes swap thrash and iCloud downloads. Search only "
        f"inside {HOME}/Projects/<project>. To read one specific file outside "
        "the project, use cat/head/sed -n on its full path instead; that is "
        "allowed. See the file-access boundary rule in ~/.claude/CLAUDE.md."
    )


if __name__ == "__main__":
    main()
