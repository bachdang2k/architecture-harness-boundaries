---
name: workflow-intake
description: Verify design-to-code workflow readiness trước implementation hoặc code generation. Dùng khi task bắt đầu từ FEAT ID, khi workflow.json hoặc feature_list.json tồn tại, hoặc trước khi generate features/code từ design artifacts.
---

# Workflow Intake

## Mục đích

Xác nhận repo đã có đủ artifact để bắt đầu design-to-code workflow mà không phải đoán.

## Required reading

Đọc các file này trước:

- [AGENTS.md](../../../AGENTS.md) (gồm Level 0 Stack Resolver — xác nhận `stack` trước khi đọc dev-kb/test-kb)
- `workflow.json`
- [process_agent.md](../../../process_agent.md)
- [docs/exec-plans/_TEMPLATE-EXEC-PLAN.md](../../../docs/exec-plans/_TEMPLATE-EXEC-PLAN.md)
- active plan trong `docs/exec-plans/active/`
- `design/CHARTER.md`, `design/MANIFEST.md`
- FEAT files trong `design/product/feats/`
- HLD/domain-model trong `design/design/`
- event contracts trong `design/contracts/event/`

## Quy trình

1. Xác định FEAT ID(s) trong scope, ví dụ `FEAT-{{FEAT_PREFIX}}-001`.
2. Chạy `scripts/verify-workflow-readiness` nếu script tồn tại (không cần PRD-ID arg — boundary này
   generate trực tiếp từ FEAT files).
3. Xác nhận `workflow.json` đã định nghĩa đủ gate: intake, generate feature list, validate feature list,
   codegen, closeout; field `stack` đã set khớp `design/MANIFEST.md`.
4. Xác nhận FEAT, BR, HLD, domain-model, data-contract, event contract tồn tại và trace được cho scope
   đang làm.
5. Xác định work type. First-time codegen: FEAT §4 AC là nguồn implement chính (boundary này KHÔNG có
   US/LLD layer riêng). Fixbug: ưu tiên bug notes + bằng chứng verification fail trong handoff. Change
   request: ưu tiên CR (nếu có) → FEAT → BR → HLD.
6. Xác nhận active plan đang theo template, dùng Markdown link cho path trỏ trực tiếp tới 1 file.
7. Đọc `design/CHARTER.md` §Capabilities exposed — nếu boundary KHÔNG có REST API công khai, bỏ qua bước
   "thiếu API-SPEC" (không áp dụng).
8. Nếu thiếu artifact khác, ghi gap vào active execution plan hoặc handoff. Không tự bịa behavior nghiệp
   vụ.
9. Nếu readiness pass, chuyển sang `feature-list-generator` hoặc gate tiếp theo trong `workflow.json`.

## Output

Report:

- FEAT ID(s) trong scope
- kết quả readiness command
- artifacts tìm thấy
- gaps/blockers
- gate tiếp theo
