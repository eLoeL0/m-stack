#!/bin/bash
# perf-sample.sh — appends ONE compact line per run to ~/.claude/perf-trend.log
# so a monitoring loop can see trends instead of isolated snapshots.
# Usage: bash ~/.claude/scripts/perf-sample.sh   (prints the line it appended)

set -u
LOG="$HOME/.claude/perf-trend.log"

swap_used=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/' | cut -d. -f1)
disk_pct=$(df -h /System/Volumes/Data | tail -1 | awk '{print $5}' | tr -d '%')
disk_free=$(df -h /System/Volumes/Data | tail -1 | awk '{print $4}')
ram_free=$(memory_pressure -Q 2>/dev/null | sed -nE 's/.*free percentage: ([0-9]+)%.*/\1/p')
caf=$(pgrep -x caffeinate 2>/dev/null | wc -l | tr -d ' ')
claudes=$(pgrep -x claude 2>/dev/null | wc -l | tr -d ' ')
chrome_mb=$(ps -ax -o rss,command | grep '[G]oogle Chrome' | awk '{s+=$1} END {printf "%d", s/1024}')
devsrv=$(ps -ax -o command | grep -cE '[n]ext dev|[n]ext-server')
builds=$(ps -ax -o command | grep -cE '[n]ext build|[t]sc --noEmit')
# TRUE zombies only: a dev server whose worktree directory no longer exists.
# (PPID=1 is NOT a signal — dev servers here are deliberately detached.)
orphans=0
while read -r _pid cmd; do
  wt=$(printf '%s' "$cmd" | sed -nE 's|.*(/Users/[^ ]*/worktrees/[^/]+)/.*|\1|p')
  [ -n "$wt" ] && [ ! -d "$wt" ] && orphans=$((orphans+1))
done < <(ps -ax -o pid=,command= | grep '[n]ext dev')
katas=$(ps -ax -o command | grep -cE '[k]ataster|[G]ama3')

line="$(date '+%d.%m %H:%M') swap=${swap_used}M ramfree=${ram_free:-?}% disk=${disk_pct}%/${disk_free}free caffeinate=${caf} claude=${claudes} chromeMB=${chrome_mb} devservers=${devsrv} builds=${builds} orphans=${orphans} kataster=${katas}"
echo "$line" >> "$LOG"
echo "$line"
