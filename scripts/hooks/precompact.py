#!/usr/bin/env python3
"""PreCompact hook — pin pipeline state into the compaction summary.

Idea ported from learn-adlc-architect/scripts/hooks/precompact.sh, adapted from
api-messaging-gen-service's precompact.py (which hardcoded boundary name
"api-messaging-gen-service"). This repo is the stack-agnostic SOURCE template — boundary name is
derived from this directory's basename (same evidence-based approach as sessionstart.py and
scripts/hooks/check_agent_dispatch.py), not hardcoded.

Context compaction can drop which feature/gate is active and what the last session's handoff said;
this pins a compact snapshot (pipeline status per feature + the latest session log's "next steps"
section + known doc_drift notes) so that survives. Read-only, no gating.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path


def load_feature_list(project_root: Path) -> dict:
    fl_path = project_root / "feature_list.json"
    if not fl_path.is_file():
        return {}
    try:
        return json.loads(fl_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def pipeline_snapshot_lines(data: dict) -> list[str]:
    features = data.get("features", [])
    if not features:
        return ["  (no features / feature_list.json unreadable)"]
    return [
        f"  - {f.get('id', '?')}: {f.get('pipeline_status', '?')} (passes={f.get('passes', False)})"
        for f in features
    ]


def doc_drift_lines(data: dict) -> list[str]:
    lines = []
    for f in data.get("features", []):
        notes = f.get("notes")
        if notes:
            preview = notes if len(notes) <= 150 else notes[:150] + "…"
            lines.append(f"  - {f.get('id', '?')}: {preview}")
    return lines


def latest_next_steps(project_root: Path) -> str:
    pal_path = project_root / "process_agent.local.md"
    if not pal_path.is_file():
        return "(process_agent.local.md not found)"

    text = pal_path.read_text(encoding="utf-8")
    headers = [m.start() for m in re.finditer(r"^## Session #", text, re.MULTILINE)]
    if not headers:
        return "(no '## Session #' entry found)"

    end = headers[1] if len(headers) > 1 else len(text)
    latest = text[headers[0]:end]

    m = re.search(r"### Hướng dẫn session tiếp theo\n(.*)", latest, re.DOTALL)
    if not m:
        return "(no 'Hướng dẫn session tiếp theo' section in latest entry)"
    body = m.group(1).strip()
    return body if len(body) <= 1500 else body[:1500] + "\n… (truncated)"


def main() -> int:
    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent))
    boundary_name = project_root.name
    data = load_feature_list(project_root)

    lines = [f"=== PIN: {boundary_name} pipeline state survives compaction ==="]
    lines.append("")
    lines.append("Pipeline snapshot:")
    lines.extend(pipeline_snapshot_lines(data))

    drift = doc_drift_lines(data)
    if drift:
        lines.append("")
        lines.append("Known doc_drift notes (escalate upstream, không tự bịa):")
        lines.extend(drift)

    lines.append("")
    lines.append("Latest session log — 'Hướng dẫn session tiếp theo':")
    lines.append(latest_next_steps(project_root))

    lines.append("")
    lines.append("Reminders:")
    lines.append("- design/** là read-only cho code repo — thiếu artifact thì escalate, không tự bịa.")
    lines.append("- Boundary isolation: agent chỉ modify file thuộc owned_boundary/owned_paths (AGENTS.md).")
    lines.append("- Session end: cập nhật process_agent.local.md entry mới nhất trước khi kết thúc.")
    lines.append("")
    lines.append("=== END PIN ===")

    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
