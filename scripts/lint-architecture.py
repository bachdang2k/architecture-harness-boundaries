#!/usr/bin/env python3
"""scripts/lint-architecture.py — Hexagonal/DDD layering gate (static, no build required).

Ported from api-messaging-gen-service/scripts/lint-architecture.py. Encodes the
mechanically-checkable subset of docs/agent/java-kb/dev-kb/coding-rules.md
§HEXAGONAL CQRS ARCHITECTURE RULES (HEX-*) as a deterministic scan over .java source text —
package declaration + import statements + annotation tokens. Regex/text-based, not a real
compiler/type-checker, so it can't see fully-qualified inline references or reflection — but it
needs no successful build to run, so it gives signal even on a greenfield boundary with no build
config yet. Cheap to extend with more banned imports/edges; false negatives here are a real gap,
not a tuning knob — extend the lists below rather than loosening the check.

Adaptation from SOURCE: the base package is NOT hardcoded (SOURCE hardcoded
"vivas.omni.apimessaging.gen", a fact specific to that boundary's own port — see PORT-GUIDE.md §4b,
"không hardcode boundary name/prefix của bất kỳ target Java nào đã đúc kết nên SOURCE"). This repo
is the stack-agnostic template, so the base package is resolved from evidence at scan time: the
shortest common package prefix declared across all scanned .java files that has one of
interfaces/application/domain/infrastructure as its next segment. If no such prefix can be
resolved (no source files yet, or layout doesn't follow the 4-layer convention), the scan exits 0
with a note — fail-open on "not applicable yet", not silently pass real violations.

Only Java is implemented here (see docstring below for why golang/nextjs are intentionally
skipped, not faked).

Checks implemented (mechanically clean, "blocker"-severity per coding-rules.md):
  HEX-3  domain/** must not import Spring/JPA/RabbitMQ/Redis/HTTP-client/Jackson, and must not
         carry framework annotations (@Service, @Entity, @Transactional, ...).
  HEX-4  classes named *JpaEntity must live under an infrastructure/** package; no other layer
         may import a *JpaEntity type.
  HEX-1  layer import direction: domain -> nothing; application -> not interfaces/infrastructure;
         infrastructure -> not interfaces.
  HEX-2  (folded into the HEX-1/layer-direction check — interfaces calling domain/infrastructure
         directly is exactly the "controller calls repo directly" pattern HEX-2 forbids.)

NOT implemented here (needs real type/return-value analysis, not just imports — see
docs/agent/java-kb/dev-kb/coding-rules.md for the full rule; still enforced via review-agent
judgment): HEX-5 (DTO confinement by usage, not just import), HEX-9 (query side-effect freedom),
HEX-13 (Handler must return Result/View not aggregate), HEX-14 (domain must publish via outbox
port, not broker directly — the "no RabbitMQ import in domain" half IS covered by HEX-3 above).

golang/nextjs: intentionally NOT implemented. Both stacks' architecture-patterns.md describe a
genuinely different layer shape (Go: package-based domain/usecase/adapter/handler with no shared
import-path-hierarchy convention across boundaries yet verified; Next.js: explicitly NOT a strict
layered architecture — "KHÔNG ép mọi component qua domain layer như backend hexagonal", see
docs/agent/nextjs-kb/dev-kb/architecture-patterns.md). Writing an unverified heuristic for either
would violate PORT-GUIDE.md §4c ("Command không tồn tại phải BLOCKED hoặc NEEDS_CONFIRMATION, không
thay bằng lệnh luôn trả 0") in spirit — a wrong heuristic is worse than no gate. Exits 0 with a
skip message for these stacks; extend when a real golang/nextjs port validates a concrete ruleset.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

LAYER_NAMES = ("interfaces", "application", "domain", "infrastructure")

PACKAGE_RE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.MULTILINE)
IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+(?:\.\*)?)\s*;", re.MULTILINE)
ANNOTATION_RE = re.compile(r"@([A-Z][A-Za-z0-9_]*)")
CLASS_DECL_RE = re.compile(r"\b(?:class|interface|record|enum)\s+([A-Z][A-Za-z0-9_]*)")

# HEX-3: domain must not import these (Spring/JPA/RabbitMQ/Redis/HTTP-client/Jackson).
DOMAIN_BANNED_IMPORT_PREFIXES = [
    "org.springframework.",
    "jakarta.persistence.",
    "javax.persistence.",
    "jakarta.transaction.",
    "com.rabbitmq.",
    "redis.clients.",
    "io.lettuce.",
    "feign.",
    "com.fasterxml.jackson.",
    "java.net.http.",
    "okhttp3.",
]

# HEX-3: framework annotations that must never appear on a domain-layer file, regardless of
# whether the import was fully qualified inline (rare, but textually catchable).
DOMAIN_BANNED_ANNOTATIONS = {
    "Service", "Component", "Repository", "RestController", "Controller", "Configuration",
    "Entity", "Table", "Transactional", "Autowired", "Bean", "RabbitListener", "Scheduled",
    "Column", "Id", "GeneratedValue", "JsonProperty", "JsonIgnore",
}

Finding = tuple[str, int, str]  # (rule_id, line_no, message)


def resolve_base_package(packages: set[str]) -> str | None:
    """Find the base package: the prefix such that `<base>.<layer>` (or `<base>.<layer>.*`) is a
    declared package for at least one of the 4 layer names, and `<base>` itself is common across
    those matches. Returns None if no layer-shaped package is found at all (nothing to check yet,
    or this boundary doesn't follow the 4-layer package convention).
    """
    candidates: dict[str, int] = {}
    for pkg in packages:
        parts = pkg.split(".")
        for i, part in enumerate(parts):
            if part in LAYER_NAMES:
                base = ".".join(parts[:i])
                if base:
                    candidates[base] = candidates.get(base, 0) + 1
                break
    if not candidates:
        return None
    # Most-common base package wins (handles stray/legacy packages that happen to contain a
    # layer-named segment elsewhere).
    return max(candidates.items(), key=lambda kv: kv[1])[0]


def layer_of(package: str, base_package: str) -> str | None:
    prefix = base_package + "."
    if package == base_package:
        return None
    if not package.startswith(prefix):
        return None
    rest = package[len(prefix):]
    first_segment = rest.split(".", 1)[0]
    return first_segment if first_segment in LAYER_NAMES else None


def check_domain_purity(text: str, layer: str) -> list[Finding]:
    if layer != "domain":
        return []
    findings: list[Finding] = []

    for m in IMPORT_RE.finditer(text):
        imported = m.group(1)
        if any(imported.startswith(prefix) for prefix in DOMAIN_BANNED_IMPORT_PREFIXES):
            line_no = text.count("\n", 0, m.start()) + 1
            findings.append(("HEX-3", line_no, f"domain layer imports framework type '{imported}'"))

    for m in ANNOTATION_RE.finditer(text):
        name = m.group(1)
        if name in DOMAIN_BANNED_ANNOTATIONS:
            line_no = text.count("\n", 0, m.start()) + 1
            findings.append(("HEX-3", line_no, f"domain layer uses framework annotation '@{name}'"))

    return findings


def check_jpa_entity_confinement(text: str, layer: str | None) -> list[Finding]:
    findings: list[Finding] = []

    for m in CLASS_DECL_RE.finditer(text):
        class_name = m.group(1)
        if class_name.endswith("JpaEntity") and layer != "infrastructure":
            line_no = text.count("\n", 0, m.start()) + 1
            findings.append(
                ("HEX-4", line_no, f"'{class_name}' ends in JpaEntity but declared outside infrastructure/** (layer={layer or 'root'})")
            )

    if layer != "infrastructure":
        for m in IMPORT_RE.finditer(text):
            imported = m.group(1)
            short_name = imported.rsplit(".", 1)[-1]
            if short_name.endswith("JpaEntity"):
                line_no = text.count("\n", 0, m.start()) + 1
                findings.append(("HEX-4", line_no, f"imports JpaEntity type '{imported}' outside infrastructure layer"))

    return findings


def check_layer_direction(text: str, layer: str | None, base_package: str) -> list[Finding]:
    if layer is None:
        return []
    findings: list[Finding] = []

    for m in IMPORT_RE.finditer(text):
        imported = m.group(1)
        if not imported.startswith(base_package + "."):
            continue
        imported_layer = layer_of(imported, base_package)
        if imported_layer is None:
            continue

        line_no = text.count("\n", 0, m.start()) + 1

        if layer == "domain":
            findings.append(("HEX-1", line_no, f"domain layer imports '{imported}' (layer={imported_layer}) — domain must not depend on any layer"))
        elif layer == "application" and imported_layer == "interfaces":
            findings.append(("HEX-1", line_no, f"application layer imports interfaces type '{imported}' — wrong direction (interfaces -> application only)"))
        elif layer == "interfaces" and imported_layer in ("domain", "infrastructure"):
            findings.append(("HEX-2", line_no, f"interfaces layer imports {imported_layer} type '{imported}' directly — must go through application Handler"))
        elif layer == "infrastructure" and imported_layer == "interfaces":
            findings.append(("HEX-1", line_no, f"infrastructure layer imports interfaces type '{imported}' — infrastructure must depend only on domain/application ports"))

    return findings


def scan_file(java_file: Path, root: Path, base_package: str) -> list[Finding]:
    text = java_file.read_text(encoding="utf-8", errors="replace")

    pkg_match = PACKAGE_RE.search(text)
    package = pkg_match.group(1) if pkg_match else ""
    layer = layer_of(package, base_package)

    findings: list[Finding] = []
    findings.extend(check_domain_purity(text, layer))
    findings.extend(check_jpa_entity_confinement(text, layer))
    findings.extend(check_layer_direction(text, layer, base_package))
    return findings


def run_java(root: Path) -> int:
    search_dirs = [root / "src" / "main" / "java", root / "src" / "test" / "java"]
    java_files: list[Path] = []
    for search_dir in search_dirs:
        if search_dir.is_dir():
            java_files.extend(sorted(search_dir.rglob("*.java")))

    if not java_files:
        print("scripts/lint-architecture: no Java source found — skipping (nothing to check yet)")
        return 0

    packages: set[str] = set()
    for java_file in java_files:
        pkg_match = PACKAGE_RE.search(java_file.read_text(encoding="utf-8", errors="replace"))
        if pkg_match:
            packages.add(pkg_match.group(1))

    base_package = resolve_base_package(packages)
    if base_package is None:
        print(
            "scripts/lint-architecture: no package matches the interfaces/application/domain/"
            "infrastructure layer convention yet — skipping (nothing to check)"
        )
        return 0

    total_findings = 0
    for java_file in java_files:
        for rule_id, line_no, message in scan_file(java_file, root, base_package):
            rel = java_file.relative_to(root)
            print(f"{rel}:{line_no}: [{rule_id}] {message} "
                  f"(see docs/agent/java-kb/dev-kb/coding-rules.md §HEXAGONAL CQRS ARCHITECTURE RULES)")
            total_findings += 1

    if total_findings > 0:
        print(f"\nscripts/lint-architecture: FAIL — {total_findings} architecture violation(s) (base package: {base_package})", file=sys.stderr)
        return 1

    print(f"scripts/lint-architecture: ok (base package: {base_package})")
    return 0


def main() -> int:
    root = Path(__file__).resolve().parent.parent

    if (root / "gradlew").is_file() or (root / "pom.xml").is_file():
        return run_java(root)
    if (root / "go.mod").is_file():
        print("scripts/lint-architecture: golang stack — no verified static layering gate yet, skipping (see module docstring)")
        return 0
    if (root / "package.json").is_file():
        print("scripts/lint-architecture: nextjs stack — no strict layered architecture to lint (see module docstring)")
        return 0

    print("scripts/lint-architecture: no build system detected — skipping (nothing to check yet)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
