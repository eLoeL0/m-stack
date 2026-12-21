#!/bin/bash
# machine-doctor.sh — one-shot health check for the Mac while multiple
# Claude sessions / dev servers / import fleets run in parallel.
# Usage: bash ~/.claude/scripts/machine-doctor.sh
# Read-only: never kills anything, only reports and flags.

set -u

RED=$'\033[31m'; YEL=$'\033[33m'; GRN=$'\033[32m'; NC=$'\033[0m'
flag() { # flag <value> <warn-threshold> <crit-threshold> (numeric, higher = worse)
  local v=$1 w=$2 c=$3
  if [ "$(echo "$v >= $c" | bc -l)" = 1 ]; then printf '%s' "$RED"
  elif [ "$(echo "$v >= $w" | bc -l)" = 1 ]; then printf '%s' "$YEL"
  else printf '%s' "$GRN"; fi
}

echo "=== MACHINE DOCTOR $(date '+%d.%m.%Y %H:%M') ==="

# --- Memory & swap ---
SWAP_USED=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/')
SWAP_TOTAL=$(sysctl -n vm.swapusage | sed -E 's/.*total = ([0-9.]+)M.*/\1/')
SWAP_PCT=$(echo "$SWAP_USED / $SWAP_TOTAL * 100" | bc -l | cut -d. -f1)
FREE_PCT=$(memory_pressure -Q 2>/dev/null | sed -nE 's/.*free percentage: ([0-9]+)%.*/\1/p')
printf 'Swap: %s%s MB / %s MB (%s%%)%s   RAM free: %s%%\n' \
  "$(flag "$SWAP_PCT" 60 85)" "$SWAP_USED" "$SWAP_TOTAL" "$SWAP_PCT" "$NC" "${FREE_PCT:-?}"

# --- Disk ---
DISK_LINE=$(df -h /System/Volumes/Data | tail -1)
DISK_PCT=$(echo "$DISK_LINE" | awk '{print $5}' | tr -d '%')
DISK_FREE=$(echo "$DISK_LINE" | awk '{print $4}')
printf 'Disk: %s%s%% used, %s free%s\n' "$(flag "$DISK_PCT" 85 93)" "$DISK_PCT" "$DISK_FREE" "$NC"

# --- Sleep blockers ---
CAF=$(pgrep -x caffeinate 2>/dev/null | wc -l | tr -d ' ')
printf 'caffeinate (sleep blockers): %s%s%s\n' "$(flag "$CAF" 1 10)" "$CAF" "$NC"

# --- Process groups (count + resident MB) ---
echo "--- process groups (count / resident MB) ---"
ps -ax -o rss,command | awk '
  /[G]oogle Chrome/            {chrome+=$1; nc++}
  /[X]irp/                     {xirp+=$1; nx++}
  /Projects\/[k]ataster/       {kat+=$1; nk++}
  /[c]laude( |$)|claude --/    {cl+=$1; ncl++}
  /[n]ext-server|next dev/     {dev+=$1; nd++}
  END {
    printf "Chrome: %d / %d MB\nXirp(Chirp): %d / %d MB\nclaude CLIs: %d / %d MB\nkataster fleet: %d / %d MB\ndev servers: %d / %d MB\n",
      nc, chrome/1024, nx, xirp/1024, ncl, cl/1024, nk, kat/1024, nd, dev/1024
  }'

# --- Dev servers & builds ---
echo "--- dev servers / builds running ---"
ps -ax -o pid,etime,command | grep -E '[n]ext dev|[n]ext build|[t]sc --noEmit|[v]itest' \
  | grep -vE '\b(sed|grep|awk)\b' \
  | sed -E 's/node .*worktrees\//  [worktree] /; s/\/node_modules.*(next|tsc|vitest)/ -> \1/' \
  | grep . || echo "  none"

# --- TRUE zombie dev servers ---
# NOTE: PPID=1 alone is NOT a zombie signal here — dev servers are deliberately
# double-fork detached (otherwise an agent Bash call SIGTERMs them). A real
# zombie is one whose worktree directory no longer exists, or one that is old
# AND has no established connections.
echo "--- zombie dev servers (worktree gone, or idle >6h with no clients) ---"
FOUND=0
while read -r pid cmd; do
  wt=$(printf '%s' "$cmd" | sed -nE 's|.*(/Users/[^ ]*/worktrees/[^/]+)/.*|\1|p')
  # macOS ps has no etimes; parse etime ([[dd-]hh:]mm:ss) into seconds
  age_s=$(ps -p "$pid" -o etime= 2>/dev/null | tr -d ' ' | awk -F'[-:]' '{
    if (NF==4) print (($1*24+$2)*60+$3)*60+$4;
    else if (NF==3) print (($1*60)+$2)*60+$3;
    else if (NF==2) print $1*60+$2;
    else print 0 }')
  port=$(lsof -nP -p "$pid" -iTCP -sTCP:LISTEN 2>/dev/null | sed -nE 's/.*:([0-9]+) \(LISTEN\).*/\1/p' | head -1)
  clients=$(lsof -nP -iTCP:"${port:-0}" 2>/dev/null | grep -c ESTABLISHED)
  reason=""
  [ -n "$wt" ] && [ ! -d "$wt" ] && reason="worktree deleted"
  [ -z "$reason" ] && [ "${age_s:-0}" -gt 21600 ] && [ "$clients" = 0 ] && reason="idle >6h, no clients"
  if [ -n "$reason" ]; then
    echo "  ${RED}PID $pid port ${port:-?} — $reason${NC}: ${wt:-main}"; FOUND=1
  fi
done < <(ps -ax -o pid=,command= | grep '[n]ext dev')
[ "$FOUND" = 0 ] && echo "  none (detached PPID=1 servers are normal here)"

# --- Worktree build-cache weight ---
echo "--- worktree .next caches > 200 MB (safe to rm when lane inactive) ---"
for d in /Users/martinhatlas/Projects/*/.claude/worktrees/*/.next; do
  [ -d "$d" ] || continue
  kb=$(du -sk "$d" 2>/dev/null | cut -f1)
  [ "${kb:-0}" -gt 204800 ] && echo "  $(du -sh "$d" 2>/dev/null)"
done

# --- Screen sessions (import fleets etc.) ---
SCREENS=$(screen -ls 2>/dev/null | grep -c Detached || true)
echo "--- screen sessions: ${SCREENS:-0} detached ---"

echo "=== END ==="
