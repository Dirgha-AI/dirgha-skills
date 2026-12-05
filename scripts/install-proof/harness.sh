#!/usr/bin/env bash
# zero-M5-g2-harness-prep: local install-proof harness for the four-harness matrix.
#
# Proves placement + discovery from local bytes only. Standard library /
# coreutils only: no network, no package installs, no npx. The caller supplies
# an already-built multi-agent binary and an already-built Dirgha CLI; this
# script builds neither.
#
# Every leg runs in its own throwaway HOME under one temp root. The real HOME is
# never used for a write. The temp root is removed on exit unless --keep.
#
# Usage:
#   harness.sh --skills-src <dirgha-skills checkout> \
#              --binary <built multi-agent> \
#              --dirgha-cli <path to bin/dirgha.mjs>
#
# Optional: --node <node executable> (default: node), --keep, --help.
#
# Exit codes: 0 all legs pass, 1 at least one FAIL, 2 usage error, 3 unsafe temp path.

set -euo pipefail

SKILL_NAME="multi-agent-coordinator"
EXPECTED_SHA="a89ea33a4d73986f86a4a84ad3ad7849c0c0a9289857cdad70b644b8ac1efb18"

skills_src=""
binary=""
dirgha_cli=""
node_bin="${NODE:-node}"
keep=0

checks=0
failures=0

usage() {
  cat <<'EOF'
Usage: harness.sh --skills-src DIR --binary FILE --dirgha-cli FILE [options]

  --skills-src DIR   dirgha-skills checkout holding skills/multi-agent-coordinator/SKILL.md
  --binary FILE      prebuilt multi-agent binary (this harness never builds it)
  --dirgha-cli FILE  prebuilt dirgha CLI entrypoint (bin/dirgha.mjs)
  --node NAME        node executable to use (default: node)
  --keep             keep the temp HOME tree and print its path
  --help             show this help

The harness writes nothing to the real HOME. Each leg gets its own temp HOME.
Exit 0 only when every named check passes.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --skills-src)   skills_src="${2:-}"; shift 2 ;;
    --binary)       binary="${2:-}"; shift 2 ;;
    --dirgha-cli)   dirgha_cli="${2:-}"; shift 2 ;;
    --node)         node_bin="${2:-}"; shift 2 ;;
    --keep)         keep=1; shift ;;
    -h|--help)      usage; exit 0 ;;
    *)              echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [ -z "$skills_src" ] || [ -z "$binary" ] || [ -z "$dirgha_cli" ]; then
  echo "error: --skills-src, --binary and --dirgha-cli are required" >&2
  usage >&2
  exit 2
fi

if [ ! -d "$skills_src" ]; then
  echo "error: --skills-src is not a directory: $skills_src" >&2
  exit 2
fi

skills_src=$(cd "$skills_src" && pwd)
canonical="$skills_src/skills/$SKILL_NAME/SKILL.md"
if [ ! -f "$canonical" ]; then
  echo "error: canonical skill missing: $canonical" >&2
  exit 2
fi

