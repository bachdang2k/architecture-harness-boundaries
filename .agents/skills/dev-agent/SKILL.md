---
name: dev-agent
description: Activate {{BOUNDARY_NAME}} dev pipeline agent — chọn next pending feature, implement từ HLD/FEAT/BR, set pipeline_status thành dev_done, và tạo dev2review handoff.
---

# Dev Agent

## Mục đích

Trigger `agent-dev-{{BOUNDARY_NAME}}` workflow: implement feature từ FEAT/HLD/BR, set
`pipeline_status: "dev_done"`, tạo handoff cho review.

## Quy trình

1. Đọc `feature_list.json` — chọn feature có `passes: false` **và** `pipeline_status: "pending"` với `priority` thấp nhất.
2. Nếu không có feature thỏa mãn → báo cáo và dừng.
3. Xác định work type: first-time codegen → FEAT §4 AC (canonical, boundary này không có US/PRD/LLD layer) → BR → HLD/domain-model/data-contract. Đọc theo thứ tự đó từ `feature_list.json[id].source_refs`.
4. Đọc [AGENTS.md](../../../AGENTS.md) (Rules + Source-of-truth, gồm Level 0 Stack Resolver) và `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.
5. Implement feature theo `agent-dev-{{BOUNDARY_NAME}}` workflow trong [.agents/agents/agent-dev-{{BOUNDARY_NAME}}.md](../../agents/agent-dev-{{BOUNDARY_NAME}}.md).
6. Sau khi implement xong, chạy build/test command theo stack (xem `scripts/{{STACK}}/` và
   `docs/agent/{{STACK}}-kb/dev-kb/library-ref.md`) → phải pass, rồi `scripts/agent-check` → phải pass.
7. Cập nhật `feature_list.json`: `pipeline_status: "dev_done"`
8. Tạo `docs/handoffs/handoff-YYYYMMDD-feat-XXX-dev2review[-r<N>].md`, KHÔNG overwrite.
9. Commit: `feat({{BOUNDARY_NAME}}): implement FEAT-{{FEAT_PREFIX}}-XXX <description>`

## Output

- Feature đã implement
- `feature_list.json` đã update với `pipeline_status: "dev_done"`
- `docs/handoffs/handoff-YYYYMMDD-feat-XXX-dev2review[-r<N>].md` đã tạo
- Commit tạo thành công
- Root `docs/handoffs/` là active/current; archive terminal handoff vào `docs/handoffs/completed/` sau khi downstream review đã consume.
