#!/usr/bin/env python3
"""PreToolUse hook — block Edit/Write/MultiEdit outside a subagent's owned_paths.

Companion gate to check_agent_dispatch.py: that hook enforces "right agent
dispatched for the boundary" (fires on the `Agent` tool call). This hook
enforces "the running agent only touches files it owns" (fires on the
subagent's own Edit/Write/MultiEdit calls), using the `agent_type`/`agent_id`
fields Claude Code includes in the hook payload only when the hook fires
inside a subagent execution (see https://code.claude.com/docs/en/hooks.md,
"Common input fields").

Generic by design (matches check_agent_dispatch.py's approach): owned_paths
are NOT hardcoded here. They are read from each agent definition's frontmatter
(`.claude/agents/<agent_type>.md`, key `owned_paths: [...]`). Adding a new
agent or boundary requires no change to this script — only its frontmatter.

Fail-open cases (exit 0, no block):
- No `agent_type` in payload — main session, not a declared subagent. This
  hook does not gate the main session; boundary isolation for the main
  session is a separate concern (self-discipline + AGENTS.md).
- `agent_type` doesn't match a known `.claude/agents/<agent_type>.md` file
  (e.g. built-in agents like `Explore`, `general-purpose`) — not this repo's
  boundary-scoped custom agents.
- Agent frontmatter has no `owned_paths` key — treated as "not migrated /
  no restriction declared" rather than "owns nothing", to avoid silently
  blocking agents that haven't opted in yet.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def parse_frontmatter(agent_md_path: Path) -> dict:
    text = agent_md_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    raw = text[3:end]
    if yaml is None:
        return {}
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def path_matches(rel_path: str, pattern: str) -> bool:
    if pattern.endswith("/**"):
        base = pattern[: -len("/**")]
        return rel_path == base or rel_path.startswith(base + "/")
    if pattern.endswith("/"):
        base = pattern[:-1]
        return rel_path == base or rel_path.startswith(base + "/")
    return rel_path == pattern


def format_error(agent_type: str, allowed: list[str], rel_path: str) -> str:
    return (
        f"\n🚫 BOUNDARY VIOLATION — '{agent_type}' cannot write outside its owned_paths\n\n"
        f"Target: {rel_path}\n\n"
        f"Allowed paths cho '{agent_type}':\n"
        + "\n".join(f"  - {p}" for p in allowed)
        + "\n\n"
        f"Resolution:\n"
        f"  - Nếu thay đổi này thuộc agent khác → dừng, để parent dispatch đúng agent.\n"
        f"  - Nếu owned_paths khai sai/thiếu → sửa frontmatter\n"
        f"    .claude/agents/{agent_type}.md (key owned_paths), không bypass hook.\n"
    )


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[pretooluse-boundary-block] WARN: cannot parse stdin ({e}) — fail-open", file=sys.stderr)
        return 0

    tool_name = payload.get("tool_name") or ""
    if tool_name not in ("Edit", "Write", "MultiEdit"):
        return 0

    agent_type = payload.get("agent_type") or ""
    if not agent_type:
        return 0

    tool_input = payload.get("tool_input") or {}
    target_path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not target_path:
        return 0

    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent))
    agent_md_path = project_root / ".claude" / "agents" / f"{agent_type}.md"
    if not agent_md_path.is_file():
        return 0

    frontmatter = parse_frontmatter(agent_md_path)
    owned_paths = frontmatter.get("owned_paths")
    if not owned_paths or not isinstance(owned_paths, list):
        return 0

    if target_path.startswith(str(project_root) + os.sep):
        rel_path = target_path[len(str(project_root)) + 1 :]
    else:
        rel_path = target_path

    for pattern in owned_paths:
        if isinstance(pattern, str) and path_matches(rel_path, pattern):
            return 0

    sys.stderr.write(format_error(agent_type, owned_paths, rel_path))
    return 2


if __name__ == "__main__":
    sys.exit(main())
