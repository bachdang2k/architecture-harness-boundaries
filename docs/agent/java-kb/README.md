# java-kb — Java/Spring Boot dev-kb + test-kb

**Đã kiểm chứng qua 3 lần port harness Java thật** — khác `golang-kb/`/`nextjs-kb/` (thiết kế mới, chưa
qua port thật). Nội dung dưới đây là tổng hợp có chọn lọc từ 3 lần port độc lập:

| Target | Trạng thái port | Vai trò trong tổng hợp này |
|---|---|---|
| `messaging-push-service` | COMPLETED, parity cao nhất (agents/skills/scripts 21/21+, dispatch hook đã tự sửa bug) | **Baseline chính** — phần lớn nội dung `dev-kb/`/`test-kb/` dưới đây port trực tiếp từ đây |
| `api-messaging-gen-service` | PARTIAL, có thêm role `testplan-critic-gen` | Cross-check — dùng làm reference bổ sung cho agent role `testplan-critic` |
| `report-service` | PARTIAL, brownfield (code Java thật có sẵn) | Cross-check — dùng cho naming-lint mode `--report-only` (verified bắt 5 violation thật trên code thật) |

## Điều đã làm khi tổng hợp vào sample này

- **Giữ pattern, bỏ fact**: mọi HEX-* rule, R-rule structure, naming lint gate, adaptation relax rule
  (interface-per-collaborator) đều giữ nguyên tinh thần đã verify qua port thật. Business fact cụ thể của
  từng target (tên bảng DB, Business Rule ID, tên external system, tên field domain cụ thể) đã được thay
  bằng ví dụ trung lập hoặc hướng dẫn đọc `design/**` của TARGET.
- **KHÔNG copy business content** của Push/Gen/Report vào ví dụ ở đây — chỉ giữ *pattern* minh hoạ.
- Ví dụ code trong các file dưới đây (tên Command/Handler/Entity) là ví dụ **mới, trung lập**, không dính
  1 boundary cụ thể nào trong 3 lần port — nhưng cấu trúc/rule đằng sau đã được verify thật qua áp dụng
  thực tế 3 lần.

## Cấu trúc

```
java-kb/
  dev-kb/
    architecture-patterns.md   — Hexagonal (Ports & Adapters), Spring Boot, package layout
    coding-rules.md            — R-rule Index + HEX-1..17 + Adaptation relax
    entity-rules.md            — 5 quy tắc JPA Entity generation
    library-ref.md             — OSS lib mapping (Spring Data JPA, ProblemDetail, WebClient, Redisson...)
    naming-rules.md            — Naming dictionary + banned-term lint gate
    templates/
      application_layer.md, controller.md, domain_layer.md, infrastructure_layer.md,
      interfaces_layer.md, messaging_kit.md, project_structure.md, validation_checklist.md
  test-kb/
    test-rules.md               — T1-T22 + FORBIDDEN + Part B acceptance checklist
    test-naming.md              — TC-ID ↔ @DisplayName binding
    api-integration-test-pattern.md
    templates/
      unit-domain.md, unit-service.md, unit-consumer.md, slice-controller.md,
      integration.md, api-integration.md, contract.md
```

## Naming-lint gate

Deliverable đã kiểm chứng (`scripts/java/lint-naming.py`) — hợp nhất từ `messaging-push-service` (mode
default, verified positive+negative) + `report-service` (mode `--report-only`, verified bắt 5 violation
thật trên 166-file codebase Java thật). Đăng ký trong `scripts/lint` (dispatch tự động theo build system
detect được).

## Agent roles

Baseline `messaging-push-service` chỉ có 6/9 role SOURCE (thiếu `checklist-author`, `checklist-critic`,
`testplan-critic`). 3 role này đã được bù lại trong sample này (`.claude/agents/agent-checklist-author-
{{BOUNDARY_NAME}}.md`, `agent-checklist-critic-{{BOUNDARY_NAME}}.md`,
`agent-testplan-critic-{{BOUNDARY_NAME}}.md`) — port từ SOURCE (`tuf-rating-service`), cross-check
`agent-testplan-critic-gen.md` của `api-messaging-gen-service` cho riêng role `testplan-critic`.
