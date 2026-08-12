---
name: review-agent
description: Activate {{BOUNDARY_NAME}} review pipeline agent — review next dev_done feature theo HLD/BR/coding rules, set pipeline_status thành review_pass hoặc review_fail.
---

# Review Agent

## Mục đích

Trigger `agent-review-{{BOUNDARY_NAME}}` workflow: review feature code, tạo review report, set
`pipeline_status: "review_pass"` hoặc `"review_fail"`.

Hỗ trợ **3 modes**:
- `dev-review` (default — code review production sau `dev_done`).
- `test-plan-review` (review YAML test case file sau `test-designer-agent` sinh).
- `test-code-review` (review test code sau `test-author-agent` viết).

## Mode selection

Detect mode từ argument hoặc trigger context:
- `--mode dev-review` (hoặc không có flag) → code review flow.
- `--mode test-plan-review --file docs/test-cases/<FILE>.yaml` → test plan review flow.
- `--mode test-code-review` → test code review flow.

## Quy trình (mode dev-review — default)

1. Đọc `feature_list.json` — chọn feature có `pipeline_status: "dev_done"` với `priority` thấp nhất.
2. Nếu không có → báo cáo và dừng.
3. Đọc handoff: `docs/handoffs/handoff-YYYYMMDD-feat-XXX-dev2review[-r<N>].md` — chọn round cao nhất.
4. Đọc FEAT §4 AC canonical + BR refs từ `feature_list.json[id].source_refs`.
5. Đọc [AGENTS.md](../../../AGENTS.md), `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.
6. Chạy review checklist từ `agent-review-{{BOUNDARY_NAME}}`
   ([.agents/agents/agent-review-{{BOUNDARY_NAME}}.md](../../agents/agent-review-{{BOUNDARY_NAME}}.md)):
   - Architecture compliance, boundary isolation, coding conventions
   - Security, hardcoded values, outbox/inbox pattern correctness
   - AC coverage
7. Chạy build/test command theo stack (`scripts/{{STACK}}/`), rồi `scripts/agent-check`.
8. Tạo `docs/review/review-YYYYMMDD-feat-XXX[-r<N>].md` với verdict + findings.
9. Cập nhật `feature_list.json`: `pipeline_status: "review_pass"` hoặc `"review_fail"`
10. Tạo handoff (cùng round): `review_pass` → `review2test`; `review_fail` → `review2fix`.

## Mode: test-plan-review

Trigger sau khi `test-designer-agent` sinh YAML test case file.

### Inputs

- File YAML: `docs/test-cases/<file>.yaml`.
- Source artifacts theo `feature_list.json[id].source_refs`: FEAT §4 AC, BR, HLD/domain-model/data-contract.
- Handoff: `docs/handoffs/handoff-YYYYMMDD-feat-XXX-design2review[-r<N>].md`.

### Quy trình

1. Đọc YAML file + source artifacts.
2. Chạy validator: `bash scripts/java/check-test-coverage.sh --schema-only <file>` (hoặc script tương ứng
   dưới `scripts/{{STACK}}/` nếu stack khác Java).
3. Check **coverage**: mỗi AC trong FEAT §4 xuất hiện trong `coverage_matrix`.
4. Check **risk**: mỗi AC có `risk`; high mà `status: residual` → FAIL.
5. Check **br_matrix/contract_matrix**: `br` tồn tại trong `design/product/business-rules/`; `TC-RULE-*`/
   `TC-CONTRACT-*` đúng namespace + layer; contract ref khớp `design/contracts/event/*.md`.
6. Check **edge case**: so sánh cases với FEAT §4 — đề xuất case còn thiếu (dedupe, retry, state-machine
   backward regression, tùy business rule của boundary).
7. Check outbox/inbox test đúng mechanism thật của TARGET (xem `messaging_kit.md`), không generic pattern.
8. Output: `docs/review/test-plan-review-<id>-YYYYMMDD[-r<N>].md` — verdict `pass`/`fail`.
9. Cập nhật `pipeline_status`: pass → `test_plan_pass`; fail → `test_plan_fail`.
10. Handoff: pass → `testplan-pass`; fail → `testplan2design`.

### ĐỪNG

- ĐỪNG sửa YAML trực tiếp — comment trong review doc.
- ĐỪNG đổi `behavior` field.

## Mode: test-code-review

Trigger sau khi `test-author-agent` viết test code (`pipeline_status: test_authored`).

### Quy trình

1. Đọc test code + YAML plan + test-kb rules (`docs/agent/{{STACK}}-kb/test-kb/test-rules.md`,
   `docs/agent/{{STACK}}-kb/test-kb/test-naming.md`).
2. Check T-rule compliance + outbox/inbox mechanism đúng (nếu feature touch).
3. Check boundary: `git diff --name-only` chỉ chạm test path đúng convention stack (`src/test/java/**` cho
   Java, `*_test.go` cho Go, `*.test.tsx`/`__tests__/` cho Next.js).
4. Check TC binding: `bash scripts/java/check-test-coverage.sh` (hoặc tương đương stack).
5. Chạy build/test command scoped tới feature theo stack.
6. Output: `docs/review/test-code-review-feat-XXX-YYYYMMDD[-r<N>].md`.
7. Cập nhật `pipeline_status`: pass → `test_code_pass`; fail → `test_code_fail`.
8. Handoff: pass → `testcode-pass`; fail → `testcode2author`.

### ĐỪNG

- ĐỪNG sửa test code trực tiếp.
- ĐỪNG sửa production code hay YAML test case.

## Output

- Mode `dev-review`: `docs/review/review-YYYYMMDD-feat-XXX[-r<N>].md` + `feature_list.json` update + handoff.
- Mode `test-plan-review`: `docs/review/test-plan-review-<id>-YYYYMMDD[-r<N>].md` + update + handoff.
- Mode `test-code-review`: `docs/review/test-code-review-feat-XXX-YYYYMMDD[-r<N>].md` + update + handoff.
- Root artifact folders are active/current. Completed archives live under `completed/`.
