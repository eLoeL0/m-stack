#!/bin/bash
# Read-only access to the Hetzner box (148.251.44.100) for agents.
# Every verb only READS. SQL runs inside BEGIN READ ONLY … ROLLBACK with a statement timeout,
# and text that could escape that (psql meta-commands, COPY … PROGRAM, transaction control,
# read_only overrides, admin functions) is refused before anything is sent.
# Since 08.11.2026 (LR-723) SQL runs as the non-superuser PG role `marti`: no AML table, no secret
# column. File verbs refuse the PG data files, the PG log, accounts dumps and /proc.
#
#   box-read.sh sql  <file.sql> [db]          SQL file → READ ONLY transaction (db default: bindex)
#   box-read.sh sqlc "<SQL>" [db]             same, inline SQL
#   box-read.sh cat  <path>                   whole file
#   box-read.sh tail <path> [lines]           last N lines (default 60)
#   box-read.sh head <path> [lines]           first N lines (default 60)
#   box-read.sh grep <regex> <path> [maxhits] grep -E -n (default 200 hits)
#   box-read.sh ls   <path>                   ls -la (globs allowed inside the path)
#   box-read.sh md5  <path> [path…]           md5sum
#   box-read.sh timers                        systemctl list-timers --all
#   box-read.sh status <unit>                 systemctl status <unit> (no pager)
#   box-read.sh journal <unit> [lines]        journalctl -u <unit> -n N
#   box-read.sh crontab <user>                crontab -l -u <user>
#   box-read.sh ps <pattern>                  pgrep -af <pattern>
#   box-read.sh df                            df -h
set -euo pipefail

BOX="${BOX_READ_HOST:-marti@148.251.44.100}"
SSH=(ssh -o ConnectTimeout=15 -o BatchMode=yes "$BOX")

die() { echo "box-read: $*" >&2; exit 2; }

# Paths: absolute, no shell metacharacters except glob * ? [ ].
# Secret files: 06.11.2026 a `grep` of /etc/pgbackrest/pgbackrest.conf printed the repo2 cipher pass.
# check_path <path> <verb> [grep pattern]
check_path() {
  local p="$1" verb="${2:-cat}" pat="${3:-}"
  [[ "$p" == /* ]] || die "path must be absolute: $p"
  local re='^[][A-Za-z0-9_./*?@+:,=-]+$'
  [[ "$p" =~ $re ]] || die "path has forbidden characters: $p"
  [[ "$p" != *..* ]] || die "no '..' in paths"
  local dir="${p%/*}"
  [[ "$dir" != *[\*\?\[]* ]] || die "a glob is allowed only in the last path part: $p"
  case "$p" in
    /etc/*[\*\?\[]*|/root/*[\*\?\[]*|/tmp/*[\*\?\[]*|/var/tmp/*[\*\?\[]*) die "no globs under /etc, /root, /tmp or /var/tmp: $p" ;;
  esac
  [ "$verb" = ls ] || [ "$verb" = md5 ] || case "$p" in
    /etc/shadow*|/etc/gshadow*|/root/.ssh*|*/.ssh/*|*id_rsa*|*id_ed25519*|*pgbackrest*|*.pgpass*|*/ssl/private*|*.pem|*.key|*.p12|*cipher*|*credential*|*secret*|*/.netrc|*/.git-credentials|*/.aws/*|*/.config/rclone*|*.env)
      die "secret path refused: $p" ;;
    # LR-723 (08.11.2026): the PG data files, the PG log, accounts dumps and process environments hold AML
    # client data or the passwords that reach it. The SQL role cannot read AML tables, so neither may a file verb.
    /var/lib/postgresql/*|/var/log/postgresql/*|/tmp/bindex-accounts-*|/var/tmp/*|/proc/*|/home/postgres/*)
      die "database files, logs, dumps and process environments are refused (LR-723): $p" ;;
  esac
  case "$p" in
    */.env|*/.env.*|*/.env*.local)
      [ "$verb" = ls ] || [ "$verb" = md5 ] && return 0
      [ "$verb" = grep ] || die "env file: only ls, md5 or grep for one plain variable name: $p"
      [[ "$pat" =~ ^\^?[A-Z][A-Z0-9_]*=?$ ]] || die "env file grep needs one plain variable name: $pat"
      [[ "$pat" =~ (SECRET|KEY|TOKEN|PASS|PWD|URL|DSN|AUTH|PRIVATE|CREDENTIAL|CIPHER) ]] && die "env variable looks secret: $pat"
      ;;
  esac
  return 0
}
check_num() { [[ "$1" =~ ^[0-9]{1,6}$ ]] || die "not a number: $1"; }
check_word() { [[ "$1" =~ ^[A-Za-z0-9_.@:-]+$ ]] || die "bad name: $1"; }

