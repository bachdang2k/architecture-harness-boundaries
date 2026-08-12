#!/usr/bin/env bash
# check-test-coverage.sh — validate YAML test case coverage vs src/test/java DisplayNames.
#
# Java-stack specific (hardcodes src/test/java + @DisplayName JUnit pattern). Go/Next.js
# equivalents live under scripts/golang/ and scripts/nextjs/ respectively — port này chỉ
# đã được kiểm chứng qua port thật cho Java (xem docs/agent/java-kb/README.md).
#
# Requires: yq v4+ (https://github.com/mikefarah/yq), bash 4+, grep, awk, find.
#
# Modes:
#   (default)            Full coverage check across docs/test-cases/*.yaml + src/test/java.
#   --schema-only FILE   Validate schema of a single YAML test case file only.
#   --check-generic      Grep template files and shared scripts for hardcoded
#                        boundary identifiers (the lowercase/uppercase boundary
#                        code and the repository basename). Opt-in until
#                        packaging stabilizes.
#   --self-test          Run validator against a minimal handcrafted YAML sample
#                        (inline) and template files; expect schema OK.
#   --help               Show usage.
#
# Exit codes:
#   0 — full coverage, no warnings.
#   1 — schema invalid, missing TC test_method (empty/null), invalid risk value,
#       high-risk AC deferred (risk-gate), malformed br_matrix/contract_matrix
#       entry, or generic-check failure (--check-generic). Genuine tooling/coverage faults.
#   2 — non-blocking warnings only: legacy TC-FEAT-*.md detected, one or more
#       active cases carry test_method=TBD (intentional "not yet bound" markers
#       awaiting designer/regen), and/or medium/low-risk AC deferred (risk-gate warn).
#       block_errors is 0 in this case.
#
# Schema: v1.1 adds coverage_matrix[].risk (high|medium|low; missing → default
#   medium, backward-compat), br_matrix[] / contract_matrix[] traceability
#   namespaces (TC-RULE-* / TC-CONTRACT-*). v1.0 files remain valid.

set -euo pipefail

# ----------------------------------------------------------------------------
# Setup: colors, paths, globals.
# ----------------------------------------------------------------------------

SCRIPT_NAME=$(basename "$0")
REPO_ROOT=$(cd "$(dirname "$0")/../.." && pwd)

if [ -t 1 ] && command -v tput >/dev/null 2>&1 && tput setaf 1 >/dev/null 2>&1; then
  C_RED=$(tput setaf 1)
  C_GREEN=$(tput setaf 2)
  C_YELLOW=$(tput setaf 3)
  C_BLUE=$(tput setaf 4)
  C_BOLD=$(tput bold)
  C_RESET=$(tput sgr0)
else
  C_RED=""; C_GREEN=""; C_YELLOW=""; C_BLUE=""; C_BOLD=""; C_RESET=""
fi

TC_DIR="docs/test-cases"
TEST_SRC_DIR="src/test/java"
REPORT_DIR="docs/test-reports"
FEATURE_LIST="feature_list.json"

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------

usage() {
  cat <<EOF
${C_BOLD}${SCRIPT_NAME}${C_RESET} — YAML test case coverage validator (Java stack).

Usage:
  ${SCRIPT_NAME}                       Run full coverage check.
  ${SCRIPT_NAME} --schema-only FILE    Validate schema of one YAML file.
  ${SCRIPT_NAME} --check-generic       Scan template/shared scripts for hardcoded boundary names.
  ${SCRIPT_NAME} --self-test           Run smoke test against templates + inline sample.
  ${SCRIPT_NAME} --help                Show this help.

Exit codes:
  0  full coverage, no warnings
  1  schema invalid / missing TC method / generic-check failed
  2  legacy markdown TC file detected (warn, non-blocking)

Outputs:
  Per-YAML coverage report (Markdown) written to ${REPORT_DIR}/coverage-<scope-or-feature>.md
EOF
}

log_info()  { printf '%s\n' "${C_BLUE}[info]${C_RESET}  $*"; }
log_ok()    { printf '%s\n' "${C_GREEN}[ ok ]${C_RESET}  $*"; }
log_warn()  { printf '%s\n' "${C_YELLOW}[warn]${C_RESET}  $*" >&2; }
log_fail()  { printf '%s\n' "${C_RED}[fail]${C_RESET}  $*" >&2; }

die() {
  log_fail "$*"
  exit 1
}

require_yq() {
  if ! command -v yq >/dev/null 2>&1; then
    die "yq not found in PATH (require v4+: https://github.com/mikefarah/yq)"
  fi
  local ver
  ver=$(yq --version 2>&1 | head -1)
  case "$ver" in
    *"version v4"*|*"version 4."*) ;;
    *) log_warn "yq version may be < v4 ('${ver}'); script expects v4 syntax" ;;
  esac
}

