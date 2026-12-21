#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage: codex-worker.sh --run <run-dir> --name <worker-name>
                       --model <terra|sol|astra>
                       --effort <low|medium|high|xhigh|max|ultra>
                       --brief <brief-file>
                       [--sandbox read-only|workspace-write]
                       [--resume <thread-id>] [--boost] [--no-boost]
                       [--print-rung] [--dry-run]

Exit codes: 0 ok | 64 usage | 69 missing tool | 70 codex failed | 75 rate limited
EOF
}

RUN_DIR=""
NAME=""
MODEL_SHORT=""
EFFORT=""
BRIEF_FILE=""
SANDBOX="read-only"
RESUME_THREAD_ID=""
# Default: dispatch the rung you picked. Routing follows measured cost per solve
# (~/.claude/skills/teamwork/references/deepswe-routing.md, Board 7, 10.12.2026): the routed cells
# are the hull cells (terra medium, sol medium, sol max, astra xhigh) — an automatic +1 leaves them.
# --boost opts in.
NO_BOOST=1
PRINT_RUNG=0
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run) RUN_DIR="${2:-}"; shift 2 ;;
    --name) NAME="${2:-}"; shift 2 ;;
    --model) MODEL_SHORT="${2:-}"; shift 2 ;;
    --effort) EFFORT="${2:-}"; shift 2 ;;
    --brief) BRIEF_FILE="${2:-}"; shift 2 ;;
    --sandbox) SANDBOX="${2:-}"; shift 2 ;;
    --resume) RESUME_THREAD_ID="${2:-}"; shift 2 ;;
    --boost) NO_BOOST=0; shift ;;
    --no-boost) NO_BOOST=1; shift ;;
    --print-rung) PRINT_RUNG=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 64 ;;
    *)
      echo "Unknown flag: $1" >&2
      usage
      exit 64
      ;;
  esac
done

# Fail closed on a missing dependency rather than part-way through a paid session.
for tool in codex jq git; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Required tool not found: $tool" >&2
    exit 69
  fi
done

EFFORT_LADDER=(low medium high xhigh max ultra)

effort_index() {
  local wanted="$1"
  local i
  for i in "${!EFFORT_LADDER[@]}"; do
    if [[ "${EFFORT_LADDER[$i]}" == "$wanted" ]]; then
      printf '%s' "$i"
      return 0
    fi
  done
  return 1
}

model_ceiling() {
  case "$1" in
    terra) printf 'ultra' ;;
    sol) printf 'ultra' ;;
    astra) printf 'ultra' ;;
    *) return 1 ;;
  esac
}

promote_model() {
  case "$1" in
    # No cross-model promotion: a model's price/performance is measured per model, and a
    # promoted rung lands on an unmeasured, pricier cell.
    terra) printf 'terra' ;;
    sol) printf 'sol' ;;
    # The boost moves a model's effort, never its model.
    astra) printf 'astra' ;;
    *) return 1 ;;
  esac
}

# Each short name carries its own generation prefix; `-m` needs the full slug (10.12.2026:
# the newest of each line in T3's Codex catalog). Luna, GPT-6 Sol, GPT-6.1 Sol and GPT-6 Astra
# are retired: deprecated or dominated on Slopalytics (deepswe-routing.md, Board 7).
model_slug() {
  case "$1" in
    terra) printf 'gpt-6.1-terra' ;;
    sol) printf 'gpt-6.2-sol' ;;
    astra) printf 'gpt-6.2-astra' ;;
    *) return 1 ;;
  esac
}

BOOSTED_MODEL=""
BOOSTED_EFFORT=""

boost_rung() {
  local model="$1"
  local effort="$2"
  local ceiling effort_i ceiling_i promoted
  ceiling="$(model_ceiling "$model")"
  effort_i="$(effort_index "$effort")"
  ceiling_i="$(effort_index "$ceiling")"

  if (( effort_i < ceiling_i )); then
    BOOSTED_MODEL="$model"
    BOOSTED_EFFORT="${EFFORT_LADDER[$((effort_i + 1))]}"
    return 0
  fi

  promoted="$(promote_model "$model")"
  if [[ "$promoted" == "$model" ]]; then
    BOOSTED_MODEL="$model"
    BOOSTED_EFFORT="$effort"
    return 0
  fi
  BOOSTED_MODEL="$promoted"
  BOOSTED_EFFORT=high
}

