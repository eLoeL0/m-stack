# Type-checks that agents start take turns. typecheck-turns.py puts this file in
# front of a Bash command, so zsh sources it. It also works in bash 3.2.
#
# Why: on 23.12.2026 three checks ran at once (16,6 + 14,5 + 12,9 GB) and crashed
# this 48 GB Mac. Up to 10 sessions run here, and each one starts its own checks.
#
# Not covered, because these run the real program and not a function below:
#   nohup pnpm typecheck · env X=1 pnpm typecheck · bash script.sh ·
#   ./node_modules/.bin/tsc
#
# Pushes are left alone on purpose. The push scripts of the ares repo never read
# this lock, so a push never waits for an agent. An agent waits only while a push
# holds ares-wf-bg-typecheck.lock, that is during its own type-check or compile.
# It ignores ares-wf-gate.lock: a push to production held that one for more than
# 40 minutes, tests included (measured 23.12.2026).
#
# In zsh, `time pnpm typecheck` runs the check but prints no times, because zsh
# does not time a function. `time (pnpm typecheck)` prints them.

# The longest wait in seconds, for pushes and other checks together. Only the
# tests set these two env vars.
_typecheck_limit="${TYPECHECK_TURNS_LIMIT:-300}"
_typecheck_dir="${TYPECHECK_TURNS_DIR:-/tmp}"

_typecheck_push_runs() {
  local pid
  pid="$(cat "$_typecheck_dir/ares-wf-bg-typecheck.lock/pid" 2>/dev/null || true)"
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

_typecheck_is_check() { # $1 = program, the rest = its arguments
  local arg found=
  if [ "$1" = tsc ]; then found=1; fi
  shift
  for arg in "$@"; do
    case "$arg" in
      --watch|--version|-v) return 1 ;;
      # `pnpm -w` before the tsc word means the workspace root, not watch.
      -w) if [ -n "$found" ]; then return 1; fi ;;
      tsc|typecheck|typecheck:*|*/tsc) found=1 ;;
    esac
  done
  [ -n "$found" ]
}

_typecheck_turn() { # $1 = program, the rest = its arguments
  if ! _typecheck_is_check "$@"; then
    command "$@"
    return
  fi
  local rc left slice=0 told= end=$((SECONDS + _typecheck_limit))
  while :; do
    if _typecheck_push_runs; then
      rc=75
    else
      # lockf is a kernel lock: a killed holder frees it, so nothing goes stale.
      # 75 = another check holds the lock. 73 = lockf cannot open the lock file.
      rc=0
      /usr/bin/lockf -k -s -t "$slice" "$_typecheck_dir/agent-typecheck.lock" "$@" || rc=$?
      if [ "$rc" -ne 75 ] && [ "$rc" -ne 73 ]; then return "$rc"; fi
    fi
    left=$((end - SECONDS))
    if [ "$rc" -eq 73 ] || [ "$left" -le 0 ]; then break; fi
    if [ -z "$told" ]; then
      echo "typecheck-turns: another type-check or a push runs. This one waits its turn (${_typecheck_limit} s at most)." >&2
      told=1
    fi
    if _typecheck_push_runs; then sleep 1; fi
    # Wait in short slices, so that a push that starts meanwhile still goes first.
    slice=$((left < 5 ? left : 5))
  done
  echo "typecheck-turns: no turn after $((_typecheck_limit - left)) s. This type-check runs now, without the lock." >&2
  command "$@"
}

# `function` keeps zsh from expanding an alias with the same name.
function pnpm { _typecheck_turn pnpm "$@"; }
function npx { _typecheck_turn npx "$@"; }
function npm { _typecheck_turn npm "$@"; }
function node { _typecheck_turn node "$@"; }
function tsc { _typecheck_turn tsc "$@"; }
