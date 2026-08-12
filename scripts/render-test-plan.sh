#!/usr/bin/env bash
# render-test-plan.sh — render a YAML test case file (schema v1.0) as
# human-readable markdown to stdout.
#
# Source-of-truth: docs/decisions/adr-0018-test-framework-prototype-canonicalization.md §7.
#
# Requires: yq v4+ (https://github.com/mikefarah/yq).
#
# Usage:
#   scripts/render-test-plan.sh <yaml-file>
#
# Read-only — does not write any files. Pipe to a file or pager to view.

set -euo pipefail

SCRIPT_NAME=$(basename "$0")

usage() {
  cat <<EOF
${SCRIPT_NAME} — render YAML test case file as markdown.

Usage:
  ${SCRIPT_NAME} <yaml-file>

Output: markdown to stdout. Sections:
  - Header (id, title, kind)
  - Sources
  - Coverage matrix table
  - Cases (id, layer, behavior, preconditions, steps, expected)
  - Negative cases
  - Residual cases
EOF
}

die() {
  printf '%s: %s\n' "$SCRIPT_NAME" "$*" >&2
  exit 1
}

if [ "$#" -eq 0 ]; then
  usage
  exit 1
fi

case "$1" in
  --help|-h)
    usage
    exit 0
    ;;
esac

FILE=$1
[ -f "$FILE" ] || die "file not found: $FILE"

command -v yq >/dev/null 2>&1 || die "yq not found in PATH (require v4+)"

yq eval '.' "$FILE" >/dev/null 2>&1 || die "$FILE is not valid YAML"

# ---- Convenience field readers (return empty string for null). ----

yqs() {
  # yq scalar — print empty string if null/absent.
  local val
  val=$(yq eval "$1 // \"\"" "$FILE" 2>/dev/null)
  [ "$val" = "null" ] && val=""
  printf '%s' "$val"
}

yqn() {
  # yq length — print 0 if null/absent.
  yq eval "($1 // []) | length" "$FILE" 2>/dev/null
}

# ---- Header ----

ID=$(yqs '.id')
TITLE=$(yqs '.title')
KIND=$(yqs '.kind')
SCHEMA_VERSION=$(yqs '.schema_version')
GENERATED_BY=$(yqs '.generated_by')
GENERATED_AT=$(yqs '.generated_at')
LAST_REVIEWED_BY=$(yqs '.last_reviewed_by')
LAST_REVIEWED_AT=$(yqs '.last_reviewed_at')

printf '# %s — %s\n\n' "$ID" "$TITLE"
printf '| Field | Value |\n|---|---|\n'
printf '| kind | %s |\n' "$KIND"
printf '| schema_version | %s |\n' "$SCHEMA_VERSION"
printf '| generated_by | %s |\n' "${GENERATED_BY:--}"
printf '| generated_at | %s |\n' "${GENERATED_AT:--}"
[ -n "$LAST_REVIEWED_BY" ] && printf '| last_reviewed_by | %s |\n' "$LAST_REVIEWED_BY"
[ -n "$LAST_REVIEWED_AT" ] && printf '| last_reviewed_at | %s |\n' "$LAST_REVIEWED_AT"
printf '\n'

# ---- Sources ----

printf '## Sources\n\n'
US=$(yqs '.sources.user_story')
AC=$(yqs '.sources.acceptance_checklist')
HLD=$(yqs '.sources.hld')
CR=$(yqs '.sources.change_request')
[ -n "$US" ]  && printf '- user_story: `%s`\n' "$US"
[ -n "$AC" ]  && printf '- acceptance_checklist: `%s`\n' "$AC"
[ -n "$HLD" ] && printf '- hld: `%s`\n' "$HLD"
[ -n "$CR" ]  && printf '- change_request: `%s`\n' "$CR"
printf '\n'

# ---- Features (for kind=scope) ----

FEAT_COUNT=$(yqn '.features')
if [ "$KIND" = "scope" ] && [ "${FEAT_COUNT:-0}" -gt 0 ]; then
  printf '## Features in scope\n\n'
  yq eval '.features[]' "$FILE" 2>/dev/null | sed 's/^/- /'
  printf '\n'
fi

# ---- Coverage matrix ----

