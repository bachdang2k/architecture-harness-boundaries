---
name: api-verification
description: Verify feature đã implement sau codegen bằng TC yaml (`feature_list.json[id].test_cases_file`) coverage_matrix. Nếu boundary event-driven (không REST API công khai) — verification tập trung vào event consume/produce + outbox/inbox state, không phải HTTP flow. Dùng sau codegen và trước khi mark feature passes true.
---

# Functional/Event Verification

## Mục đích

Verify feature theo Definition of Done của repo, không mở rộng sang UI hoặc E2E tests trừ khi user yêu
cầu rõ.

Nếu boundary KHÔNG có REST API công khai (xem `design/CHARTER.md` §NON-NEGOTIABLES) — verification chính
là **functional + event-driven**: consume event → dispatch → outbox produce, state machine transition,
inbox dedupe. Nếu boundary CÓ REST API — verification bao gồm cả HTTP contract check theo
`design/contracts/api/*.md`.

## Quy trình

1. Đọc feature được chọn trong `feature_list.json`.
2. Chạy hoặc translate từng case trong TC yaml (`test_cases_file`) thành functional checks cụ thể.
3. Verify state machine transition khớp expected theo domain model (`design/design/domain-model.md`).
4. Verify outbox row enqueue đúng trong CÙNG transaction với state change (nếu feature touch outbox —
   xem `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md` cho mechanism thật của TARGET).
5. Verify inbox dedupe khi feature touch consume event — duplicate message id bị chặn.
6. Verify DB/persistence state khi persistence harness tồn tại hoặc acceptance criteria yêu cầu.
7. Verify validation, error, và retry/backoff boundaries khi AC hoặc BR yêu cầu.
8. Không mark `passes` true ở đây trừ khi closeout evidence cũng đã được ghi.

## Mặc định ngoài scope

- UI tests
- E2E tests qua HTTP (trừ khi boundary có REST endpoint công khai và user yêu cầu)

## Output

Ghi lại:

- pass ratio
- test cases đã chạy
- event consume/produce flow đã thực hiện (nếu event-driven)
- outbox/inbox state evidence
- commands đã chạy
- failures, blockers, và residual risk