# Derive boundary code dynamically from settings.gradle, build.gradle, or repo dir.
# Result is lowercase; UPPER derived by tr '[:lower:]' '[:upper:]'.
detect_service_code() {
  local code=""
  if [ -f "${REPO_ROOT}/settings.gradle" ]; then
    code=$(grep -E "^rootProject.name" "${REPO_ROOT}/settings.gradle" 2>/dev/null \
      | sed -E "s/.*=[[:space:]]*['\"]([^'\"]+)['\"].*/\1/" | head -1 || true)
  fi
  if [ -z "$code" ] && [ -f "${REPO_ROOT}/settings.gradle.kts" ]; then
    code=$(grep -E "^rootProject.name" "${REPO_ROOT}/settings.gradle.kts" 2>/dev/null \
      | sed -E "s/.*=[[:space:]]*\"([^\"]+)\".*/\1/" | head -1 || true)
  fi
  if [ -z "$code" ]; then
    code=$(basename "${REPO_ROOT}")
  fi
  printf '%s' "$code" | tr '[:upper:]' '[:lower:]'
}

# ----------------------------------------------------------------------------
# Validate a traceability matrix (br_matrix | contract_matrix).
# Optional section — only validated when present. Each entry must carry the
# id field (br|contract), a non-empty case_ids[], and status ∈ {covered,residual}.
# Echoes the error count to stdout; logs detail to stderr (so callers can sum it).
# ----------------------------------------------------------------------------

validate_trace_matrix() {
  local file=$1 path=$2 idfield=$3
  local errs=0 mcount m
  mcount=$(yq eval "(.${path} // []) | length" "$file")
  m=0
  while [ "$m" -lt "$mcount" ]; do
    local key cids st
    key=$(yq eval ".${path}[$m].${idfield} // \"\"" "$file")
    cids=$(yq eval "(.${path}[$m].case_ids // []) | length" "$file")
    st=$(yq eval ".${path}[$m].status // \"\"" "$file")
    if [ -z "$key" ] || [ "$key" = "null" ]; then
      log_fail "schema: $file ${path}[$m] missing ${idfield}"; errs=$((errs+1))
    fi
    if [ "$cids" = "0" ]; then
      log_fail "schema: $file ${path}[$m] (${idfield}=$key) has empty case_ids"; errs=$((errs+1))
    fi
    case "$st" in
      covered|residual) ;;
      *) log_fail "schema: $file ${path}[$m] (${idfield}=$key) invalid/missing status='$st' (expect covered|residual)"; errs=$((errs+1)) ;;
    esac
    m=$((m+1))
  done
  printf '%s' "$errs"
}

# ----------------------------------------------------------------------------
# Schema validator: validate one YAML file against schema v1.1.
# Sets shell var SCHEMA_ERRORS=N on return.
# ----------------------------------------------------------------------------

