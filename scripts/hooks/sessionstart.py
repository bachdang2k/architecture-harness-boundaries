#!/usr/bin/env python3
"""SessionStart hook — print pipeline snapshot + latest session log entry at session start.

Idea ported from learn-adlc-architect/scripts/hooks/sessionstart.sh, adapted from
api-messaging-gen-service's sessionstart.py (which hardcoded boundary name "api-messaging-gen-service"
and a single-stack coding-rules.md path). This repo is the stack-agnostic SOURCE template
(`{{BOUNDARY_NAME}}`/`{{STACK}}` placeholders, see AGENTS.md Level 0) — it is used both pre-port
(no design/MANIFEST.md resolved yet) and, after a real port, as the boundary's own harness. So
boundary name and stack are derived from evidence, not hardcoded:
  - boundary name: this directory's basename (each harness repo is scoped to exactly one boundary,
    same assumption as scripts/hooks/check_agent_dispatch.py).
  - stack: `stack:` field in design/MANIFEST.md if present and resolved (not the literal
    "{{java|golang|nextjs}}" placeholder); otherwise reported as unresolved so the agent knows to
    do Level 0 Stack Resolver before reading any dev-kb/test-kb path.

CLAUDE.md's "Session Bootstrap" is currently pure prose discipline (agent must remember to Read
process_agent.local.md + feature_list.json + report context before the first task) — this hook
prints the same summary automatically so a skipped bootstrap is a visible gap, not a silent one.
Read-only, no gating.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

STACK_RE = re.compile(r'^stack:\s*"?([a-zA-Z0-9_-]+)"?', re.MULTILINE)


def resolve_stack(project_root: Path) -> str | None:
    manifest_path = project_root / "design" / "MANIFEST.md"
    if not manifest_path.is_file():
        return None
    try:
        text = manifest_path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = STACK_RE.search(text)
    if not m:
        return None
    value = m.group(1)
    if value not in ("java", "golang", "nextjs"):
        return None
    return value


def read_feature_snapshot(project_root: Path) -> list[str]:
    fl_path = project_root / "feature_list.json"
    if not fl_path.is_file():
        return ["[feature_list.json not found]"]
    try:
        data = json.loads(fl_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return ["[feature_list.json unreadable]"]

    lines = []
    for feature in data.get("features", []):
        fid = feature.get("id", "?")
        status = feature.get("pipeline_status", "?")
        passes = feature.get("passes", False)
        line = f"  - {fid}: pipeline_status={status} passes={passes}"
        notes = feature.get("notes")
        if notes:
            note_preview = notes if len(notes) <= 140 else notes[:140] + "…"
            line += f"\n      note: {note_preview}"
        lines.append(line)
    return lines or ["  (no features)"]


def read_latest_session_entry(project_root: Path) -> str:
    pal_path = project_root / "process_agent.local.md"
    if not pal_path.is_file():
        return "[process_agent.local.md not found — first session, tạo file theo template process_agent.md]"

    text = pal_path.read_text(encoding="utf-8")
    headers = [m.start() for m in re.finditer(r"^## Session #", text, re.MULTILINE)]
    if not headers:
        return "[process_agent.local.md có nội dung nhưng không tìm thấy '## Session #' header]"

    end = headers[1] if len(headers) > 1 else len(text)
    latest = text[headers[0]:end].strip()
    return latest if len(latest) <= 3000 else latest[:3000] + "\n… (truncated, Read process_agent.local.md để xem đầy đủ)"


def main() -> int:
    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent))
    boundary_name = project_root.name
    stack = resolve_stack(project_root)

    print(f"[BOUNDARY: {boundary_name}] [STACK: {stack or 'UNRESOLVED — xem AGENTS.md Level 0'}]")
    print()
    print("Pipeline snapshot (feature_list.json):")
    print("\n".join(read_feature_snapshot(project_root)))
    print()
    print("Latest session log entry (process_agent.local.md):")
    print(read_latest_session_entry(project_root))
    print()
    if stack:
        kb_hint = f"docs/agent/{stack}-kb/dev-kb/coding-rules.md (code/review/fix) hoặc docs/agent/{stack}-kb/test-kb/test-rules.md (test)"
    else:
        kb_hint = "docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md — resolve `stack` tại design/MANIFEST.md trước (AGENTS.md Level 0)"
    print(
        "Reminder (CLAUDE.md §Session Bootstrap — BẮT BUỘC trước task đầu tiên): đọc AGENTS.md "
        f"Level 1 + {kb_hint} trước khi bắt đầu, rồi báo cáo context theo format "
        "AGENTS.md §Session Bootstrap."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
