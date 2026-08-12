#!/usr/bin/env python3
"""PreToolUse hook — enforce correct subagent_type cho boundary-scoped task.

Generic prototype: KHÔNG hardcode service name. Routing rules tự build từ
agent definition filenames trong `.claude/agents/agent-{role}-{boundary}.md`.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

BYPASS_MARKER = "[BYPASS_AGENT_ROUTING]"

# Original pattern: role is non-greedy, boundary is a single hyphen-free
# token. This is correct whenever boundary itself has no internal hyphen —
# including hyphenated ROLE names like "test-author" (role backtracks to
# absorb it, boundary stays the trailing single word).
AGENT_FILE_RE = re.compile(r"^agent-(?P<role>[a-z0-9]+(?:-[a-z0-9]+)*?)-(?P<boundary>[a-z0-9]+)\.md$")


def discover_routing(agents_dir: Path, known_boundary: str | None = None) -> dict[str, list[str]]:
    """Evidence-based dirname resolution: SOURCE's original pattern silently
    mis-parses when the boundary itself contains a hyphen (e.g.
    "messaging-push-service" split as role="dev-messaging-push",
    boundary="service") — no regex can distinguish a hyphenated role from a
    hyphenated boundary from the filename shape alone, since both
    "test-author-gen" (hyphenated role, single-word boundary) and
    "dev-messaging-push-service" (single word role, hyphenated boundary) look
    the same in general. Fix: when `known_boundary` (this repo's own directory
    name — each harness repo is scoped to exactly one boundary) matches the
    filename as a literal trailing suffix, use that split instead of guessing.
    Falls back to the original single-word-boundary heuristic when the
    filename doesn't end with "-{known_boundary}" (covers any agent file that
    legitimately uses a different convention)."""
    routes: dict[str, list[str]] = {}
    if not agents_dir.is_dir():
        return routes
    for path in sorted(agents_dir.glob("agent-*.md")):
        stem = path.stem  # e.g. "agent-dev-messaging-push-service"
        rest = stem[len("agent-"):] if stem.startswith("agent-") else None
        if rest is None:
            continue
        boundary = None
        role = None
        if known_boundary and rest.endswith("-" + known_boundary):
            role = rest[: -(len(known_boundary) + 1)]
            boundary = known_boundary
        else:
            m = AGENT_FILE_RE.match(path.name)
            if m:
                role, boundary = m.group("role"), m.group("boundary")
        if not boundary or not role:
            continue
        routes.setdefault(boundary, []).append(path.stem)
    return routes


def discover_feat_prefix(project_root: Path, boundary: str) -> str | None:
    """Derive the real FEAT-<PREFIX>- id prefix used by this boundary from evidence
    (feature_list.json or design/product/feats/*.md filenames), instead of assuming
    prefix == boundary directory name. Convention across this ADLC: boundary dir name
    (e.g. "messaging-push-service") often != FEAT prefix (e.g. "PUSH") — hardcoding
    FEAT-<BOUNDARY.upper()>- would silently never match. Gracefully returns None
    (no crash) when feature_list.json is empty/missing and design/product/feats/
    has no FEAT files yet — expected state for a freshly scaffolded template."""
    feature_list = project_root / "feature_list.json"
    if feature_list.is_file():
        try:
            data = json.loads(feature_list.read_text(encoding="utf-8"))
            for feat in data.get("features", []):
                fid = feat.get("id", "")
                m = re.match(r"^FEAT-([A-Z0-9]+)-\d+$", fid)
                if m:
                    return m.group(1)
        except (OSError, json.JSONDecodeError):
            pass
    feats_dir = project_root / "design" / "product" / "feats"
    if feats_dir.is_dir():
        for f in sorted(feats_dir.glob("FEAT-*.md")):
            m = re.match(r"^FEAT-([A-Z0-9]+)-\d+", f.stem)
            if m:
                return m.group(1)
    return None


def boundary_keyword_pattern(boundary: str, feat_prefix: str | None) -> re.Pattern[str]:
    bl = re.escape(boundary.lower())
    parts = [rf"/{bl}/", rf"\.{bl}\."]
    if feat_prefix:
        fp = re.escape(feat_prefix.upper())
        parts.append(rf"FEAT-{fp}-")
        parts.append(rf"TC-FEAT-{fp}")
    return re.compile(rf"({'|'.join(parts)})", re.IGNORECASE)


def format_error(boundary: str, allowed: list[str], current: str, matched_keywords: list[str]) -> str:
    return (
        f"\n🚫 BOUNDARY TASK DETECTED — wrong subagent_type\n\n"
        f"Prompt matched boundary '{boundary}' keywords: {matched_keywords}\n"
        f"Current subagent_type: '{current}'\n\n"
        f"Required: subagent_type phải là một trong:\n"
        + "\n".join(f"  - {a}" for a in allowed)
        + "\n\n"
        f"Bypass (research/audit non-impl):\n"
        f"  Thêm marker {BYPASS_MARKER} vào prompt.\n\n"
        f"Fix subagent_type và retry.\n"
    )


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[check_agent_dispatch] WARN: cannot parse stdin ({e}) — fail-open", file=sys.stderr)
        return 0

    tool_input = payload.get("tool_input") or {}
    subagent_type = tool_input.get("subagent_type") or ""
    prompt = tool_input.get("prompt") or ""

    if BYPASS_MARKER in prompt:
        return 0

    project_root = os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parent.parent.parent)
    # Each harness repo is scoped to exactly one boundary; its own directory name
    # is strong evidence of that boundary's real (possibly hyphenated) identifier.
    known_boundary = Path(project_root).name
    agents_dir = Path(project_root) / ".claude" / "agents"

    try:
        routes = discover_routing(agents_dir, known_boundary)
    except OSError as e:
        print(f"[check_agent_dispatch] WARN: cannot scan {agents_dir} ({e}) — fail-open", file=sys.stderr)
        return 0

    if not routes:
        return 0

    for boundary, allowed in routes.items():
        feat_prefix = discover_feat_prefix(Path(project_root), boundary)
        pat = boundary_keyword_pattern(boundary, feat_prefix)
        matches = pat.findall(prompt)
        if not matches:
            continue
        if subagent_type in allowed:
            return 0
        sys.stderr.write(format_error(boundary, allowed, subagent_type, list(set(matches))))
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