CM_COUNT=$(yqn '.coverage_matrix')
if [ "${CM_COUNT:-0}" -gt 0 ]; then
  printf '## Coverage matrix\n\n'
  printf '| AC | Checklist item | Case IDs | Status | Residual reason |\n'
  printf '|---|---|---|---|---|\n'
  local_i=0
  while [ "$local_i" -lt "$CM_COUNT" ]; do
    AC_ID=$(yqs ".coverage_matrix[$local_i].ac")
    CI=$(yqs ".coverage_matrix[$local_i].checklist_item")
    CIDS=$(yq eval ".coverage_matrix[$local_i].case_ids[]?" "$FILE" 2>/dev/null | paste -sd, - || true)
    STATUS=$(yqs ".coverage_matrix[$local_i].status")
    RR=$(yqs ".coverage_matrix[$local_i].residual_reason")
    printf '| %s | %s | %s | %s | %s |\n' \
      "${AC_ID:--}" "${CI:--}" "${CIDS:--}" "${STATUS:--}" "${RR:--}"
    local_i=$((local_i+1))
  done
  printf '\n'
fi

# ---- Helper to render one case array section ----
render_case_section() {
  local section_path=$1
  local heading=$2
  local count
  count=$(yqn "$section_path")
  if [ "${count:-0}" -eq 0 ]; then
    return
  fi
  printf '## %s\n\n' "$heading"
  local k=0
  while [ "$k" -lt "$count" ]; do
    local CID CTITLE CLAYER CPRIO CBEH CTM CMA_AC CMA_CI CPRE CSTEPS CEXP CEVID CNOTES ASR
    CID=$(yqs "${section_path}[$k].id")
    CTITLE=$(yqs "${section_path}[$k].title")
    CLAYER=$(yqs "${section_path}[$k].layer")
    CPRIO=$(yqs "${section_path}[$k].priority")
    CBEH=$(yqs "${section_path}[$k].behavior")
    CTM=$(yqs "${section_path}[$k].test_method")
    CMA_AC=$(yqs "${section_path}[$k].maps_to.ac")
    CMA_CI=$(yqs "${section_path}[$k].maps_to.checklist_item")
    CPRE=$(yqs "${section_path}[$k].preconditions")
    CSTEPS=$(yqs "${section_path}[$k].steps")
    CEXP=$(yqs "${section_path}[$k].expected")
    CEVID=$(yqs "${section_path}[$k].evidence")
    CNOTES=$(yqs "${section_path}[$k].notes")
    ASR=$(yq eval "(${section_path}[$k].acceptance_step_refs // [])[]" "$FILE" 2>/dev/null | paste -sd, - || true)

    printf '### %s — %s\n\n' "$CID" "$CTITLE"
    printf '| Field | Value |\n|---|---|\n'
    printf '| layer | %s |\n' "${CLAYER:--}"
    printf '| priority | %s |\n' "${CPRIO:--}"
    printf '| behavior | %s |\n' "${CBEH:--}"
    printf '| maps_to | ac=%s, checklist_item=%s |\n' "${CMA_AC:--}" "${CMA_CI:--}"
    [ -n "$ASR" ] && printf '| acceptance_step_refs | %s |\n' "$ASR"
    [ -n "$CTM" ] && printf '| test_method | `%s` |\n' "$CTM"
    printf '\n'
    if [ -n "$CPRE" ]; then
      printf '**Preconditions**\n\n```\n%s\n```\n\n' "$CPRE"
    fi
    if [ -n "$CSTEPS" ]; then
      printf '**Steps**\n\n```\n%s\n```\n\n' "$CSTEPS"
    fi
    if [ -n "$CEXP" ]; then
      printf '**Expected**\n\n```\n%s\n```\n\n' "$CEXP"
    fi
    if [ -n "$CEVID" ]; then
      printf '**Evidence**: %s\n\n' "$CEVID"
    fi
    if [ -n "$CNOTES" ]; then
      printf '**Notes**: %s\n\n' "$CNOTES"
    fi
    k=$((k+1))
  done
}

# ---- Cases / Negative / Residual ----

render_case_section '.cases' 'Cases'
render_case_section '.negative_cases' 'Negative cases'

RC_COUNT=$(yqn '.residual_cases')
if [ "${RC_COUNT:-0}" -gt 0 ]; then
  printf '## Residual cases\n\n'
  printf '| ID | Title | Reason | Risk | Mitigation | Track in |\n'
  printf '|---|---|---|---|---|---|\n'
  r=0
  while [ "$r" -lt "$RC_COUNT" ]; do
    RID=$(yqs ".residual_cases[$r].id")
    RTITLE=$(yqs ".residual_cases[$r].title")
    REASON=$(yqs ".residual_cases[$r].reason")
    RISK=$(yqs ".residual_cases[$r].risk")
    MIT=$(yqs ".residual_cases[$r].mitigation")
    TIN=$(yqs ".residual_cases[$r].track_in")
    printf '| %s | %s | %s | %s | %s | %s |\n' \
      "${RID:--}" "${RTITLE:--}" "${REASON:--}" "${RISK:--}" "${MIT:--}" "${TIN:--}"
    r=$((r+1))
  done
  printf '\n'
fi
