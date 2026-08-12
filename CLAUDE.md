# CLAUDE.md

File này là entry point cho Claude Code. [`AGENTS.md`](AGENTS.md) là source of truth — đọc file đó
trước mọi task. CLAUDE.md chỉ forward về AGENTS.md và liệt kê slash commands.

## Source Of Truth

**[`AGENTS.md`](AGENTS.md) là source of truth cho toàn bộ repo.** CLAUDE.md không thêm rules, workflow,
hay architecture notes.

## Session Bootstrap — BẮT BUỘC trước task đầu tiên

> **MANDATORY READ trước mọi tác vụ code/review/test/fix:**
> `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md` — R-list + FORBIDDEN + HEX-rules (hoặc tương đương
> theo stack). Không được skip dù task đơn giản.

1. Đọc [`AGENTS.md`](AGENTS.md) (toàn bộ Level 0 + Level 1).
2. Xác định `stack` (Level 0) từ `design/MANIFEST.md`.
3. Code/review/fix: đọc `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`. Viết
   test: đọc `docs/agent/{{STACK}}-kb/test-kb/test-rules.md`.
4. Kiểm tra [`process_agent.local.md`](process_agent.local.md):
   - Chưa có → đọc [`process_agent.md`](process_agent.md), tạo `process_agent.local.md`.
   - Đã có → đọc entry mới nhất (đầu file).
5. Báo cáo context:

```
Đã đọc process_agent.local.md. Hiểu rằng:
- Boundary: {{BOUNDARY_NAME}} (stack: {{STACK}})
- Sessions trước: [tóm tắt từ entry mới nhất]
- Feature tiếp theo: [feature passes:false priority thấp nhất, hoặc "tất cả pass"]
- Trạng thái: [tests pass/fail, blockers nếu có]
Sẵn sàng [action cụ thể].
```

**Không được skip bước này dù user đưa task ngay lập tức.**

## Session Closeout — BẮT BUỘC trước khi kết thúc session

1. Thêm entry mới lên **đầu file** [`process_agent.local.md`](process_agent.local.md).
2. Báo cáo đã update xong.

## Slash Commands (Skills)

| Command | Mục đích |
|---|---|
| `/workflow-intake` | Kiểm tra readiness trước khi implement |
| `/feature-list-generator` | Sinh hoặc refresh [`feature_list.json`](feature_list.json) từ `design/product/feats/*.md` |
| `/feature-list-validator` | Validate [`feature_list.json`](feature_list.json) |
| `/codegen-executor` | Implement feature theo FEAT/HLD-first workflow |
| `/api-verification` | Verify feature sau codegen |
| `/api-spec-generator` | Detect API contract thiếu + escalate (KHÔNG tự generate API-SPEC — contract là ratified từ architect) |
| `/feature-closeout` | Close feature sau khi verify pass |
| `/brainstorming` | Thiết kế trước khi implement |
| `/dev-agent` | Pipeline: implement feature (production code only) → `dev_done` |
| `/review-agent` | Pipeline: tri-mode — default `dev-review` + `--mode test-plan-review` + `--mode test-code-review` |
| `/test-designer-agent` | Pipeline: sinh YAML test case file (`pending` → `test_plan_pending`) |
| `/test-author-agent` | Pipeline: viết test code (`test_plan_pass` → `test_authored`, test path only) |
| `/test-runner-agent` | Pipeline: chạy tests cho feature `review_pass`, set `test_pass/test_fail` |
| `/test-agent` | Deprecated alias → forwards to `/test-runner-agent` |
| `/fix-agent` | Pipeline: fix findings `review_fail/test_fail` → `dev_done` |
| `/dev-lite` | Lightweight: feature NHỎ additive — 1 session |
| `/bugfix` | Lightweight: bug QC trên feature đã `test_pass` |
| `/checklist-author` | Sinh review checklist trước dev-review round |
| `/checklist-critic` | Critic review checklist trước khi dùng làm gate |
| `/testplan-critic` | Critic đối chiếu YAML test plan vs FEAT §4 AC + BR trước khi review-agent chạy test-plan-review |
| `/change-request-creator` | Tạo CR node khi cần đổi contract/scope đã ratify |
| `/change-request-implementer` | Implement CR đã approved |
| `/log-review` | Audit logging quality, read-only report-only |
| `/init-harness-base` | Reference cấu trúc harness (đã init sẵn trong sample này — dùng khi bootstrap boundary hoàn toàn mới) |
