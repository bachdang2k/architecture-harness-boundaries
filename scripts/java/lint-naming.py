#!/usr/bin/env python3
"""lint-naming — banned-term naming gate (Java stack).

Scans class/method/field name trong file Java cho banned-term list khi banned-term
là phần phân biệt DUY NHẤT trong tên (không kèm domain verb/noun rõ nghĩa đứng
trước/sau). Doc rule alone (naming-rules.md) không đủ enforcement — script này
là gate thật, đăng ký trong scripts/agent-check (qua scripts/lint dispatch).

Hợp nhất 2 lần port độc lập (Adaptation #3c — deliverable mới, không phải chỉ
đổi doc):
  - Domain-context heuristic (độ dài prefix/suffix còn lại >= 3 ký tự + không
    phải generic-word) — cho phép bắt named collision tinh tế hơn approach
    "stacked-generic-only" thuần túy.
  - `Impl` suffix có allow-list riêng: cho phép nếu phần trước "Impl" không
    rỗng và không phải banned term (vd PushMessageLogRepositoryImpl OK,
    ServiceImpl/CommonImpl KHÔNG OK) — verified qua port thật.
  - Mode `--report-only`: chỉ in report, LUÔN exit 0 — dùng khi lint lên
    codebase brownfield có sẵn (không tự block, chỉ báo cáo để refactor sau).
    Mode mặc định (không cờ): fail nếu có violation — dùng cho code MỚI.

Ported từ api-messaging-gen-service/scripts/lint-naming (Adaptation thêm — 2 cơ chế khác nhau,
build FAIL nếu match 1 trong 2):
  1. SUFFIX ban (BANNED_TERMS, phía trên) — giữ nguyên domain-context heuristic hiện có của
     script này (KHÔNG đổi sang default-deny của SOURCE — 2 heuristic độc lập, port này chỉ
     BỔ SUNG cơ chế exact-ban thứ 2 bên dưới, không thay heuristic 1 đã verify qua 3 lần port).
  2. EXACT ban (BANNED_EXACT_NAMES, case-insensitive, KHÔNG allowlist): field/local
     var/method-param/catch-variable CHÍNH LÀ (không phải suffix của) một filler word vô nghĩa
     khi đứng một mình — `context`, `ctx`, `tx`, `temp`, `tmp`, `obj`, `val`, `info`, `str`,
     `num`, `arr`, `list`, `map`, `item`, `items`, `result`, `res`, `resp`, `req`, `params`,
     `args`, `opts`, `flag`, `state`, `entry`, `meta`, `misc`, `stuff`, `thing` — hợp lệ khi ghép
     domain noun (`requestContext`, `walletTxId` KHÔNG bị flag vì không phải exact-match).
     Ngoại lệ hẹp duy nhất: `args` trong đúng `public static void main(String[] args)`.
     Scan phủ method parameter + catch-clause variable (ngoài class/field/local-var/method name
     hiện có).

Banned terms (suffix): Helper, Util(s), Manager, Common, Base, Process, Handle, Data, Impl
Banned names (exact): context, ctx, tx, temp, tmp, obj, val, info, str, num, arr, list, map,
item, items, result, res, resp, req, params, args, opts, flag, state, entry, meta, misc,
stuff, thing

Usage:
  scripts/java/lint-naming.py <path>               # fail nếu có violation (code MỚI)
  scripts/java/lint-naming.py --report-only <path>  # chỉ in report, luôn exit 0 (code CŨ/brownfield)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BANNED_TERMS = ["Helper", "Utils", "Util", "Manager", "Common", "Base", "Process", "Handle", "Data", "Impl"]

# Bare/standalone filler words — banned CHỈ khi là toàn bộ identifier (field/local var/method
# param/catch-variable), case-insensitive, KHÔNG allowlist (absolute ban — xem module docstring).
BANNED_EXACT_NAMES = {
    "context", "ctx", "tx", "temp", "tmp", "obj", "val", "info", "str", "num",
    "arr", "list", "map", "item", "items", "result", "res", "resp", "req",
    "params", "args", "opts", "flag", "state", "entry", "meta", "misc", "thing",
    "stuff",
}

# Ngoại lệ hẹp: `args` trong đúng `public static void main(String[] args)` — convention Java
# chuẩn, không phải filler vô nghĩa trong shape này. Suffix ban vẫn áp dụng bình thường.
MAIN_METHOD_EXEMPT_PARAM = "args"

# Match identifier tokens (class/interface/enum name, method name, field name) trong Java source.
DECL_PATTERN = re.compile(
    r"\b(?:class|interface|enum|record)\s+(?P<type_name>[A-Z][A-Za-z0-9_]*)"
    r"|(?:public|private|protected)\s+[\w<>\[\],\s]+?\s+(?P<member_name>[a-zA-Z_][A-Za-z0-9_]*)\s*[(;=]"
)

# Method/constructor signature: "<modifiers/return-type> name(<raw params>)" theo sau bởi
# body-open hoặc throws/semicolon (interface/abstract method). Capture method name + raw
# parameter-list text; caller tách thành từng parameter name (split_top_level_commas).
SIGNATURE_RE = re.compile(
    r"\b[A-Za-z_][A-Za-z0-9_<>\[\],.\s]*?\s+([a-zA-Z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*"
    r"(?:throws\s+[\w.,\s]+)?\s*[{;]"
)

# catch (SomeException | OtherException varName) — catch-clause exception variable.
CATCH_RE = re.compile(r"\bcatch\s*\(\s*[\w.]+(?:\s*\|\s*[\w.]+)*\s+([a-zA-Z_][A-Za-z0-9_]*)\s*\)")

PARAM_TRAILING_IDENTIFIER_RE = re.compile(r"([a-zA-Z_][A-Za-z0-9_]*)\s*$")

# Domain context threshold: phần còn lại sau khi bỏ banned-term (prefix hoặc suffix) phải
# >= 3 ký tự VÀ khác các generic-only word (đơn thuần "Data"/"Base"/generic verb một mình
# cũng bị flag — đây chính là trường hợp banned-term muốn chặn).
MIN_DOMAIN_PREFIX_LEN = 3
GENERIC_WORDS = {
    "the", "my", "get", "set", "is", "data", "obj", "object", "item", "value", "val",
    "tmp", "temp", "info", "misc",
}


def has_domain_context(name: str, banned_term: str, idx: int) -> bool:
    """True nếu tên có domain context rõ ngoài banned_term tại vị trí idx (KHÔNG flag)."""
    prefix = name[:idx]
    suffix = name[idx + len(banned_term):]
    remainder = prefix if prefix else suffix
    if len(remainder) < MIN_DOMAIN_PREFIX_LEN:
        return False
    if remainder.lower() in GENERIC_WORDS:
        return False
    return True


def find_violations(name: str) -> list[str]:
    """Identifier là camelCase/PascalCase không có separator — match banned term case-insensitive
    ở bất kỳ vị trí nào (đầu/giữa/cuối), rồi xét domain context quanh vị trí match đó.

    Impl đặc biệt: cho phép như hậu tố kỹ thuật thuần túy nếu phần trước không rỗng và
    không phải banned term (vd PushMessageLogRepositoryImpl OK; ServiceImpl/CommonImpl KHÔNG)."""
    violations = []
    lower_name = name.lower()

    if lower_name.endswith("impl"):
        rest = name[: -len("impl")]
        if not rest:
            violations.append("Impl")
        elif rest.lower() in {t.lower() for t in BANNED_TERMS}:
            violations.append("Impl")
        # else: technical Impl suffix với domain prefix rõ nghĩa — allowed, không flag Impl riêng.
        # Vẫn tiếp tục check các banned term KHÁC (không phải Impl) trong phần rest.
        name_to_scan = rest
        lower_to_scan = rest.lower()
    else:
        name_to_scan = name
        lower_to_scan = lower_name

    for term in BANNED_TERMS:
        if term == "Impl":
            continue  # đã xử lý riêng ở trên
        idx = lower_to_scan.find(term.lower())
        if idx == -1:
            continue
        if not has_domain_context(name_to_scan, term, idx):
            violations.append(term)

    return violations


def find_exact_violation(name: str) -> str | None:
    """Return the matched exact-ban word if identifier IS one (case-insensitive), else None."""
    if name.lower() in BANNED_EXACT_NAMES:
        return name.lower()
    return None


def split_top_level_commas(text: str) -> list[str]:
    """Split a parameter-list string on commas NOT nested inside <...>/(...)/[...]."""
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    for ch in text:
        if ch in "<([":
            depth += 1
        elif ch in ">)]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    if current:
        parts.append("".join(current))
    return parts


def extract_param_names(raw_params: str) -> list[str]:
    """Best-effort parameter-name extraction từ raw signature param-list string.

    Lấy trailing identifier token của mỗi top-level comma-separated chunk (bỏ qua annotation
    như `@Valid`/`@RequestBody` vì đứng trước type, và varargs `...` vì identifier vẫn ở cuối).
    Không phải full Java parser — đủ dùng cho các signature shape phổ biến trong codebase này.
    """
    names = []
    for chunk in split_top_level_commas(raw_params):
        chunk = chunk.strip()
        if not chunk:
            continue
        m = PARAM_TRAILING_IDENTIFIER_RE.search(chunk)
        if m:
            names.append(m.group(1))
    return names


def scan_file(path: Path) -> list[tuple[int, str, str]]:
    """Return list of (line_number, identifier, banned_term)."""
    findings = []
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return findings

    def line_of(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    for lineno, line in enumerate(text.splitlines(), start=1):
        for m in DECL_PATTERN.finditer(line):
            name = m.group("type_name") or m.group("member_name")
            if not name:
                continue
            for term in find_violations(name):
                findings.append((lineno, name, term))
            exact = find_exact_violation(name)
            if exact:
                findings.append((lineno, name, exact))

    for m in SIGNATURE_RE.finditer(text):
        lineno = line_of(m.start())
        method_name = m.group(1)
        param_names = extract_param_names(m.group(2))
        is_main_method = method_name == "main" and param_names == [MAIN_METHOD_EXEMPT_PARAM]
        for identifier in param_names:
            if is_main_method and identifier == MAIN_METHOD_EXEMPT_PARAM:
                continue
            for term in find_violations(identifier):
                findings.append((lineno, identifier, term))
            exact = find_exact_violation(identifier)
            if exact:
                findings.append((lineno, identifier, exact))

    for m in CATCH_RE.finditer(text):
        identifier = m.group(1)
        lineno = line_of(m.start())
        for term in find_violations(identifier):
            findings.append((lineno, identifier, term))
        exact = find_exact_violation(identifier)
        if exact:
            findings.append((lineno, identifier, exact))

    return findings


def scan_path(root: Path) -> dict[Path, list[tuple[int, str, str]]]:
    results = {}
    if root.is_file():
        findings = scan_file(root)
        if findings:
            results[root] = findings
        return results
    for path in sorted(root.rglob("*.java")):
        findings = scan_file(path)
        if findings:
            results[path] = findings
    return results


def main() -> int:
    args = sys.argv[1:]
    report_only = "--report-only" in args
    args = [a for a in args if a != "--report-only"]
    root = Path(args[0]) if args else Path("src/main/java")
    if not root.exists():
        print(f"lint-naming: no source dir at {root} — skipping (nothing to check yet)")
        return 0

    results = scan_path(root)
    total = sum(len(v) for v in results.values())

    if not results:
        print(f"lint-naming: ok — no banned-term violations in {root}")
        return 0

    for path, findings in results.items():
        for lineno, name, term in findings:
            if term.lower() in BANNED_EXACT_NAMES:
                print(f"lint-naming: {path}:{lineno}: '{name}' — bare filler word, absolute ban (no allowlist)")
            else:
                print(f"lint-naming: {path}:{lineno}: '{name}' — banned term '{term}' without clear domain context")

    label = "REPORT" if report_only else "FAIL"
    print(
        f"lint-naming: {label} — {total} violation(s) across {len(results)} file(s) — "
        "rename with clear domain verb/noun (see docs/agent/java-kb/dev-kb/naming-rules.md §Naming Lint Gate)",
        file=sys.stderr,
    )

    if report_only:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