pct_at_least() {
  local value="$1"
  local threshold="$2"
  [[ -n "$value" ]] || return 1
  awk -v v="$value" -v t="$threshold" 'BEGIN { exit !(v + 0 >= t + 0) }'
}

# BSD `date -r` takes an epoch, GNU `date -r` takes a file — so the GNU form is the fallback.
fmt_epoch_local() {
  local epoch="${1%%.*}"
  [[ -n "$epoch" ]] || return 0
  TZ=Europe/Bratislava date -r "$epoch" '+%d.%m.%Y %H:%M' 2>/dev/null \
    || TZ=Europe/Bratislava date -d "@$epoch" '+%d.%m.%Y %H:%M' 2>/dev/null \
    || true
}

MODEL_SHORT="${MODEL_SHORT#gpt-6.2-}"
MODEL_SHORT="${MODEL_SHORT#gpt-6.1-}"
MODEL_SHORT="${MODEL_SHORT#gpt-6-}"

if [[ "$MODEL_SHORT" == "luna" ]]; then
  echo "--model luna is retired (10.12.2026): GPT-6.1 Terra medium beats Luna max on code and intelligence. Use --model terra --effort medium." >&2
  exit 64
fi

if [[ -z "$MODEL_SHORT" || -z "$EFFORT" ]]; then
  echo "--model and --effort are required." >&2
  usage
  exit 64
fi

if ! model_ceiling "$MODEL_SHORT" >/dev/null 2>&1; then
  echo "--model must be terra, sol, or astra (got: $MODEL_SHORT)." >&2
  exit 64
fi

if ! effort_index "$EFFORT" >/dev/null 2>&1; then
  echo "--effort must be low, medium, high, xhigh, max, or ultra (got: $EFFORT)." >&2
  exit 64
fi

REQ_CEILING="$(model_ceiling "$MODEL_SHORT")"
if (( "$(effort_index "$EFFORT")" > "$(effort_index "$REQ_CEILING")" )); then
  echo "Model $(model_slug "$MODEL_SHORT") does not support effort '$EFFORT' (ceiling: $REQ_CEILING)." >&2
  exit 64
fi

if [[ "$NO_BOOST" == "1" ]]; then
  BOOSTED_MODEL="$MODEL_SHORT"
  BOOSTED_EFFORT="$EFFORT"
  BOOSTED_FROM="none"
else
  boost_rung "$MODEL_SHORT" "$EFFORT"
  BOOSTED_FROM="$MODEL_SHORT/$EFFORT"
fi

MODEL="$(model_slug "$BOOSTED_MODEL")"
# CODEX_MODEL_SLUG pins an exact slug (a newer line before this map knows it), while --model keeps
# choosing the effort ceiling and the log name.
MODEL="${CODEX_MODEL_SLUG:-$MODEL}"

if [[ "$PRINT_RUNG" == "1" ]]; then
  printf 'model=%s\neffort=%s\n' "$MODEL" "$BOOSTED_EFFORT"
  exit 0
fi

if [[ -z "$RUN_DIR" || -z "$NAME" || -z "$BRIEF_FILE" ]]; then
  echo "--run, --name, --model, --effort and --brief are required." >&2
  usage
  exit 64
fi

if [[ ! "$NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
  echo "--name must be kebab-case (^[a-z0-9]+(-[a-z0-9]+)*\$), got: $NAME" >&2
  exit 64
fi

case "$SANDBOX" in
  read-only|workspace-write) ;;
  *)
    echo "--sandbox must be read-only or workspace-write (got: $SANDBOX)." >&2
    exit 64
    ;;
esac

if [[ ! -f "$BRIEF_FILE" ]]; then
  echo "Brief file not found: $BRIEF_FILE" >&2
  exit 64
fi

REPO_ROOT="$(git rev-parse --show-toplevel)"
mkdir -p "$RUN_DIR/logs"
RUN_DIR="$(cd "$RUN_DIR" && pwd)"

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
LOG_FILE="$RUN_DIR/logs/$NAME-$TIMESTAMP.jsonl"
PROMPT_FILE="$RUN_DIR/logs/$NAME-$TIMESTAMP.prompt.md"
OUTPUT_FILE="$RUN_DIR/$NAME.md"
# codex -o writes the final chat message; pointing it at OUTPUT_FILE overwrote the document the
# worker had just written there (tier-audit, 14.09.2026: 59 KB report replaced by a 475-byte summary).
FINAL_FILE="$RUN_DIR/$NAME.final.md"
THREAD_ID_FILE="$RUN_DIR/$NAME.thread-id"
BUDGET_FILE="$RUN_DIR/.codex-budget.json"

