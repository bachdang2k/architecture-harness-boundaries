---
name: feature-list-validator
description: Validate feature_list.json schema, required fields, traceability refs, priorities, và pass-state rules. Dùng trước codegen, trước closeout, và mỗi khi feature_list.json thay đổi.
---

# Feature List Validator

## Mục đích

Bảo vệ `feature_list.json` như execution contract ổn định cho agents.

## Quy trình

1. Chạy `scripts/validate-feature-list feature_list.json` nếu script tồn tại.
2. Xác nhận root object có `schema_version`, `boundary` (= `{{BOUNDARY_NAME}}`, KHÔNG có `prd_id` —
   boundary này không có PRD layer), `generated_from`, và `features`.
3. Xác nhận mỗi feature có `id` (`FEAT-{{FEAT_PREFIX}}-NNN`), `title`, `summary`, `priority`, `source_refs`,
   `passes`, `pipeline_status`; `dod` + `test_cases_file` bắt buộc khi rời pending.
4. Xác nhận `source_refs.feat` không rỗng (trỏ tới `design/product/feats/FEAT-{{FEAT_PREFIX}}-NNN.md`).
5. Xác nhận `acceptance_criteria`/`test_steps` KHÔNG xuất hiện inline trong feature_list — AC canonical
   sống trong FEAT §4, KHÔNG duplicate.
6. Xác nhận `passes` là boolean. Field này chỉ được thành `true` sau khi verification evidence đã được ghi.

## Xử lý khi fail

Nếu validation fail:

- Không tiếp tục codegen.
- Fix schema hoặc regenerate file.
- Ghi unresolved source gaps vào active execution plan hoặc handoff.