# Resolve caller-supplied paths before any cd happens.
case "$binary" in
  /*) : ;;
  *) binary="$(pwd)/$binary" ;;
esac
case "$dirgha_cli" in
  /*) : ;;
  *) dirgha_cli="$(pwd)/$dirgha_cli" ;;
esac

file_sha() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    return 1
  fi
}

strip_ansi() {
  sed -e $'s/\x1b\\[[0-9;]*m//g'
}

pass() {
  checks=$((checks + 1))
  printf 'PASS %s\n' "$1"
}

fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL %s\n' "$1"
}

check_file_sha() {
  local leg="$1" file="$2"
  if [ ! -f "$file" ]; then
    fail "$leg placement: missing $file"
    return 1
  fi
  local got
  got=$(file_sha "$file" || true)
  if [ "$got" = "$EXPECTED_SHA" ]; then
    pass "$leg placement: $file"
    pass "$leg sha256: $got"
    return 0
  fi
  fail "$leg sha256: $file is $got, expected $EXPECTED_SHA"
  return 1
}

tmp_root=$(mktemp -d "${TMPDIR:-/tmp}/zero-M5-g2-install-proof.XXXXXX")
tmp_root=$(cd "$tmp_root" && pwd)

cleanup() {
  local rc=$?
  if [ "$keep" -eq 1 ]; then
    printf 'temp root kept: %s\n' "$tmp_root"
  else
    rm -rf "$tmp_root"
    printf 'temp root removed: %s\n' "$tmp_root"
  fi
  exit "$rc"
}
trap cleanup EXIT

real_home="${HOME:-}"
case "$tmp_root" in
  "$real_home"/*)
    echo "refusing to run: temp root $tmp_root is inside real HOME $real_home" >&2
    exit 3
    ;;
esac

canonical_sha=$(file_sha "$canonical" || true)
binary_sha="unavailable"
if [ -f "$binary" ]; then
  binary_sha=$(file_sha "$binary" || true)
fi

printf 'zero-M5-g2 install-proof harness\n'
printf 'host: %s\n' "$(hostname 2>/dev/null || echo unknown)"
printf 'date: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || echo unknown)"
printf 'uname: %s\n' "$(uname -srm 2>/dev/null || echo unknown)"
printf 'skills-src: %s\n' "$skills_src"
printf 'harness sha256: %s\n' "$(file_sha "$0" 2>/dev/null || echo unavailable)"
printf 'canonical: %s\n' "$canonical"
printf 'canonical sha256: %s\n' "$canonical_sha"
printf 'binary: %s\n' "$binary"
printf 'binary sha256: %s\n' "$binary_sha"
printf 'dirgha cli: %s\n' "$dirgha_cli"
printf 'dirgha node: %s\n' "$(env HOME="$tmp_root" "$node_bin" --version 2>/dev/null || echo unavailable)"
printf 'temp root: %s (%s)\n' "$tmp_root" "$(if [ "$keep" -eq 1 ]; then echo keep; else echo cleanup-on-exit; fi)"
printf '\n'

if [ "$canonical_sha" = "$EXPECTED_SHA" ]; then
  pass "canonical skill sha256: $canonical_sha"
else
  fail "canonical skill sha256: $canonical_sha, expected $EXPECTED_SHA (skill bytes must stay frozen)"
fi

if [ -f "$binary" ]; then
  pass "multi-agent binary present: $binary"
else
  fail "multi-agent binary missing: $binary"
fi

printf '\n'

# Leg 1 - OpenCode native host.
if [ -f "$binary" ]; then
  home="$tmp_root/home-opencode"
  mkdir -p "$home"
  if HOME="$home" "$binary" install opencode; then
    pass "opencode install command exit 0"
  else
    fail "opencode install command exited non-zero"
  fi
  check_file_sha "opencode" "$home/.config/opencode/skills/$SKILL_NAME/SKILL.md" || true
else
  fail "opencode leg blocked: no binary"
fi

# Leg 2 - Claude Code native host, separate temp HOME.
if [ -f "$binary" ]; then
  home="$tmp_root/home-claude-code"
  mkdir -p "$home"
  if HOME="$home" "$binary" install claude-code; then
    pass "claude-code install command exit 0"
  else
    fail "claude-code install command exited non-zero"
  fi
  check_file_sha "claude-code" "$home/.claude/skills/$SKILL_NAME/SKILL.md" || true
else
  fail "claude-code leg blocked: no binary"
fi

# Leg 3 - Codex placement via the documented --target override (not a native host).
if [ -f "$binary" ]; then
  home="$tmp_root/home-codex"
  mkdir -p "$home"
  target="$home/.agents/skills/$SKILL_NAME"
  if HOME="$home" "$binary" install opencode --target "$target"; then
    pass "codex --target install command exit 0"
  else
    fail "codex --target install command exited non-zero"
  fi
  check_file_sha "codex" "$target/SKILL.md" || true
else
  fail "codex leg blocked: no binary"
fi

# Leg 4 - Dirgha: manual copy, then real CLI discovery + scanner.
# Run from a neutral cwd: if cwd were the temp HOME, <cwd>/.dirgha/skills would
# classify the same path as a project skill. The brief's leg is user-global
# (HOME=<temp>), so cwd must not contain .dirgha.
home="$tmp_root/home-dirgha"
neutral="$tmp_root/neutral-cwd"
mkdir -p "$home/.dirgha/skills/$SKILL_NAME" "$neutral"
cp "$canonical" "$home/.dirgha/skills/$SKILL_NAME/SKILL.md"
check_file_sha "dirgha" "$home/.dirgha/skills/$SKILL_NAME/SKILL.md" || true

if [ ! -f "$dirgha_cli" ]; then
  fail "dirgha discovery blocked: CLI entrypoint missing: $dirgha_cli"
elif ! command -v "$node_bin" >/dev/null 2>&1; then
  fail "dirgha discovery blocked: node executable not found: $node_bin"
else
  list_out=""
  list_rc=0
  list_out=$(cd "$neutral" && HOME="$home" "$node_bin" "$dirgha_cli" skills list 2>&1) || list_rc=$?
  printf 'dirgha skills list (verbatim, exit %s):\n%s\n' "$list_rc" "$list_out"
  list_plain=$(printf '%s\n' "$list_out" | strip_ansi)
  if [ "$list_rc" -eq 0 ] && printf '%s\n' "$list_plain" | grep -Eq "^[[:space:]]*${SKILL_NAME}[[:space:]]+user([[:space:]]|$)"; then
    pass "dirgha discovery: skills list reports $SKILL_NAME [user]"
  else
    fail "dirgha discovery: skills list did not report $SKILL_NAME [user] (exit $list_rc)"
  fi

  audit_out=""
  audit_rc=0
  audit_out=$(cd "$neutral" && HOME="$home" "$node_bin" "$dirgha_cli" skills audit "$SKILL_NAME" 2>&1) || audit_rc=$?
  printf 'dirgha skills audit (verbatim, exit %s):\n%s\n' "$audit_rc" "$audit_out"
  audit_plain=$(printf '%s\n' "$audit_out" | strip_ansi)
  if [ "$audit_rc" -eq 0 ] && printf '%s\n' "$audit_plain" | grep -Eq "^(allow|warn)[[:space:]]+${SKILL_NAME}([[:space:]]|$)"; then
    verdict=$(printf '%s\n' "$audit_plain" | awk -v n="$SKILL_NAME" '$2 == n { print $1; exit }')
    pass "dirgha scanner: verdict ${verdict:-allow-or-warn} (not a refusal)"
  else
    fail "dirgha scanner: audit did not allow/warn $SKILL_NAME (exit $audit_rc); refusal reported verbatim above"
  fi
fi

printf '\n'
if [ "$failures" -eq 0 ]; then
  printf 'RESULT: PASS (%s checks, 0 failures)\n' "$checks"
  exit 0
fi
printf 'RESULT: FAIL (%s checks, %s failures)\n' "$checks" "$failures"
exit 1
