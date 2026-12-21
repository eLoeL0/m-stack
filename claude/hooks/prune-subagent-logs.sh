#!/bin/sh
# Deletes Claude helper-agent (subagent) transcripts older than 7 days.
# Layout: ~/.claude/projects/<project>/<session>/subagents/agent-<id>.jsonl (+ .meta.json).
# Main session transcripts (~/.claude/projects/<project>/<session>.jsonl) are not touched.
ROOT="$HOME/.claude/projects"
[ -d "$ROOT" ] || exit 0
find "$ROOT" -mindepth 4 -maxdepth 4 -type f -path '*/subagents/*.jsonl' -mtime +7 | while IFS= read -r f; do
  rm -f -- "$f" "${f%.jsonl}.meta.json"
done
find "$ROOT" -mindepth 3 -maxdepth 3 -type d -name subagents -empty -delete