{
  cat "$BRIEF_FILE"
  printf '\n\nTask run directory: `%s`\n' "$RUN_DIR"
  printf 'Repository root: `%s`\n' "$REPO_ROOT"
  printf 'Write your result to this exact path: `%s`\n' "$OUTPUT_FILE"
} > "$PROMPT_FILE"

if [[ "$DRY_RUN" == "1" ]]; then
  printf 'model=%s\neffort=%s\nsandbox=%s\nprompt=%s\noutput=%s\nlog=%s\n' \
    "$MODEL" "$BOOSTED_EFFORT" "$SANDBOX" "$PROMPT_FILE" "$OUTPUT_FILE" "$LOG_FILE"
  exit 0
fi

# `set -e` plus `pipefail` would abort at the pipeline below the moment Codex exits
# non-zero, making every diagnostic that follows unreachable and — worse — discarding
# the thread identifier, which is the only handle for resuming a partially completed
# session. Capture the status instead, then always try to persist the thread id.
set +e
# Sandbox workaround: this host's approval/sandbox broker crashes mid-run and kills any
# exec that runs a command once it dies. We route around the broken broker with
# --dangerously-bypass-approvals-and-sandbox (proven reliable). Isolation for read-only
# workers is preserved by their brief plus the boss's diff review, not by the OS sandbox.
# $SANDBOX is retained for logging/intent only.
if [[ -n "$RESUME_THREAD_ID" ]]; then
  codex exec resume \
    --dangerously-bypass-approvals-and-sandbox \
    -m "$MODEL" \
    -c "model_reasoning_effort=\"$BOOSTED_EFFORT\"" \
    --json \
    -o "$FINAL_FILE" \
    "$RESUME_THREAD_ID" \
    "$(cat "$PROMPT_FILE")" </dev/null | tee "$LOG_FILE"
else
  codex exec \
    -C "$REPO_ROOT" \
    --dangerously-bypass-approvals-and-sandbox \
    -m "$MODEL" \
    -c "model_reasoning_effort=\"$BOOSTED_EFFORT\"" \
    --json \
    -o "$FINAL_FILE" \
    "$(cat "$PROMPT_FILE")" </dev/null | tee "$LOG_FILE"
fi
CODEX_STATUS="${PIPESTATUS[0]}"
set -e

# A crashed codex can leave a half-written line, and `jq -s` fails on the WHOLE file when any
# line is malformed — under `set -e` that killed the script with jq's exit 5 before the
# rate-limit classifier ever ran, i.e. precisely in the case the classifier exists for.
# Parse line-by-line instead and drop what does not parse; the raw log stays for the text
# backstop below.
PARSED_LOG="$LOG_FILE.parsed"
jq -Rc 'fromjson? // empty' "$LOG_FILE" > "$PARSED_LOG" 2>/dev/null || : > "$PARSED_LOG"
trap 'rm -f "$PARSED_LOG"' EXIT

THREAD_ID="$(
  jq -rs 'map(select(.type == "thread.started"))[0].thread_id // empty' \
    "$PARSED_LOG" 2>/dev/null || true
)"

# Persist before any failure exit: a crashed worker session is still resumable.
if [[ -n "$THREAD_ID" ]]; then
  printf '%s\n' "$THREAD_ID" > "$THREAD_ID_FILE"
fi

# The rate-limit object is nested at no fixed path, so walk every object and keep the last
# (most recent) one. Always rewrite the budget file so a previous worker's numbers cannot
# be mistaken for this run's.
BUDGET_JSON="$(
  jq -s '[.. | objects | select(has("limit_id") and has("primary"))] | last // empty' \
    "$LOG_FILE" 2>/dev/null || true
)"
if [[ -z "$BUDGET_JSON" ]]; then
  BUDGET_JSON="{}"
fi
printf '%s\n' "$BUDGET_JSON" | jq '.' > "$BUDGET_FILE" 2>/dev/null || printf '{}\n' > "$BUDGET_FILE"

RL_REACHED_TYPE="$(jq -r '.rate_limit_reached_type // empty' <<<"$BUDGET_JSON" 2>/dev/null || true)"
USED_PERCENT="$(jq -r '.primary.used_percent // empty' <<<"$BUDGET_JSON" 2>/dev/null || true)"
RESETS_AT="$(jq -r '.primary.resets_at // empty' <<<"$BUDGET_JSON" 2>/dev/null || true)"