schema_validate_file() {
  local file=$1
  local errors=0

  if [ ! -f "$file" ]; then
    log_fail "schema: file not found: $file"
    SCHEMA_ERRORS=1
    return
  fi

  if ! yq eval '.' "$file" >/dev/null 2>&1; then
    log_fail "schema: $file is not valid YAML"
    SCHEMA_ERRORS=1
    return
  fi

  local schema_version kind id title features_count cases_count
  schema_version=$(yq eval '.schema_version // ""' "$file")
  kind=$(yq eval '.kind // ""' "$file")
  id=$(yq eval '.id // ""' "$file")
  title=$(yq eval '.title // ""' "$file")

  case "$schema_version" in
    "1"|"1.0"|"1."*) ;;
    "") log_fail "schema: $file missing schema_version"; errors=$((errors+1)) ;;
    *) log_fail "schema: $file unsupported schema_version='$schema_version' (expect major 1)"; errors=$((errors+1)) ;;
  esac

  case "$kind" in
    feature|scope) ;;
    "") log_fail "schema: $file missing kind"; errors=$((errors+1)) ;;
    *) log_fail "schema: $file invalid kind='$kind' (expect feature|scope)"; errors=$((errors+1)) ;;
  esac

  if [ -z "$id" ] || [ "$id" = "null" ]; then
    log_fail "schema: $file missing id"
    errors=$((errors+1))
  else
    case "$kind" in
      feature)
        if ! printf '%s' "$id" | grep -Eq '^FEAT-[A-Z]+(-[A-Z]+)*-[0-9]+$'; then
          log_fail "schema: $file id='$id' does not match FEAT-<PREFIX>-NNN pattern"
          errors=$((errors+1))
        fi
        ;;
      scope)
        if ! printf '%s' "$id" | grep -Eq '^[A-Z]+(-[A-Z]+)+$'; then
          log_fail "schema: $file id='$id' does not match <PREFIX>-<NAME> pattern"
          errors=$((errors+1))
        fi
        ;;
    esac
  fi

  if [ -z "$title" ] || [ "$title" = "null" ]; then
    log_fail "schema: $file missing or empty title"
    errors=$((errors+1))
  fi

  # sources.feat required (this ADLC — design/product/feats/, not docs/product-specs)
  local feat_source
  feat_source=$(yq eval '.sources.feat // ""' "$file")
  if [ -z "$feat_source" ] || [ "$feat_source" = "null" ]; then
    log_fail "schema: $file missing sources.feat"
    errors=$((errors+1))
  fi

  # kind=scope: features non-empty
  if [ "$kind" = "scope" ]; then
    features_count=$(yq eval '.features | length' "$file")
    if [ "$features_count" = "0" ] || [ "$features_count" = "null" ]; then
      log_fail "schema: $file kind=scope but features[] is empty"
      errors=$((errors+1))
    fi
  fi

  # cases[] required (at least one)
  cases_count=$(yq eval '(.cases // []) | length' "$file")
  if [ "$cases_count" = "0" ]; then
    # allow zero only if residual_cases present
    local residual_count
    residual_count=$(yq eval '(.residual_cases // []) | length' "$file")
    if [ "$residual_count" = "0" ]; then
      log_fail "schema: $file has no cases[] and no residual_cases[]"
      errors=$((errors+1))
    fi
  fi

  # Per-case validation: id uniqueness, required fields.
  local case_ids
  case_ids=$(yq eval '
    [(.cases // [])[].id, (.negative_cases // [])[].id, (.residual_cases // [])[].id]
    | .[] // ""' "$file" 2>/dev/null || true)

  if [ -n "$case_ids" ]; then
    local dupes
    dupes=$(printf '%s\n' "$case_ids" | sort | uniq -d | grep -v '^$' || true)
    if [ -n "$dupes" ]; then
      log_fail "schema: $file has duplicate case ids:"
      printf '%s\n' "$dupes" | sed 's/^/         /' >&2
      errors=$((errors+1))
    fi
  fi

  # cases[] must have layer, priority, behavior, acceptance_step_refs, test_method.
  local i case_count
  case_count=$(yq eval '(.cases // []) | length' "$file")
  i=0
  while [ "$i" -lt "$case_count" ]; do
    local cid layer prio behavior asr tm
    cid=$(yq eval ".cases[$i].id // \"\"" "$file")
    layer=$(yq eval ".cases[$i].layer // \"\"" "$file")
    prio=$(yq eval ".cases[$i].priority // \"\"" "$file")
    behavior=$(yq eval ".cases[$i].behavior // \"\"" "$file")
    asr=$(yq eval "(.cases[$i].acceptance_step_refs // []) | length" "$file")
    tm=$(yq eval ".cases[$i].test_method // \"\"" "$file")

    [ -n "$cid" ] && [ "$cid" != "null" ] || { log_fail "schema: $file cases[$i] missing id"; errors=$((errors+1)); }
    [ -n "$layer" ] && [ "$layer" != "null" ] || { log_fail "schema: $file cases[$i].id=$cid missing layer"; errors=$((errors+1)); }
    [ -n "$prio" ] && [ "$prio" != "null" ] || { log_fail "schema: $file cases[$i].id=$cid missing priority"; errors=$((errors+1)); }
    [ -n "$behavior" ] && [ "$behavior" != "null" ] || { log_fail "schema: $file cases[$i].id=$cid missing behavior"; errors=$((errors+1)); }
    case "$behavior" in
      unchanged|new|deprecated|"") ;;
      *) log_fail "schema: $file cases[$i].id=$cid invalid behavior='$behavior'"; errors=$((errors+1)) ;;
    esac
    if [ "$asr" = "0" ]; then
      log_fail "schema: $file cases[$i].id=$cid acceptance_step_refs is empty"
      errors=$((errors+1))
    fi
    if [ -z "$tm" ] || [ "$tm" = "null" ]; then
      log_fail "schema: $file cases[$i].id=$cid missing test_method (non-residual case)"
      errors=$((errors+1))
    fi
    i=$((i+1))
  done

  # residual_cases[] must have reason, risk, mitigation, track_in.
  local r residual_count
  residual_count=$(yq eval '(.residual_cases // []) | length' "$file")
  r=0
  while [ "$r" -lt "$residual_count" ]; do
    local rid reason risk mitigation track_in
    rid=$(yq eval ".residual_cases[$r].id // \"\"" "$file")
    reason=$(yq eval ".residual_cases[$r].reason // \"\"" "$file")
    risk=$(yq eval ".residual_cases[$r].risk // \"\"" "$file")
    mitigation=$(yq eval ".residual_cases[$r].mitigation // \"\"" "$file")
    track_in=$(yq eval ".residual_cases[$r].track_in // \"\"" "$file")
    for field_pair in "reason:$reason" "risk:$risk" "mitigation:$mitigation" "track_in:$track_in"; do
      local fname fval
      fname=${field_pair%%:*}
      fval=${field_pair#*:}
      if [ -z "$fval" ] || [ "$fval" = "null" ]; then
        log_fail "schema: $file residual_cases[$r].id=$rid missing ${fname}"
        errors=$((errors+1))
      fi
    done
    r=$((r+1))
  done

  # ---- coverage_matrix[].risk validation + risk-tiered gate ----
  # risk enum (high|medium|low); missing → default medium (backward-compat, no error).
  # Gate: a high-risk AC declared status=residual (deferred) is a BLOCK error;
  # medium/low residual only warns (defer allowed with justification).
  local cm_count c
  cm_count=$(yq eval '(.coverage_matrix // []) | length' "$file")
  c=0
  while [ "$c" -lt "$cm_count" ]; do
    local ac risk status
    ac=$(yq eval ".coverage_matrix[$c].ac // \"\"" "$file")
    risk=$(yq eval ".coverage_matrix[$c].risk // \"\"" "$file")
    status=$(yq eval ".coverage_matrix[$c].status // \"covered\"" "$file")
    if [ -z "$risk" ] || [ "$risk" = "null" ]; then
      risk="medium"   # backward-compat default
    fi
    case "$risk" in
      high|medium|low) ;;
      *) log_fail "schema: $file coverage_matrix[$c] (ac=$ac) invalid risk='$risk' (expect high|medium|low)"; errors=$((errors+1)); risk="medium" ;;
    esac
    if [ "$status" = "residual" ]; then
      if [ "$risk" = "high" ]; then
        log_fail "risk-gate: $file ac=$ac is risk=high but status=residual — high-risk AC must be covered"
        errors=$((errors+1))
      else
        log_warn "risk-gate: $file ac=$ac risk=$risk deferred (status=residual) — ensure residual_reason justifies"
      fi
    fi
    c=$((c+1))
  done

  # ---- br_matrix / contract_matrix structural validation ----
  local _bm_err _cm_err
  _bm_err=$(validate_trace_matrix "$file" "br_matrix" "br")
  _cm_err=$(validate_trace_matrix "$file" "contract_matrix" "contract")
  errors=$((errors + _bm_err + _cm_err))

  SCHEMA_ERRORS=$errors
}

