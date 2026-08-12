---
name: codegen-executor
description: Execute implementation cho next failing feature trong feature_list.json, dùng FEAT/BR/HLD làm source-of-truth (không LLD/PRD layer). Dùng trong codegen gate của design-to-code workflow.
---

# Codegen Executor

## Mục đích

Implement selected feature và giữ traceability tới FEAT, BR, HLD, domain-model, data-contract, event
contract.

Boundary này KHÔNG có PRD/US/LLD layer riêng — FEAT §4 AC là nguồn implement chính, luôn kết hợp với BR
canonical và HLD/domain-model/data-contract.

## Quy trình

1. Đọc `workflow.json` và `feature_list.json`.
2. Chọn feature có priority number thấp nhất với `passes` là `false`.
3. Đọc [docs/exec-plans/_TEMPLATE-EXEC-PLAN.md](../../../docs/exec-plans/_TEMPLATE-EXEC-PLAN.md) nếu tạo/cập nhật active plan.
4. Xác nhận `design/CHARTER.md` §Capabilities exposed — nếu boundary KHÔNG có REST API công khai, bỏ qua
   bước xác nhận API-SPEC (N/A).
5. Xác định work type:
   - first-time codegen: đọc FEAT §4 AC trước, rồi BR/HLD/domain-model/data-contract.
   - fixbug: đọc bug notes/fail evidence trong handoff trước.
   - change/improvement: ưu tiên FEAT/BR mới nhất; escalate cho Architecture/Business Authority nếu cần
     đổi contract (out of scope cho agent code-touch).
6. Dùng generator đã cấu hình khi có (`scripts/generate-feature-list`); nếu không, implement trực tiếp
   bằng agent (`agent-dev-{{BOUNDARY_NAME}}`).
7. Giữ thay đổi đúng scope feature được chọn.
8. Xem generated code như production code: readable, maintainable, tested, nhất quán architecture rules.
9. Không mark `passes` thành `true` trong codegen — verification/closeout là gate riêng.

## Technology và coding rules

Core stack: xem `design/MANIFEST.md` cho version/toolchain thật. Chi tiết đầy đủ xem
`docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md` — single source of truth cho rule chi tiết theo stack.
Không nhắc lại toàn bộ ở đây.

Điểm cần lưu ý (tùy stack, xem `library-ref.md` đúng stack):
- Outbox/inbox mechanism theo HLD thật của TARGET, không theo sample generic.
- External call theo pattern retry/circuit-breaker đã chốt (không tự áp library mới nếu HLD/CHARTER quy
  định pattern legacy compat khác).
- State machine forward-only (nếu domain model có state machine) — CAS/atomic update bắt buộc.

## Output

Report:

- selected feature ID
- generator command hoặc fallback reason
- files touched
- implementation summary
- next verification steps
