---
name: fix-agent
description: Activate {{BOUNDARY_NAME}} fix pipeline agent — đọc review hoặc test findings, fix root cause, thêm regression tests, reset pipeline_status về dev_done.
---

# Fix Agent

## Mục đích

Trigger `agent-fix-{{BOUNDARY_NAME}}` workflow: đọc findings từ review hoặc test report, fix root
cause, thêm regression tests, reset `pipeline_status: "dev_done"`.

## Quy trình

1. Đọc `feature_list.json` — chọn feature có `pipeline_status: "review_fail"` hoặc `"test_fail"` với `priority` thấp nhất.
2. Nếu không có → báo cáo và dừng.
3. Đọc findings — chọn **round cao nhất**:
   - Review fail: `docs/handoffs/handoff-YYYYMMDD-feat-XXX-review2fix[-r<N>].md` + `docs/review/review-YYYYMMDD-feat-XXX[-r<N>].md`
   - Test fail: `docs/handoffs/handoff-YYYYMMDD-feat-XXX-test2fix[-r<N>].md` + `docs/test-reports/test-YYYYMMDD-feat-XXX[-r<N>].md`
4. Đọc để hiểu expected behavior: bug/finding description → FEAT §4 (`source_refs`) → BR → HLD/domain-model.
5. **Khi invoke sau `test_fail`: classify failure trước khi fix.**
   Với mỗi failure trong test report + YAML test case file:
   - `code_fault` → assert sai vì code logic sai → fix production code.
   - `test_plan_fault` → expected trong YAML sai vì FEAT/BR diễn giải sai → fix YAML (ghi rõ, không silent edit).
   - `test_fixture_fault` → data/setup test sai → fix test code.
6. Root cause analysis cho từng finding.
7. Implement fix theo classification — scope trong `{{BOUNDARY_NAME}}` boundary, không thêm feature mới.
8. Thêm regression test: phải fail trước fix, pass sau fix.
9. Verify: chạy build/test command theo stack (`scripts/{{STACK}}/`), rồi `scripts/agent-check`.
10. Tạo `docs/bugfixes/bugfix-YYYYMMDD-feat-XXX-FNN[-r<N>].md` cho mỗi finding, kèm classification.
11. Cập nhật `feature_list.json`: `pipeline_status: "dev_done"`
12. Tạo `docs/handoffs/handoff-YYYYMMDD-feat-XXX-fix2review[-r<N>].md`.
13. Commit: `fix({{BOUNDARY_NAME}}): fix FEAT-{{FEAT_PREFIX}}-XXX <short root cause description>`

## ĐỪNG

- ĐỪNG silent edit YAML test case file. Mọi edit YAML do `test_plan_fault` PHẢI có entry trong bugfix note + handoff `Designer feedback`.
- ĐỪNG đổi field `behavior` trong YAML — CR scope của designer.
- ĐỪNG xoá hoặc thêm `cases[]`/`negative_cases[]` mới trong YAML.
- ĐỪNG skip classification step khi handle `test_fail`.

## Output

- Fixes đã implement với regression tests.
- `docs/bugfixes/bugfix-YYYYMMDD-feat-XXX-FNN[-r<N>].md` đã tạo.
- `feature_list.json` reset về `dev_done`.
- `docs/handoffs/handoff-YYYYMMDD-feat-XXX-fix2review[-r<N>].md` đã tạo.
- Commit tạo thành công.
