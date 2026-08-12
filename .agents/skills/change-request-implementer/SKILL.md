---
name: change-request-implementer
description: >
  Cùng trạng thái port với change-request-creator — dùng manual-tracking degrade
  path nếu CR registry infra chưa bootstrap; dùng registry thật nếu đã bootstrap.
---

# Change Request Implementer

Xem [change-request-creator/SKILL.md](../change-request-creator/SKILL.md) — cùng trạng thái port, cùng
kiểm tra bootstrap trước khi chọn flow.

## Nếu CHƯA bootstrap

Dùng manual decision-note path: ghi quyết định + rationale trong handoff/bugfix note, escalate cho
Architecture/Business Authority. KHÔNG tự implement thay đổi contract mà chưa qua approval kênh ngoài
harness.

## Nếu ĐÃ bootstrap

1. Đọc CR node đã `status: active` + đã approve trong `docs/change-requests/cr-registry.yaml`.
2. Implement theo scope đã ratify trong CR doc — KHÔNG mở rộng scope tự ý.
3. Update outbox/inbox mechanism (nếu CR chạm event contract) theo mechanism thật của TARGET (xem
   `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md`), KHÔNG theo sample generic.
4. Set CR node `status: completed` sau khi implement + verify xong; ghi evidence.
5. Update `docs/knowledge.yaml` nếu CR thay đổi world-model fact đã chốt trước đó.
