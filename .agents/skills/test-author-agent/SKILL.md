---
name: test-author-agent
description: Activate test author pipeline agent — viết test code từ YAML test plan đã review (test_plan_pass), bind identifier ↔ TC-ID theo test-kb, set pipeline_status thành test_authored, handoff sang review-agent (mode test-code-review).
---

# Test Author Agent

## Mục đích

Viết **test code** (theo stack — JUnit cho Java, `_test.go` cho Go, Vitest/Jest cho Next.js) từ YAML test
plan đã review — KHÔNG sinh YAML (designer), KHÔNG chạy/chấm test (runner), KHÔNG sửa production code
(dev-agent).

Owner agent def: [agent-testauthor-{{BOUNDARY_NAME}}](../../agents/agent-testauthor-{{BOUNDARY_NAME}}.md).

## Boundary (BẮT BUỘC)

- CHỈ edit test path đúng convention stack. Read production code OK; Edit/Write production code =
  VIOLATION.
- KHÔNG sửa `docs/test-cases/*.yaml`.

## Quy trình

1. **Load Test KB** (BẮT BUỘC): `docs/agent/{{STACK}}-kb/test-kb/test-rules.md`,
   `docs/agent/{{STACK}}-kb/test-kb/test-naming.md`, template theo layer trong
   `docs/agent/{{STACK}}-kb/test-kb/templates/`.
2. **Chọn feature** `pipeline_status: test_plan_pass` (hoặc `test_code_fail`) priority thấp nhất.
3. **Detect mode**: retrofit (code sẵn) vs TDD (chưa có code).
4. **Viết test** theo template + YAML: mỗi case → 1 test method + binding TC-ID đúng convention stack
   (`@DisplayName("TC-<ID> — <mô tả VN>")` cho Java; comment/table-driven name cho Go; `test.each`/
   `describe` name cho Next.js). Fresh fixture/method, given-when-then.
5. **Validation checklist** (xem agent def — TV1-TVn theo stack).
6. **Verify**: chạy compile/build test + test suite scoped tới feature + coverage check script theo stack
   (`scripts/{{STACK}}/check-test-coverage.*`).
7. **Update** `feature_list.json[id].pipeline_status: "test_authored"`.
8. **Handoff** `docs/handoffs/handoff-YYYYMMDD-feat-XXX-author2review[-r<N>].md`.
9. **Task** cho review: `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → test-code-review`.
10. **Commit** chỉ test path: `test({{BOUNDARY_NAME}}): author tests FEAT-{{FEAT_PREFIX}}-XXX <short> (bind TC-...)`.

## ĐỪNG

- ĐỪNG sửa production code hay file ngoài test path đúng convention stack.
- ĐỪNG sinh/sửa YAML test case.
- ĐỪNG dùng assertion helper tự chế — dùng assertion library canonical của stack (xem test-rules.md).
- ĐỪNG mutate DB/broker/cache thật.
- ĐỪNG mark `passes: true` / `test_pass`.
- ĐỪNG viết test outbox/inbox theo mechanism khác thiết kế thật.

## Output

- Test code trong path test đúng convention stack.
- `feature_list.json[id].pipeline_status: "test_authored"`.
- Handoff `author2review`.
- Task cho `/review-agent --mode test-code-review`.
