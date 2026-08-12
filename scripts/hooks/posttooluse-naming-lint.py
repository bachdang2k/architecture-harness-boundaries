#!/usr/bin/env python3
"""PostToolUse hook — fast-feedback banned-term naming lint right after editing a source file.

Idea ported from learn-adlc-architect's PostToolUse-Mermaid-lint pattern (validate right after
Edit/Write instead of only at end-of-session gate) and from api-messaging-gen-service's
posttooluse-naming-lint.py (Java-only original). Generalized here for this repo's multi-stack
template (`docs/agent/{{STACK}}-kb/**`, `scripts/{java,golang,nextjs}/lint-naming.py`): dispatch by
the just-edited file's extension rather than assuming Java, since a real port may target any of the
3 supported stacks. Reuses each stack's scripts/<stack>/lint-naming.py as-is (no duplicated
identifier/allowlist logic here) — only runs it when the edited file matches that stack's source
extension, so unrelated edits (docs, YAML, JSON) skip the scan. Surfaces violations immediately
instead of only at `scripts/agent-check` end-of-session — cannot undo the edit (PostToolUse), only
report.

Stack detection is evidence-based (file extension of the tool call target), NOT a repo-wide
build-file sniff — this keeps the hook correct even before `design/MANIFEST.md` `stack` is resolved,
and avoids re-running build-system detection on every single edit.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

# extension -> (lint script relative path, source roots to scan, source-tree prefixes to gate on)
STACK_BY_EXTENSION = {
    ".java": (
        "scripts/java/lint-naming.py",
        ("src/main/java/", "src/test/java/"),
    ),
    ".go": (
        "scripts/golang/lint-naming.py",
        ("internal/", "cmd/"),
    ),
    ".ts": (
        "scripts/nextjs/lint-naming.py",
        ("app/", "features/"),
    ),
    ".tsx": (
        "scripts/nextjs/lint-naming.py",
        ("app/", "features/"),
    ),
}


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[posttooluse-naming-lint] WARN: cannot parse stdin ({e}) — fail-open", file=sys.stderr)
        return 0

    if (payload.get("tool_name") or "") not in ("Edit", "Write", "MultiEdit"):
        return 0

    tool_input = payload.get("tool_input") or {}
    target_path = tool_input.get("file_path") or ""

    ext = next((e for e in STACK_BY_EXTENSION if target_path.endswith(e)), None)
    if ext is None:
        return 0

    lint_rel, source_prefixes = STACK_BY_EXTENSION[ext]

    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent))
    if target_path.startswith(str(project_root) + os.sep):
        rel_path = target_path[len(str(project_root)) + 1 :]
    else:
        rel_path = target_path

    if not any(rel_path.startswith(prefix) for prefix in source_prefixes):
        return 0

    lint_script = project_root / lint_rel
    if not lint_script.is_file():
        return 0

    result = subprocess.run(
        [sys.executable, str(lint_script)],
        cwd=str(project_root),
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return 0

    stack_kb = "java-kb" if ext == ".java" else "golang-kb" if ext == ".go" else "nextjs-kb"
    sys.stderr.write(
        f"\n🔤 NAMING-LINT: banned-term violation phát hiện sau khi sửa '{rel_path}'.\n\n"
        f"{result.stdout.strip()}\n\n"
        f"Resolution: rename theo docs/agent/{stack_kb}/dev-kb/naming-rules.md, hoặc nếu prefix là "
        f"domain noun thật (cite design/design/domain-model.md hoặc HLD.md) → thêm vào allowlist trong "
        f"{lint_rel} kèm justification, không bypass im lặng.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