check_sql() {
  local sql="$1" lc
  lc="$(printf '%s' "$sql" | tr '[:upper:]' '[:lower:]')"
  [[ "$sql" != *\\* ]] || die "backslash (psql meta-command) refused"
  local pat
  for pat in \
    '\bprogram\b' '\bcommit\b' '\brollback\b' '\bbegin\b' '\bstart[[:space:]]+transaction\b' \
    '\babort\b' '\bend[[:space:]]*(;|$)' '\bsavepoint\b' '\bprepare[[:space:]]+transaction\b' \
    'read_only' 'session[[:space:]]+characteristics' '\breset\b' '\bset[[:space:]]+role\b' \
    '\bset[[:space:]]+session[[:space:]]+authorization\b' '\bdo[[:space:]]' '\bcall\b' \
    'pg_terminate_backend' 'pg_cancel_backend' 'pg_reload_conf' 'pg_rotate_logfile' 'pg_promote' \
    'pg_switch_wal' 'pg_create_restore_point' 'lo_import' 'lo_export' 'lo_unlink' 'dblink' \
    'set_config' 'pg_advisory' 'pg_file_write' 'pg_logical_emit' '\bvacuum\b' '\banalyze\b' \
    '\bcluster\b' '\breindex\b' '\bcheckpoint\b' '\blisten\b' '\bnotify\b' '\bunlisten\b' \
    '\bload\b' '\bcopy\b.*\bfrom\b'; do
    if printf '%s' "$lc" | grep -Eq "$pat"; then die "SQL refused (matches /$pat/)"; fi
  done
}

run_sql() {
  local sql="$1" db="${2:-bindex}"
  check_word "$db"
  check_sql "$sql"
  local wrapped
  wrapped=$(printf "SET statement_timeout = '20s';\nBEGIN READ ONLY;\n%s\n;\nROLLBACK;\n" "$sql")
  # LR-723 (08.11.2026): runs as the PG role `marti` (peer auth on the local socket), never as postgres.
  # The role reads the registry and the accounts tables, but no AML table and no secret column
  # (ops/hetzner/sql/2026-11-08-lr723-agent-read-role.sql in the ares repo).
  printf '%s' "$wrapped" | "${SSH[@]}" "psql -X -q -d $(printf %q "$db") -v ON_ERROR_STOP=1 -A -F ' | ' -P footer=off -f -"
}

# Masks a password inside a connection URL or a NAME=value secret before it reaches the terminal.
mask() { sed -E 's#(postgres(ql)?://[^:/@[:space:]]+:)[^@[:space:]]+@#\1***@#g; s#(([A-Z_]*(PASSWORD|PASSWD|SECRET|TOKEN)[A-Z_]*)=)[^[:space:]]+#\1***#g'; }

verb="${1:-}"; shift || true
case "$verb" in
  sql)
    [ $# -ge 1 ] || die "usage: sql <file.sql> [db]"
    [ -f "$1" ] || die "no such local file: $1"
    run_sql "$(cat "$1")" "${2:-bindex}" ;;
  sqlc)
    [ $# -ge 1 ] || die "usage: sqlc \"<SQL>\" [db]"
    run_sql "$1" "${2:-bindex}" ;;
  cat)
    check_path "$1" cat; "${SSH[@]}" "sudo bash -c $(printf %q "cat $1")" | mask ;;
  tail|head)
    check_path "$1" "$verb"; n="${2:-60}"; check_num "$n"
    "${SSH[@]}" "sudo bash -c $(printf %q "$verb -n $n $1")" | mask ;;
  grep)
    [ $# -ge 2 ] || die "usage: grep <regex> <path> [maxhits]"
    check_path "$2" grep "$1"; m="${3:-200}"; check_num "$m"
    { "${SSH[@]}" "sudo bash -c $(printf %q "grep -E -n -m $m -e $(printf %q "$1") $2")" || true; } | mask ;;
  ls)
    check_path "$1" ls; "${SSH[@]}" "sudo bash -c $(printf %q "ls -la $1")" ;;
  md5)
    [ $# -ge 1 ] || die "usage: md5 <path> [path…]"
    for p in "$@"; do check_path "$p" md5; done
    "${SSH[@]}" "sudo bash -c $(printf %q "md5sum $*")" ;;
  timers)
    "${SSH[@]}" "systemctl list-timers --all --no-pager" ;;
  status)
    check_word "$1"; "${SSH[@]}" "systemctl status --no-pager $(printf %q "$1")" || true ;;
  journal)
    check_word "$1"; n="${2:-50}"; check_num "$n"
    [[ "$1" != postgresql* ]] || die "the PostgreSQL journal is refused (LR-723): $1"
    "${SSH[@]}" "sudo journalctl --no-pager -u $(printf %q "$1") -n $n" | mask ;;
  crontab)
    check_word "$1"; "${SSH[@]}" "sudo crontab -l -u $(printf %q "$1")" ;;
  ps)
    check_word "$1"; "${SSH[@]}" "pgrep -af $(printf %q "$1")" || true ;;
  df)
    "${SSH[@]}" "df -h" ;;
  *)
    sed -n '2,25p' "$0"; exit 2 ;;
esac
