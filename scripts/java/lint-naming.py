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

Banned terms: Helper, Util(s), Manager, Common, Base, Process, Handle, Data, Impl

Usage:
  scripts/java/lint-naming.py <path>               # fail nếu có violation (code MỚI)
  scripts/java/lint-naming.py --report-only <path>  # chỉ in report, luôn exit 0 (code CŨ/brownfield)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BANNED_TERMS = ["Helper", "Utils", "Util", "Manager", "Common", "Base", "Process", "Handle", "Data", "Impl"]

# Match identifier tokens (class/interface/enum name, method name, field name) trong Java source.
DECL_PATTERN = re.compile(
    r"\b(?:class|interface|enum|record)\s+(?P<type_name>[A-Z][A-Za-z0-9_]*)"
    r"|(?:public|private|protected)\s+[\w<>\[\],\s]+?\s+(?P<member_name>[a-zA-Z_][A-Za-z0-9_]*)\s*[(;=]"
)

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


def scan_file(path: Path) -> list[tuple[int, str, str]]:
    """Return list of (line_number, identifier, banned_term)."""
    findings = []
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return findings
    for lineno, line in enumerate(text.splitlines(), start=1):
        for m in DECL_PATTERN.finditer(line):
            name = m.group("type_name") or m.group("member_name")
            if not name:
                continue
            for term in find_violations(name):
                findings.append((lineno, name, term))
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