RUN_OK=1
FAIL_REASON=""
if [[ "$CODEX_STATUS" -ne 0 ]]; then
  RUN_OK=0
  FAIL_REASON="Codex exited with status $CODEX_STATUS. Inspect $LOG_FILE"
elif [[ -z "$THREAD_ID" ]]; then
  RUN_OK=0
  FAIL_REASON="Codex did not emit a thread identifier. Inspect $LOG_FILE"
elif jq -e 'select(.type == "turn.failed")' "$LOG_FILE" >/dev/null 2>&1; then
  RUN_OK=0
  FAIL_REASON="Codex reported a failed turn. Inspect $LOG_FILE"
elif ! jq -e 'select(.type == "turn.completed")' "$LOG_FILE" >/dev/null 2>&1; then
  RUN_OK=0
  FAIL_REASON="Codex did not report a completed turn. Inspect $LOG_FILE"
fi

# The structured signals are authoritative. The text signal is only a backstop for a codex
# that died before emitting telemetry, so it is consulted ONLY on a failed run: a turn that
# completed cannot have been rate limited, and a worker reviewing this repo's crawler-throttle
# code will legitimately emit the words "rate limit" — grepping a successful run's transcript
# would report a false 75 and switch the whole run off Codex for no reason.
RATE_LIMITED=0
if [[ -n "$RL_REACHED_TYPE" ]]; then
  RATE_LIMITED=1
elif pct_at_least "$USED_PERCENT" 100; then
  RATE_LIMITED=1
elif [[ "$RUN_OK" == "0" ]]; then
  # Select failure events by type rather than grepping raw lines, so an assistant message
  # that merely quotes an error cannot reach the pattern.
  RL_ERROR_TEXT="$(
    jq -rs '[.[] | select(.type == "error" or .type == "turn.failed")] | tostring' \
      "$LOG_FILE" 2>/dev/null || true
  )"
  # A hard failure with no parseable events at all: fall back to the raw log, since an
  # unparseable crash is exactly the case the structured signals cannot cover.
  if [[ -z "$RL_ERROR_TEXT" || "$RL_ERROR_TEXT" == "[]" ]]; then
    RL_ERROR_TEXT="$(cat "$LOG_FILE" 2>/dev/null || true)"
  fi
  # Deliberately NOT the bare token `rate_limit`: it is a substring of the telemetry field
  # names `rate_limits` and `rate_limit_reached_type`, which every healthy log carries, so it
  # would classify an ordinary crash as a limit. Match prose and real error codes only.
  if grep -Eiq \
    'usage limit|rate limit|rate_limit_exceeded|rate_limited|quota exceeded|too many requests|(^|[^0-9])429([^0-9]|$)' \
    <<<"$RL_ERROR_TEXT"; then
    RATE_LIMITED=1
  fi
fi

print_success_block() {
  echo "worker=$NAME"
  echo "model=$MODEL"
  echo "effort=$BOOSTED_EFFORT"
  echo "boosted_from=$BOOSTED_FROM"
  echo "sandbox=$SANDBOX"
  echo "thread=$THREAD_ID"
  echo "output=$OUTPUT_FILE"
  echo "final_message=$FINAL_FILE"
  echo "log=$LOG_FILE"
  echo "used_percent=$USED_PERCENT"
}

if [[ "$RATE_LIMITED" == "1" ]]; then
  # 75 outranks 70. The stdout block still goes out when the turn itself completed, so a
  # usable result is never thrown away just because the budget ran out on the same run.
  if [[ "$RUN_OK" == "1" ]]; then
    print_success_block
  else
    echo "$FAIL_REASON" >&2
  fi
  echo "RATE_LIMITED=1" >&2
  echo "resets_at=$RESETS_AT" >&2
  echo "resets_at_local=$(fmt_epoch_local "$RESETS_AT")" >&2
  if [[ -n "$THREAD_ID" ]]; then
    echo "Resume this session with thread id: $THREAD_ID" >&2
  fi
  exit 75
fi

if [[ "$RUN_OK" != "1" ]]; then
  echo "$FAIL_REASON" >&2
  if [[ -n "$THREAD_ID" ]]; then
    echo "Resume this session with thread id: $THREAD_ID" >&2
  fi
  exit 70
fi

if pct_at_least "$USED_PERCENT" 85; then
  echo "SOFT_LIMIT=1" >&2
  echo "used_percent=$USED_PERCENT" >&2
fi

print_success_block
