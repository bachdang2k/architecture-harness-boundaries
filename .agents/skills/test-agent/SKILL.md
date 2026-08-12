---
name: test-agent
description: Deprecated alias — forwards to /test-runner-agent.
---

# Test Agent (DEPRECATED ALIAS)

**DEPRECATED — dùng [`/test-runner-agent`](../test-runner-agent/SKILL.md) thay thế.**

Tên cũ `test-agent` ambiguous (chạy tests hay sinh test cases?). Agent được tách thành:

- [`/test-designer-agent`](../test-designer-agent/SKILL.md) — sinh YAML test case file.
- [`/test-runner-agent`](../test-runner-agent/SKILL.md) — chạy test suite + map result sang AC.

## Migration

| Bạn đang gọi | Dùng thay | Ghi chú |
|---|---|---|
| `/test-agent` (chạy tests) | `/test-runner-agent` | Same behavior, rename only |
| `/test-agent` (cần sinh test cases) | `/test-designer-agent` | Owner của `docs/test-cases/*.yaml` |
