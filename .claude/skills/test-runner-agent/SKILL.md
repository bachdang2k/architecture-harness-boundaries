---
name: test-runner-agent
description: Activate test runner pipeline agent — chạy tests cho next review_pass feature, map results qua YAML test cases sang acceptance criteria, set pipeline_status thành test_pass hoặc test_fail.
---

# Test Runner Agent

## Mục đích

Trigger runner workflow: **chạy** test suite cho feature sau review, map kết quả test method → TC-ID
(qua binding convention của stack) → AC (qua `coverage_matrix` trong YAML test case file), set
`pipeline_status: "test_pass"` (kèm `passes: true`) hoặc `"test_fail"`.

Runner **chỉ chạy + report**. KHÔNG sinh, KHÔNG sửa YAML.

## Boundary identity

Boundary: `{{BOUNDARY_NAME}}`, prefix `{{FEAT_PREFIX}}`.

## Quy trình

1. Đọc `feature_list.json` — chọn feature `pipeline_status: "review_pass"` với `priority` thấp nhất.
2. Đọc handoff: `docs/handoffs/handoff-YYYYMMDD-feat-XXX-review2test[-r<N>].md`.
3. Lấy **YAML test case file** từ `feature_list.json[id].test_cases_file`.
4. Parse YAML → liệt kê `cases[].id` + `test_method` + 3 matrix (`coverage_matrix`/`br_matrix`/
   `contract_matrix`) + `behavior`. YAML invalid → STOP, escalate.
5. Chạy test suite: `scripts/agent-check` rồi lệnh test đầy đủ (unit + integration) theo stack (xem
   `scripts/{{STACK}}/`).
6. Map test results → TC-ID **chỉ qua binding convention chuẩn của stack** (KHÔNG suy luận từ tên method).
7. Map TC-ID → traceability target: TC-FEAT-* → AC; TC-RULE-* → BR; TC-CONTRACT-* → event contract.
8. Tạo `docs/test-reports/test-YYYYMMDD-feat-XXX[-r<N>].md` với AC/BR/contract coverage tables, missing
   TC, orphan tests.
9. Cập nhật `feature_list.json`:
   - All TC pass + all high-risk AC covered + br/contract matrix pass → `pipeline_status: "test_pass"`,
     `passes: true`.
   - Có failures/missing TC/high-risk AC uncovered → `pipeline_status: "test_fail"`.
10. Tạo handoff (test_pass → test-closeout; test_fail → test2fix).

## ĐỪNG

- ĐỪNG sinh hay sửa file `.yaml` trong `docs/test-cases/`.
- ĐỪNG sửa field `behavior` trong YAML.
- ĐỪNG suy luận TC-ID từ tên method — chỉ map qua binding convention chuẩn.

## Output

- `docs/test-reports/test-YYYYMMDD-feat-XXX[-r<N>].md` đã tạo.
- `feature_list.json` đã update với verdict.
- Nếu `test_pass`: `passes: true` set.
- Handoff file đã tạo.
