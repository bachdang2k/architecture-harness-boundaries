---
name: init-harness-base
description: Reference cấu trúc harness đã có sẵn trong sample này (harness-boundaries), dùng khi bootstrap 1 boundary hoàn toàn mới từ harness-boundaries qua PORT-GUIDE.md. Repo này TỰ THÂN đã là kết quả init — KHÔNG chạy skill này để "init lại chính repo này".
---

# Init Harness Base (reference — dùng khi port sang TARGET mới)

## Tổng quan

`harness-boundaries` **TỰ THÂN là kết quả** của việc dựng harness đa-stack — không có generator script để
"init lại" repo này. Skill này giữ lại làm tài liệu tham khảo cấu trúc harness đầy đủ, dùng khi bạn đang ở
một TARGET repo khác và cần bootstrap harness từ đầu bằng cách port từ `harness-boundaries`.

**Nếu bạn đang ở TARGET repo khác** (không phải `harness-boundaries`): dùng [PORT-GUIDE.md](../../../PORT-GUIDE.md)
ở root `harness-boundaries` — đó là prompt tự chứa, đầy đủ Bước 0-6, thiết kế đúng cho việc này.

## Harness hiện có trong sample này

- `AGENTS.md`: rule cho AI coding agents (Level 0 Stack Resolver + Level 1/2/3, source-of-truth map trỏ
  `design/**`).
- `CLAUDE.md`: entry point Claude Code, forward về AGENTS.md.
- `README.md`, `ARCHITECTURE.md`.
- `process_agent.md`: template session tracking.
- `feature_list.json` (generate từ `design/product/feats/FEAT-*.md` — chưa có trong sample vì `design/`
  chỉ có `.gitkeep`).
- `workflow.json`: pipeline config + field `stack`.
- `design/**`: source-of-truth (CHARTER, MANIFEST, product/, design/, contracts/, tracking/) — sample này
  để trống có chủ đích (`.gitkeep` only). TARGET thật sẽ có nội dung.
- `docs/change-requests/`, `docs/handoffs/`, `docs/exec-plans/`, `docs/decisions/`, `docs/review/`,
  `docs/test-cases/`, `docs/test-reports/`, `docs/bugfixes/`: loop lifecycle.
- `docs/QUALITY.md`, `docs/SECURITY.md`, `docs/RELIABILITY.md`: non-functional guardrails.
- `docs/agent/{java,golang,nextjs}-kb/`: stack-specific dev-kb/test-kb.
- `scripts/agent-check`, `scripts/test`, `scripts/lint` (kèm naming lint gate dispatch theo stack),
  `scripts/format`: stable commands cho agents và CI, tự detect build tool.
- `examples/{java,golang,nextjs}-skeleton/`: skeleton project mẫu tối giản, KHÔNG business code.

## Nếu cần bootstrap boundary mới (TARGET khác, không phải repo này)

1. Dùng [PORT-GUIDE.md](../../../PORT-GUIDE.md) — quy trình port đầy đủ đã thiết kế cho case này.
2. Xác định `stack` của TARGET TRƯỚC (Bước 0.x trong PORT-GUIDE.md) — quyết định `{stack}-kb/` nào dùng
   làm nguồn.
3. Inspect TARGET repo hiện tại bằng `git status --short` và danh sách file root trước khi port — nếu
   TARGET đã có file cùng tên, đọc trước và merge cẩn thận, KHÔNG overwrite.
4. Chạy validation cuối: `scripts/agent-check` tại TARGET.

## Defaults

- Ngôn ngữ docs: Tiếng Việt là chính, giữ English cho technical terms.
- `process_agent.local.md` gitignored — session log local của từng developer.
