#!/usr/bin/env bash
set -euo pipefail

# Never exits non-zero except for a missing jq: the caller runs under `set -e` and branches
# on the `verdict=` line, so a non-zero status here would abort the boss's whole shell.

RUN_DIR=""
EMIT_JSON=0
ARG_ERROR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run) RUN_DIR="${2:-}"; shift 2 ;;
    --json) EMIT_JSON=1; shift ;;
    *)
      ARG_ERROR="unknown option: $1"
      shift
      ;;
  esac
done

if ! command -v jq >/dev/null 2>&1; then
  echo "Required tool not found: jq" >&2
  exit 69
fi

# BSD `date -r` takes an epoch, GNU `date -r` takes a file — so the GNU form is the fallback.
fmt_epoch_local() {
  local epoch="${1%%.*}"
  [[ -n "$epoch" ]] || return 0
  TZ=Europe/Bratislava date -r "$epoch" '+%d.%m.%Y %H:%M' 2>/dev/null \
    || TZ=Europe/Bratislava date -d "@$epoch" '+%d.%m.%Y %H:%M' 2>/dev/null \
    || true
}

pct_at_least() {
  local value="$1"
  local threshold="$2"
  [[ -n "$value" ]] || return 1
  awk -v v="$value" -v t="$threshold" 'BEGIN { exit !(v + 0 >= t + 0) }'
}

has_budget_data() {
  jq -e 'type == "object" and (has("primary") or has("limit_id"))' >/dev/null 2>&1 <<<"$1"
}

report_unknown() {
  echo "verdict=UNKNOWN"
  echo "source=none"
  echo "note=$1"
  exit 0
}

if [[ -n "$ARG_ERROR" ]]; then
  report_unknown "$ARG_ERROR"
fi

BUDGET_JSON=""
SOURCE=""

if [[ -n "$RUN_DIR" && -s "$RUN_DIR/.codex-budget.json" ]]; then
  CANDIDATE="$(jq '.' "$RUN_DIR/.codex-budget.json" 2>/dev/null || true)"
  if [[ -n "$CANDIDATE" ]] && has_budget_data "$CANDIDATE"; then
    BUDGET_JSON="$CANDIDATE"
    SOURCE="$RUN_DIR/.codex-budget.json"
  fi
fi

if [[ -z "$BUDGET_JSON" ]]; then
  SESSIONS_DIR="${CODEX_HOME:-$HOME/.codex}/sessions"
  if [[ -d "$SESSIONS_DIR" ]]; then
    if stat -f '%m' "$SESSIONS_DIR" >/dev/null 2>&1; then
      STAT_CMD=(stat -f '%m %N')
    else
      STAT_CMD=(stat -c '%Y %n')
    fi
    # Rollouts nest under YYYY/MM/DD; sort every match by mtime rather than trusting the path.
    NEWEST_ROLLOUT="$(
      find "$SESSIONS_DIR" -type f -name 'rollout-*.jsonl' -print0 2>/dev/null \
        | xargs -0 "${STAT_CMD[@]}" 2>/dev/null \
        | sort -rn \
        | head -1 \
        | cut -d' ' -f2- || true
    )"
    if [[ -n "$NEWEST_ROLLOUT" && -f "$NEWEST_ROLLOUT" ]]; then
      CANDIDATE="$(
        jq -s '[.. | objects | select(has("limit_id") and has("primary"))] | last // empty' \
          "$NEWEST_ROLLOUT" 2>/dev/null || true
      )"
      if [[ -n "$CANDIDATE" ]] && has_budget_data "$CANDIDATE"; then
        BUDGET_JSON="$CANDIDATE"
        SOURCE="$NEWEST_ROLLOUT"
      fi
    fi
  fi
fi

if [[ -z "$BUDGET_JSON" ]]; then
  report_unknown "no rate-limit telemetry in the run directory or in ${CODEX_HOME:-$HOME/.codex}/sessions — treat as GO but unverified"
fi

PLAN_TYPE="$(jq -r '.plan_type // empty' <<<"$BUDGET_JSON")"
USED_PERCENT="$(jq -r '.primary.used_percent // empty' <<<"$BUDGET_JSON")"
WINDOW_MINUTES="$(jq -r '.primary.window_minutes // empty' <<<"$BUDGET_JSON")"
RESETS_AT="$(jq -r '.primary.resets_at // empty' <<<"$BUDGET_JSON")"
REACHED_TYPE="$(jq -r '.rate_limit_reached_type // empty' <<<"$BUDGET_JSON")"

if [[ -n "$REACHED_TYPE" ]] || pct_at_least "$USED_PERCENT" 100; then
  VERDICT=FALLBACK
elif pct_at_least "$USED_PERCENT" 85; then
  VERDICT=DEGRADE
else
  VERDICT=GO
fi

echo "plan_type=$PLAN_TYPE"
echo "used_percent=$USED_PERCENT"
echo "window_minutes=$WINDOW_MINUTES"
echo "resets_at_local=$(fmt_epoch_local "$RESETS_AT")"
if [[ -n "$REACHED_TYPE" ]]; then
  echo "reached=$REACHED_TYPE"
else
  echo "reached=no"
fi
echo "source=$SOURCE"
# The payload carries no observation time, so age comes from the file it was read out of.
# A GO built on hours-old telemetry is a guess: say so rather than let it read as measured.
if [[ -n "$SOURCE" && -f "$SOURCE" ]]; then
  if SRC_MTIME="$(stat -f '%m' "$SOURCE" 2>/dev/null)" || SRC_MTIME="$(stat -c '%Y' "$SOURCE" 2>/dev/null)"; then
    AGE_MIN=$(( ( $(date +%s) - SRC_MTIME ) / 60 ))
    (( AGE_MIN < 0 )) && AGE_MIN=0
    if (( AGE_MIN < 60 )); then
      echo "observed=${AGE_MIN}m ago"
    else
      echo "observed=$(( AGE_MIN / 60 ))h$(( AGE_MIN % 60 ))m ago"
    fi
  fi
fi
echo "verdict=$VERDICT"

if [[ "$EMIT_JSON" == "1" ]]; then
  printf '%s\n' "$BUDGET_JSON"
fi
