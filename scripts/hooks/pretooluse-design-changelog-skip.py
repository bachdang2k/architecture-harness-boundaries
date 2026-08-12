#!/usr/bin/env python3
"""PreToolUse hook — nudge Read of design/**/*.md away from loading trailing Change Log.

Ported idea from learn-adlc-architect/scripts/hooks/pretooluse-design-changelog-skip.sh
(read this file's docstring for the original rationale). Every design/**/*.md doc here ends
with a "## N. Change log" section — an append-only audit trail of past edits, sometimes 20-30%+
of the file — that is irrelevant when the agent only wants current architecture content. This
repo's design tree is nested (design/CHARTER.md, design/design/**, design/contracts/**,
design/product/**), unlike the architect repo's flat design/*.md, so the match is `design/**/*.md`
not `design/*.md`.

Hook cannot truncate what Read returns — it can only block/pass the whole call. Mechanism:
explicit `limit` => agent already scoped the read, pass. No `limit` => block, report the real
Change Log line number + 3 concrete next calls: (1) body only (skip Change Log), (2) tail-only —
last ~10 lines, for "what's the latest recorded decision/status" without the full history table,
(3) full history section, (4) whole file explicitly.

Fail-open: file doesn't exist, or has no Change Log section, or path isn't design/**/*.md.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

CHANGELOG_RE = re.compile(r"^##\s*(?:\d+\.\s*)?change\s*log", re.IGNORECASE)
TAIL_LINES = 10


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[pretooluse-design-changelog-skip] WARN: cannot parse stdin ({e}) — fail-open", file=sys.stderr)
        return 0

    if (payload.get("tool_name") or "") != "Read":
        return 0

    tool_input = payload.get("tool_input") or {}
    target_path = tool_input.get("file_path") or ""
    if not target_path:
        return 0

    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent))
    if target_path.startswith(str(project_root) + os.sep):
        rel_path = target_path[len(str(project_root)) + 1 :]
    else:
        rel_path = target_path

    rel_posix = Path(rel_path).as_posix()
    if not rel_posix.startswith("design/") or not rel_posix.endswith(".md"):
        return 0
    if rel_posix.startswith("design/_archive/"):
        return 0

    if tool_input.get("limit") is not None:
        return 0

    file_path = project_root / rel_path
    if not file_path.is_file():
        return 0

    try:
        lines = file_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return 0

    total_lines = len(lines)
    changelog_line = None
    for i, line in enumerate(lines, start=1):
        if CHANGELOG_RE.match(line):
            changelog_line = i
            break

    if changelog_line is None:
        return 0

    before_changelog = changelog_line - 1
    tail_offset = max(1, total_lines - TAIL_LINES + 1)
    tail_limit = min(TAIL_LINES, total_lines)

    sys.stderr.write(
        f"\n📄 DESIGN-CHANGELOG-SKIP: '{rel_posix}' có section Change Log ở dòng "
        f"{changelog_line}/{total_lines} (audit trail lịch sử từng lần sửa file) — mặc định "
        f"KHÔNG cần load vào context khi chỉ đọc nội dung kiến trúc hiện hành.\n\n"
        f"Ưu tiên Grep trước nếu chỉ cần 1 thông tin cụ thể:\n"
        f"  Grep(pattern: \"<keyword>\", path: \"{rel_posix}\", output_mode: \"content\", -n: true)\n\n"
        f"Resolution (chọn 1):\n"
        f"  1. Chỉ cần nội dung kiến trúc hiện hành (bỏ qua Change Log):\n"
        f"       Read(file_path: \"{rel_posix}\", limit: {before_changelog})\n"
        f"  2. Chỉ cần bản ghi thay đổi GẦN NHẤT (không cần cả lịch sử) — tail cuối file:\n"
        f"       Read(file_path: \"{rel_posix}\", offset: {tail_offset}, limit: {tail_limit})\n"
        f"  3. Cần toàn bộ lịch sử Change Log (nghiên cứu diễn biến quyết định có chủ đích):\n"
        f"       Read(file_path: \"{rel_posix}\", offset: {changelog_line}, "
        f"limit: {total_lines - changelog_line + 1})\n"
        f"  4. Cần cả 2 phần (toàn văn có chủ đích, không phải mặc định):\n"
        f"       Read(file_path: \"{rel_posix}\", limit: {total_lines})\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
