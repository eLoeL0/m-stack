#!/usr/bin/env bash
# Link the files of m-stack into the places where Claude Code and Codex read them.
#
# Links, never copies: one set of files, so nothing drifts. Safe to run again.
# A link that points elsewhere is replaced. A REAL file or folder in the way is
# never touched: the script lists it and stops before it changes anything.
#
# Usage: bash install.sh
set -euo pipefail

M="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
EFAKTURA="$HOME/Projects/eFaktura"
EFIRMA="$HOME/Projects/ares"
PAIRS=()
add() { PAIRS+=("$1|$2"); }

# Skills for every project
for s in engineer engineer-codex teamwork teamwork-light teamwork-codex ticket ticket-light ui-stack video-edit-flow gridlines; do
  add "$M/skills/$s" "$HOME/.claude/skills/$s"
done
# Skills that Codex reads too. teamwork has its own Codex version.
for s in engineer engineer-codex ticket video-edit-flow gridlines ui-stack; do
  add "$M/skills/$s" "$HOME/.agents/skills/$s"
done
add "$M/codex/skills/teamwork" "$HOME/.codex/skills/teamwork"

# The ticket skills name their own path inside the project, so they keep it.
if [ -d "$EFAKTURA/.claude/skills" ]; then
  add "$M/skills/ticket" "$EFAKTURA/.claude/skills/ticket"
  add "$M/skills/ticket-find" "$EFAKTURA/.claude/skills/ticket-find"
fi
if [ -d "$EFIRMA/.claude/skills" ]; then
  add "$M/skills/ticket-light" "$EFIRMA/.claude/skills/ticket-light"
fi

# Commands
for f in "$M"/commands/*.md; do add "$f" "$HOME/.claude/commands/$(basename "$f")"; done

# Rules and behaviour
add "$M/claude/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
add "$M/claude/CLAUDE.md" "$HOME/AGENTS.md"
add "$M/claude/statusline.sh" "$HOME/.claude/statusline.sh"
add "$M/claude/figma-links.md" "$HOME/.agents/figma-links.md"
add "$M/codex/AGENTS.md" "$HOME/.codex/AGENTS.md"
for d in references hooks scripts; do
  for f in "$M/claude/$d"/*; do add "$f" "$HOME/.claude/$d/$(basename "$f")"; done
done

blocked=0
for p in "${PAIRS[@]}"; do
  link="${p#*|}"
  if [ -e "$link" ] && [ ! -L "$link" ]; then echo "✗ real file in the way: $link" >&2; blocked=1; fi
done
if [ "$blocked" = 1 ]; then echo "Nothing was changed. Move these files away, then run again." >&2; exit 1; fi

made=0
for p in "${PAIRS[@]}"; do
  target="${p%%|*}"; link="${p#*|}"
  [ "$(readlink "$link" 2>/dev/null || true)" = "$target" ] && continue
  mkdir -p "$(dirname "$link")"
  ln -sfn "$target" "$link"
  made=$((made + 1))
done
echo "✓ ${#PAIRS[@]} links in place, $made new"
