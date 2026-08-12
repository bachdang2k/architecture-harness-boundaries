# Ecosystem Sync

[AGENTS.md](../../AGENTS.md) là source-of-truth cho cả Codex và Claude Code ecosystems. Skills, commands,
và concrete agents phải luôn tồn tại ở cả hai bên.

## Mapping

| Codex | Claude Code |
|---|---|
| `.agents/skills/<name>/SKILL.md` | `.claude/skills/<name>/SKILL.md` |
| `.agents/agents/agent-<name>.md` | `.claude/agents/agent-<name>.md` |
| [AGENTS.md](../../AGENTS.md) (pointers) | [CLAUDE.md](../../CLAUDE.md) → forward sang [AGENTS.md](../../AGENTS.md) |

Nội dung phải tương đương về behavior. Frontmatter/tool names có thể khác theo runtime (`read_file`/
`shell` của Codex so với `Read`/`Bash` của Claude Code), nhưng workflow, source-of-truth, permission, và
exit criteria phải đồng bộ.

### Sub-folder sync rules

Mỗi skill có thể chứa sub-folder ngoài `SKILL.md`. Quy tắc sync:

| Sub-folder | Sync sang Claude? | Lý do |
|---|---|---|
| `scripts/` | ✅ Có — copy nguyên | Runtime artifacts; SKILL.md của Claude version trỏ vào `.claude/skills/<name>/scripts/` |
| `agents/openai.yaml` | ❌ Không | Codex-specific interface config; không áp dụng cho Claude Code |

> **Path trong SKILL.md phải khác nhau giữa 2 runtime**: `.agents/SKILL.md` dùng
> `.agents/skills/<name>/scripts/`; `.claude/SKILL.md` dùng `.claude/skills/<name>/scripts/`.

> **Templates không sync**: `AGENT_*_TEMPLATE.md` trong `.agents/agents/` là internal tooling, không copy
> sang `.claude/agents/`.

## Khi thêm skill mới

1. Thêm nội dung vào [AGENTS.md](../../AGENTS.md) (source-of-truth).
2. Tạo `.agents/skills/<name>/SKILL.md` và các sub-folder cần thiết.
3. Copy sang `.claude/skills/<name>/SKILL.md`; copy `scripts/` nếu có; **không** copy `agents/openai.yaml`.
4. Điều chỉnh path `scripts/` trong `.claude/SKILL.md` trỏ về `.claude/skills/<name>/scripts/`.
5. Cập nhật bảng slash commands trong [CLAUDE.md](../../CLAUDE.md).
6. Chạy `scripts/agent-check` để validate parity.

## Khi thêm concrete agent mới

1. Thêm nội dung vào [AGENTS.md](../../AGENTS.md) (source-of-truth).
2. Tạo `.agents/agents/agent-<name>.md`.
3. Copy sang `.claude/agents/agent-<name>.md`, điều chỉnh frontmatter/tool names theo runtime nếu cần,
   nhưng giữ workflow behavior giống nhau.
4. Chạy `scripts/agent-check` để validate parity.

## Quy tắc parity

`scripts/agent-check` enforce bidirectional parity qua `scripts/sync-skills --check`:
- Mỗi `.agents/skills/<name>/SKILL.md` → phải có `.claude/skills/<name>/SKILL.md`
- Mỗi `.claude/skills/<name>/SKILL.md` → phải có `.agents/skills/<name>/SKILL.md`
- Mỗi `.agents/agents/agent-<name>.md` → phải có `.claude/agents/agent-<name>.md`
- Mỗi `.claude/agents/agent-<name>.md` → phải có `.agents/agents/agent-<name>.md`

**Không thêm rules, workflow, hay architecture notes vào [CLAUDE.md](../../CLAUDE.md)** — những thứ đó
thuộc về `docs/agent/`.
