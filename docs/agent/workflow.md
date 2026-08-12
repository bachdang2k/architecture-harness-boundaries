# FEAT-to-Code Workflow

Áp dụng khi task là **implement** (codegen, feature, fixbug từ FEAT). Với task khác, bỏ qua.

## Flow

```
CHARTER/MANIFEST → HLD/domain-model → FEAT §4 AC → BR → feature_list.json → codegen → verify → close
```

Boundary này KHÔNG có PRD/US/LLD layer riêng — FEAT §4 Acceptance Criteria là contract canonical trực
tiếp, kết hợp BR/HLD/domain-model/data-contract/event-contract khi cần.

## Source Priority

| Loại task | Nguồn ưu tiên |
|---|---|
| First-time codegen | FEAT §4 AC → BR liên quan → HLD/domain-model/data-contract cho chi tiết |
| Fixbug | Fail evidence trong active/current loop docs (`@handoffs`, `docs/review/*.md`, active plan) trước; source-of-truth (FEAT/BR) chỉ khi expected behavior chưa rõ |
| Change/improvement | Escalate cho Architecture/Business Authority nếu cần đổi contract (boundary chưa có CR registry infra) |

## Steps

1. **Intake**: Đọc `@workflow`, `@feature-list`, `@process`, active plan trong `@exec-active`, handoffs/
   review/test artifacts liên quan trong root active/current.
2. **Stack check**: Xác nhận `stack` (Level 0 trong `AGENTS.md`) trước khi đọc dev-kb/test-kb.
3. **Feature selection**: Chọn `passes: false` priority thấp nhất. Nếu chưa có `@feature-list`, generate
   trước.
4. **Plan**: Nhận request "tạo task/plan" phải tạo hoặc update file trong `@exec-active` trước khi làm
   việc tiếp.
   - Không được tạo plan ngoài `docs/exec-plans/active`.
   - Dùng [template kế hoạch thực thi](../exec-plans/_TEMPLATE-EXEC-PLAN.md).
   - Naming thông thường: `exec-plan-YYYYMMDD-<kebab-scope>.md`; pipeline/feature:
     `exec-plan-YYYYMMDD-feat-XXX-<kebab-scope>.md`.
   - `<kebab-scope>` viết thường, không dấu, chỉ dùng `a-z`, `0-9`, `-`.
   - Ghi rõ scope, plan owner, trạng thái, done criteria, blocker, evidence placeholder.
   - Ghi gap artifacts ngay khi phát hiện — không tự giả định.
5. **Codegen**: Implement trực tiếp theo template `docs/agent/{{STACK}}-kb/dev-kb/templates/` (không có
   generator riêng cho boundary này).
6. **Verify**: Functional tests pass. Event/outbox/inbox evidence khi harness có hoặc acceptance criteria
   yêu cầu.
7. **Fail**: Không đổi `passes`. Ghi fail case + blocker vào `@handoffs`/active plan.
8. **Pass + Close**: Đổi `passes: true`. Ghi evidence. Chạy `scripts/agent-check`. Update `@process`.
   Update plan trong `@exec-active` và nếu task/plan done chuyển file sang `@exec-completed` archive.