# ----------------------------------------------------------------------------
# Collect TC-IDs (cases[] + negative_cases[]) that have test_method set,
# and TC-IDs in residual_cases[] (exempt from test_method check).
# Writes to stdout as: <kind>\t<tc_id>\t<test_method>
#   kind = active | residual
# ----------------------------------------------------------------------------

collect_yaml_tc_ids() {
  local file=$1
  yq eval '
    ((.cases // []) + (.negative_cases // []))
    | .[]
    | "active\t" + (.id // "") + "\t" + (.test_method // "")
  ' "$file" 2>/dev/null
  yq eval '
    (.residual_cases // [])
    | .[]
    | "residual\t" + (.id // "") + "\t" + (.test_method // "")
  ' "$file" 2>/dev/null
}

# ----------------------------------------------------------------------------
# Collect TC-IDs referenced in src/test/java via @DisplayName("TC-...").
# ----------------------------------------------------------------------------

collect_src_tc_ids() {
  if [ ! -d "$TEST_SRC_DIR" ]; then
    return
  fi
  # Extract EVERY TC-ID token inside each @DisplayName string, not just the first.
  # A single method may be dual-mapped, e.g.
  #   @DisplayName("TC-FEAT-EXAMPLE-001-006 + TC-FEAT-EXAMPLE-001-202 — Skip ...")
  # so we capture the whole quoted display name then pull all TC-* tokens out.
  grep -rhoE '@DisplayName\("[^"]*"' "$TEST_SRC_DIR" 2>/dev/null \
    | grep -oE 'TC-[A-Z0-9-]+' \
    | sort -u
}

# ----------------------------------------------------------------------------
# Cross-check feature_list.json: test_cases_file existence + test_steps coverage.
# ----------------------------------------------------------------------------

GLOBAL_FEATURE_ERRORS=0

check_feature_list_links() {
  if [ ! -f "$FEATURE_LIST" ]; then
    log_warn "no $FEATURE_LIST in repo root — skipping feature_list cross-check"
    return
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    log_warn "python3 not available — skipping feature_list cross-check"
    return
  fi

  local tmp
  tmp=$(python3 - "$FEATURE_LIST" <<'PY'
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for feat in data.get("features", []):
    fid = feat.get("id", "")
    tcf = feat.get("test_cases_file", "")
    print(f"FEATURE\t{fid}\t{tcf}")
    for step in feat.get("test_steps", []) or []:
        sid = step.get("id", "")
        print(f"STEP\t{fid}\t{sid}")
PY
)

  local refs_file
  refs_file=$(mktemp)
  trap 'rm -f "$refs_file"' RETURN
  if [ -d "$TC_DIR" ]; then
    for f in "$TC_DIR"/*.yaml; do
      [ -f "$f" ] || continue
      case "$(basename "$f")" in
        _TEMPLATE-*) continue ;;
      esac
      yq eval '
        ((.cases // []) + (.negative_cases // []) + (.residual_cases // []))
        | .[]
        | (.acceptance_step_refs // [])[]
      ' "$f" 2>/dev/null >> "$refs_file" || true
    done
  fi

  local feat_id tcf step_id _kind
  while IFS=$'\t' read -r _kind feat_id field3; do
    case "$_kind" in
      FEATURE)
        tcf=$field3
        if [ -n "$tcf" ] && [ "$tcf" != "null" ]; then
          if [ ! -f "$tcf" ]; then
            log_fail "feature_list: ${feat_id}.test_cases_file='${tcf}' not found"
            GLOBAL_FEATURE_ERRORS=$((GLOBAL_FEATURE_ERRORS+1))
          fi
        fi
        ;;
      STEP)
        step_id=$field3
        local ref="${feat_id}.${step_id}"
        if ! grep -Fxq "$ref" "$refs_file" 2>/dev/null; then
          if ! grep -Fxq "$step_id" "$refs_file" 2>/dev/null; then
            log_warn "feature_list: ${feat_id} test_step '${step_id}' not referenced in any TC acceptance_step_refs"
          fi
        fi
        ;;
    esac
  done <<EOF
$tmp
EOF
}

# ----------------------------------------------------------------------------
# Detect legacy TC-FEAT-*.md files in docs/test-cases/.
# ----------------------------------------------------------------------------

detect_legacy_md() {
  if [ ! -d "$TC_DIR" ]; then
    return 0
  fi
  local found=0
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    log_warn "Legacy markdown file ${f} not yet converted to YAML"
    found=1
  done < <(find "$TC_DIR" -maxdepth 1 -type f -name 'TC-FEAT-*.md' 2>/dev/null)
  return $found
}

# ----------------------------------------------------------------------------
# Generic check: scan template/shared artifacts for hardcoded boundary tokens.
# ----------------------------------------------------------------------------

check_generic() {
  local service_code service_upper
  service_code=$(detect_service_code)
  service_upper=$(printf '%s' "$service_code" | tr '[:lower:]' '[:upper:]')

  log_info "Generic check: scanning for hardcoded boundary identifiers"
  log_info "  detected boundary: '${service_code}' / '${service_upper}'"

  local repo_basename
  repo_basename=$(basename "$REPO_ROOT")
  local needles=""
  for token in "$service_code" "$service_upper" "$repo_basename"; do
    [ -n "$token" ] || continue
    if [ -z "$needles" ]; then needles="$token"; else needles="${needles}|${token}"; fi
  done
  log_info "  forbidden tokens: ${needles}"

  local targets=()
  for f in "$TC_DIR"/_TEMPLATE-*.yaml "scripts/java/check-test-coverage.sh" "scripts/java/render-test-plan.sh"; do
    [ -f "$f" ] && targets+=("$f")
  done

  if [ "${#targets[@]}" -eq 0 ]; then
    log_warn "generic-check: no target files found"
    return 0
  fi

  local hit=0
  for f in "${targets[@]}"; do
    if grep -nEw "($needles)" "$f" >/dev/null 2>&1; then
      log_fail "generic-check: hardcoded boundary token found in $f"
      grep -nEw "($needles)" "$f" | sed 's/^/         /' >&2
      hit=1
    fi
  done

  if [ "$hit" -ne 0 ]; then
    log_fail "generic-check: FAIL — see hits above"
    return 1
  fi
  log_ok "generic-check: no hardcoded boundary tokens found"
  return 0
}

# ----------------------------------------------------------------------------
# Per-YAML coverage report writer.
# ----------------------------------------------------------------------------

write_coverage_report() {
  local yaml_file=$1
  local src_ids_file=$2
  local report_dir=$REPORT_DIR
  mkdir -p "$report_dir"

  local base id_for_report
  base=$(basename "$yaml_file" .yaml)
  case "$base" in
    TC-FEAT-*) id_for_report=${base#TC-} ;;
    SCOPE-*)   id_for_report=$base ;;
    *)         id_for_report=$base ;;
  esac
  local report="${report_dir}/coverage-${id_for_report}.md"

  local feat_id kind_val
  feat_id=$(yq eval '.id // ""' "$yaml_file")
  kind_val=$(yq eval '.kind // ""' "$yaml_file")

  local bound_rows="" pending_rows="" tbd_ids=""
  local n_bound=0 n_pending=0 n_tbd=0 n_active=0
  while IFS=$'\t' read -r kind tc_id tm; do
    [ "$kind" = "active" ] || continue
    [ -n "$tc_id" ] || continue
    n_active=$((n_active+1))
    if [ "$tm" = "TBD" ] || [ -z "$tm" ] || [ "$tm" = "null" ]; then
      tbd_ids="${tbd_ids}\`${tc_id}\`, "
      n_tbd=$((n_tbd+1))
    elif grep -Fxq "$tc_id" "$src_ids_file"; then
      bound_rows="${bound_rows}| ${tc_id} | \`${tm}\` |"$'\n'
      n_bound=$((n_bound+1))
    else
      pending_rows="${pending_rows}| ${tc_id} | \`${tm}\` |"$'\n'
      n_pending=$((n_pending+1))
    fi
  done < <(collect_yaml_tc_ids "$yaml_file")

  local residual_rows="" n_residual=0 rcount r
  rcount=$(yq eval '(.residual_cases // []) | length' "$yaml_file")
  r=0
  while [ "$r" -lt "$rcount" ]; do
    local rid reason
    rid=$(yq eval ".residual_cases[$r].id // \"\"" "$yaml_file")
    reason=$(yq eval ".residual_cases[$r].reason // \"-\"" "$yaml_file" | tr '\n' ' ')
    residual_rows="${residual_rows}| ${rid} | ${reason} |"$'\n'
    n_residual=$((n_residual+1))
    r=$((r+1))
  done

  {
    printf '# Coverage — %s\n\n' "$feat_id"
    printf '> **Source YAML:** `%s`  \n' "$yaml_file"
    printf '> **Generated:** `%s` · **Kind:** `%s`  \n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$kind_val"
    printf '> ⚙️ Auto-generated bởi `scripts/java/check-test-coverage.sh` — KHÔNG sửa tay (gitignored).\n\n'

    printf '## Tổng quan\n\n'
    printf '| Trạng thái | Số |\n|---|---:|\n'
    printf '| ✅ Bound (runnable — có `@DisplayName` trong src) | %s |\n' "$n_bound"
    printf '| 🟡 Pending (`test_method` set, src chưa có `@DisplayName`) | %s |\n' "$n_pending"
    printf '| ⏳ TBD (chưa bind method) | %s |\n' "$n_tbd"
    printf '| 🔵 Residual (không implement) | %s |\n' "$n_residual"
    printf '| **Tổng active case** (cases + negative_cases) | %s |\n\n' "$n_active"

    printf '## ✅ Bound — runnable\n\n'
    if [ -n "$bound_rows" ]; then
      printf '| TC-ID | Test method |\n|---|---|\n%s' "$bound_rows"
    else
      printf '_(không có)_\n'
    fi
    printf '\n'

    printf '## 🟡 Pending — chờ `@DisplayName` trong src\n\n'
    if [ -n "$pending_rows" ]; then
      printf '| TC-ID | Test method (khai trong YAML) |\n|---|---|\n%s' "$pending_rows"
    else
      printf '_(không có)_\n'
    fi
    printf '\n'

    printf '## ⏳ TBD — chờ bind method\n\n'
    if [ -n "$tbd_ids" ]; then
      printf '%s\n' "${tbd_ids%, }"
    else
      printf '_(không có)_\n'
    fi
    printf '\n'

    printf '## 🔵 Residual — không implement\n\n'
    if [ -n "$residual_rows" ]; then
      printf '| TC-ID | Lý do |\n|---|---|\n%s' "$residual_rows"
    else
      printf '_(không có)_\n'
    fi
    printf '\n'
  } > "$report"
  log_info "wrote ${report}"
}

# ----------------------------------------------------------------------------
# Self-test: validate templates and inline minimal sample.
# ----------------------------------------------------------------------------

self_test() {
  log_info "self-test: starting"
  require_yq

  local tmp_yaml
  tmp_yaml=$(mktemp --suffix=.yaml)
  trap 'rm -f "$tmp_yaml"' RETURN

  cat > "$tmp_yaml" <<'YAML'
schema_version: "1.0"
kind: feature
id: FEAT-EXAMPLE-001
title: "Selftest minimal sample"
generated_by: self-test
generated_at: "2026-05-20"
sources:
  feat: design/product/feats/FEAT-EXAMPLE-001.md
  hld: design/design/HLD.md
  change_request: null
features: []
coverage_matrix:
  - ac: AC-1
    checklist_item: "1"
    case_ids: [TC-FEAT-EXAMPLE-001-001]
    status: covered
cases:
  - id: TC-FEAT-EXAMPLE-001-001
    title: "Sample case"
    maps_to:
      ac: AC-1
      checklist_item: "1"
    layer: unit-service
    priority: high
    behavior: unchanged
    acceptance_step_refs:
      - FEAT-EXAMPLE-001.step1
    test_method: "ExampleTest.sampleMethod"
    preconditions: "n/a"
    steps: "n/a"
    expected: "n/a"
negative_cases: []
residual_cases: []
YAML

  SCHEMA_ERRORS=0
  schema_validate_file "$tmp_yaml"
  if [ "$SCHEMA_ERRORS" -ne 0 ]; then
    die "self-test: inline minimal sample failed schema validation (${SCHEMA_ERRORS} errors)"
  fi
  log_ok "self-test: inline minimal sample OK"

  # Positive sample: risk field + br_matrix + contract_matrix + new layers.
  local tmp_adr
  tmp_adr=$(mktemp --suffix=.yaml)
  cat > "$tmp_adr" <<'YAML'
schema_version: "1.1"
kind: feature
id: FEAT-EXAMPLE-002
title: "Selftest risk/matrix sample"
generated_by: self-test
generated_at: "2026-05-21"
sources:
  feat: design/product/feats/FEAT-EXAMPLE-002.md
  hld: design/design/HLD.md
  change_request: null
features: []
coverage_matrix:
  - ac: AC-1
    checklist_item: "1"
    risk: high
    case_ids: [TC-FEAT-EXAMPLE-002-001]
    status: covered
  - ac: AC-2
    checklist_item: "2"
    risk: low
    case_ids: [TC-FEAT-EXAMPLE-002-002]
    status: residual
    residual_reason: "low-risk passthrough, covered gián tiếp"
br_matrix:
  - br: BR-EXAMPLE-001
    case_ids: [TC-RULE-EXAMPLE-001]
    status: covered
contract_matrix:
  - contract: "example.events#example.created"
    case_ids: [TC-CONTRACT-EXAMPLE-001]
    status: covered
cases:
  - id: TC-FEAT-EXAMPLE-002-001
    title: "happy"
    maps_to: { ac: AC-1, checklist_item: "1" }
    layer: unit-service
    priority: high
    behavior: unchanged
    acceptance_step_refs: [FEAT-EXAMPLE-002.step1]
    test_method: "ExampleTest.happy"
  - id: TC-RULE-EXAMPLE-001
    title: "domain rule"
    maps_to: { ac: AC-1, checklist_item: "1" }
    layer: unit-domain
    priority: high
    behavior: unchanged
    acceptance_step_refs: [FEAT-EXAMPLE-002.step1]
    test_method: "ExampleRuleTest.rule"
  - id: TC-CONTRACT-EXAMPLE-001
    title: "event envelope"
    maps_to: { ac: AC-1, checklist_item: "1" }
    layer: contract
    priority: high
    behavior: unchanged
    acceptance_step_refs: [FEAT-EXAMPLE-002.step1]
    test_method: "ExampleContractTest.envelope"
negative_cases: []
residual_cases:
  - id: TC-FEAT-EXAMPLE-002-002
    title: "deferred"
    reason: "low-risk"
    risk: "low"
    mitigation: "covered indirectly"
    track_in: "QA-EXAMPLE"
YAML
  SCHEMA_ERRORS=0
  schema_validate_file "$tmp_adr"
  rm -f "$tmp_adr"
  if [ "$SCHEMA_ERRORS" -ne 0 ]; then
    die "self-test: risk/matrix positive sample failed schema validation (${SCHEMA_ERRORS} errors)"
  fi
  log_ok "self-test: risk + br_matrix + contract_matrix + unit-domain/contract sample OK"

  # Negative sample: high-risk AC deferred MUST block.
  local tmp_neg
  tmp_neg=$(mktemp --suffix=.yaml)
  cat > "$tmp_neg" <<'YAML'
schema_version: "1.1"
kind: feature
id: FEAT-EXAMPLE-003
title: "Selftest high-risk-residual negative"
generated_by: self-test
generated_at: "2026-05-21"
sources:
  feat: design/product/feats/FEAT-EXAMPLE-003.md
  hld: design/design/HLD.md
  change_request: null
features: []
coverage_matrix:
  - ac: AC-1
    checklist_item: "1"
    risk: high
    case_ids: [TC-FEAT-EXAMPLE-003-001]
    status: residual
    residual_reason: "should not be allowed for high risk"
cases: []
negative_cases: []
residual_cases:
  - id: TC-FEAT-EXAMPLE-003-001
    title: "deferred high-risk"
    reason: "x"
    risk: "high"
    mitigation: "x"
    track_in: "x"
YAML
  SCHEMA_ERRORS=0
  schema_validate_file "$tmp_neg" >/dev/null 2>&1 || true
  rm -f "$tmp_neg"
  if [ "$SCHEMA_ERRORS" -eq 0 ]; then
    die "self-test: risk-gate FAILED to block high-risk AC with status=residual (expected ≥1 error)"
  fi
  log_ok "self-test: risk-gate blocks high-risk deferred AC (${SCHEMA_ERRORS} error[s]) OK"

  local template_count=0
  for tpl in "$TC_DIR"/_TEMPLATE-*.yaml; do
    [ -f "$tpl" ] || continue
    template_count=$((template_count+1))
    SCHEMA_ERRORS=0
    schema_validate_file "$tpl" || true
    if [ "$SCHEMA_ERRORS" -ne 0 ]; then
      log_warn "self-test: template ${tpl} reported ${SCHEMA_ERRORS} schema issues (templates may use placeholders — review manually)"
    else
      log_ok "self-test: template ${tpl} schema OK"
    fi
  done
  if [ "$template_count" -eq 0 ]; then
    log_info "self-test: no _TEMPLATE-*.yaml found in ${TC_DIR}"
  fi

  log_ok "self-test: PASS"
  return 0
}

# ----------------------------------------------------------------------------
# Full run.
# ----------------------------------------------------------------------------

full_run() {
  require_yq

  cd "$REPO_ROOT"

  log_info "scanning ${TC_DIR}/*.yaml"
  local yaml_files=()
  if [ -d "$TC_DIR" ]; then
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      yaml_files+=("$f")
    done < <(find "$TC_DIR" -maxdepth 1 -type f -name '*.yaml' ! -name '_TEMPLATE-*.yaml' 2>/dev/null | sort)
  fi

  local block_errors=0
  local warn_only=0

  for f in "${yaml_files[@]:-}"; do
    [ -n "$f" ] || continue
    SCHEMA_ERRORS=0
    schema_validate_file "$f"
    if [ "$SCHEMA_ERRORS" -ne 0 ]; then
      log_fail "schema: ${f} has ${SCHEMA_ERRORS} errors"
      block_errors=$((block_errors+SCHEMA_ERRORS))
    else
      log_ok "schema: ${f}"
    fi
  done

  local src_ids_file
  src_ids_file=$(mktemp)
  trap 'rm -f "$src_ids_file"' EXIT
  collect_src_tc_ids > "$src_ids_file" || true

  local missing_methods=()
  local tbd_pending=0
  local yaml_active_ids_file
  yaml_active_ids_file=$(mktemp)
  trap 'rm -f "$src_ids_file" "$yaml_active_ids_file"' EXIT

  for f in "${yaml_files[@]:-}"; do
    [ -n "$f" ] || continue
    while IFS=$'\t' read -r kind tc_id tm; do
      [ -n "$tc_id" ] || continue
      printf '%s\n' "$tc_id" >> "$yaml_active_ids_file"
      if [ "$kind" = "active" ]; then
        if [ "$tm" = "TBD" ]; then
          log_warn "test_method TBD — pending bind/regen: ${tc_id} (in ${f})"
          tbd_pending=$((tbd_pending+1))
          continue
        fi
        if [ -z "$tm" ] || [ "$tm" = "null" ]; then
          log_fail "missing test_method for ${tc_id} (in ${f})"
          missing_methods+=("${tc_id} (${f})")
          block_errors=$((block_errors+1))
          continue
        fi
        if ! grep -Fxq "$tc_id" "$src_ids_file"; then
          log_fail "no @DisplayName(\"${tc_id}\") found in ${TEST_SRC_DIR} (YAML: ${f}, method=${tm})"
          missing_methods+=("${tc_id} (${f})")
          block_errors=$((block_errors+1))
        fi
      fi
    done < <(collect_yaml_tc_ids "$f")

    write_coverage_report "$f" "$src_ids_file"
  done

  if [ -s "$src_ids_file" ] && [ -s "$yaml_active_ids_file" ]; then
    while IFS= read -r src_id; do
      [ -n "$src_id" ] || continue
      if ! grep -Fxq "$src_id" "$yaml_active_ids_file"; then
        log_warn "orphan test: @DisplayName(\"${src_id}\") present in source but not declared in any YAML"
      fi
    done < "$src_ids_file"
  fi

  check_feature_list_links
  block_errors=$((block_errors+GLOBAL_FEATURE_ERRORS))

  if detect_legacy_md; then
    :
  else
    warn_only=2
  fi

  printf '\n%s\n' "${C_BOLD}── Summary ──${C_RESET}"
  printf 'YAML files validated: %s\n' "${#yaml_files[@]}"
  printf 'Block errors: %s\n' "$block_errors"
  printf 'TBD pending (not yet bound): %s\n' "$tbd_pending"
  if [ "$warn_only" -eq 2 ]; then
    printf 'Warnings: legacy markdown files present (non-blocking)\n'
  fi

  if [ "$block_errors" -gt 0 ]; then
    log_fail "coverage check FAILED"
    exit 1
  fi
  if [ "$tbd_pending" -gt 0 ] || [ "$warn_only" -eq 2 ]; then
    log_warn "coverage check passed with warnings (block_errors=0; ${tbd_pending} TBD pending bind/regen)"
    exit 2
  fi
  log_ok "coverage check PASS"
  exit 0
}

# ----------------------------------------------------------------------------
# Arg parsing.
# ----------------------------------------------------------------------------

main() {
  if [ "$#" -eq 0 ]; then
    full_run
    return
  fi

  case "$1" in
    --help|-h)
      usage
      exit 0
      ;;
    --schema-only)
      shift
      [ "$#" -ge 1 ] || die "--schema-only requires a file argument"
      require_yq
      SCHEMA_ERRORS=0
      schema_validate_file "$1"
      if [ "$SCHEMA_ERRORS" -ne 0 ]; then
        log_fail "schema-only: $1 has ${SCHEMA_ERRORS} errors"
        exit 1
      fi
      log_ok "schema-only: $1 OK"
      exit 0
      ;;
    --check-generic)
      cd "$REPO_ROOT"
      if check_generic; then
        exit 0
      else
        exit 1
      fi
      ;;
    --self-test)
      cd "$REPO_ROOT"
      self_test
      exit 0
      ;;
    *)
      log_fail "unknown argument: $1"
      usage
      exit 1
      ;;
  esac
}

main "$@"
