# Architecture

**{{BOUNDARY_NAME}}** — {{ONE_LINE_MISSION_SUMMARY}}. Stack: **{{STACK}}**.

> **File này là LAYOUT chuẩn của repo.** Mọi triển khai mới (feature, fix, refactor) PHẢI đặt code đúng
> theo layout của stack tương ứng. Lệch khỏi layout = doc-drift → fix layout trước, hoặc sửa file này
> trong cùng commit nếu intentional.

HLD chi tiết: [design/design/HLD.md](design/design/HLD.md).
Coding rules + architecture enforcement: `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.
Outbox/inbox mechanism đầy đủ (nếu event-driven): `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md`.

## Architecture style theo stack

Nguyên lý chung mọi stack: **Clean Architecture / hexagonal boundary** — domain logic thuần, không phụ
thuộc framework; adapter (HTTP/event/DB) ở rìa ngoài; dependency luôn hướng vào trong (domain).

Chi tiết cụ thể theo stack (package layout, dependency direction, seam nào bắt buộc port/interface):

| Stack | Chi tiết đầy đủ tại |
|---|---|
| `java` | `docs/agent/java-kb/dev-kb/architecture-patterns.md` — Hexagonal (Ports & Adapters), Spring Boot, relax interface-per-collaborator theo seam thật |
| `golang` | `docs/agent/golang-kb/dev-kb/architecture-patterns.md` — Clean Architecture, package layout `internal/{domain,usecase,adapter,port}` |
| `nextjs` | `docs/agent/nextjs-kb/dev-kb/architecture-patterns.md` — App Router + feature-based/DDD-lite, Server/Client Component boundary |

**Đây là sample repo — KHÔNG có Service Shape thật để liệt kê ở đây.** Khi port sang TARGET, thay section
này bằng cây thư mục thật của TARGET theo đúng stack đã chọn (dùng `examples/{{STACK}}-skeleton/` làm
điểm khởi đầu tối giản, KHÔNG copy nguyên cây từ đây nếu TARGET đã có code).

## Dependency Direction (BẮT BUỘC — mọi stack)

```text
interfaces/adapter (inbound)  → application/usecase → domain
infrastructure/adapter (outbound) → domain + application/usecase port
domain → KHÔNG phụ thuộc layer nào, KHÔNG phụ thuộc framework
```

Cấm chiều ngược: `domain → application`, `domain → infrastructure`. Chi tiết rule (HEX-* cho Java, tương
đương cho Go/Next.js) nằm trong `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.

## Messaging convention (nếu boundary event-driven)

Outbox/inbox pattern generic: insert outbox row trong CÙNG transaction với state change nghiệp vụ, worker/
poller riêng publish, dedupe theo unique constraint (không TTL trừ khi HLD nói khác). Chi tiết implement
theo stack + theo HLD thật của TARGET: `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md`.

**Nguyên tắc bắt buộc**: đọc `design/design/HLD.md` + `design/design/integration/*.md` +
`design/contracts/event/*.md` TRƯỚC khi chọn cơ chế outbox/inbox cụ thể — chỉ dùng pattern generic làm
fallback khi HLD KHÔNG quy định gì khác. KHÔNG hardcode sample nào thành chuẩn bắt buộc.

## Persistence convention

Theo stack — xem `docs/agent/{{STACK}}-kb/dev-kb/architecture-patterns.md` §Persistence. Nguyên lý chung:
entity persistence (JPA entity / Go struct+tag / Prisma-Drizzle model) KHÔNG rời layer infrastructure/
adapter; domain model thuần không phụ thuộc ORM.

## Boundary Rules

- Boundary KHÔNG tự sửa `design/**` — đây là read-only, canonical doc thuộc nguồn spec ngoài repo.
- Cross-boundary giao tiếp qua contract (`design/contracts/**`) đã ratify — KHÔNG tự đoán schema boundary
  khác.
- KHÔNG mở rộng scope ngoài CHARTER §NON-NEGOTIABLES mà không escalate Architecture Authority.

## Integration Points

**Sample repo — không có integration point thật.** Khi port, điền bảng theo `design/design/HLD.md` +
`design/contracts/**` của TARGET:

| Direction | Service/System | Type | Purpose |
|---|---|---|---|
| — | — | — | — |

## Change Policy

Đổi contract/state/boundary/schema hiện tại → escalate cho Architecture/Business Authority (nếu boundary
chưa có CR registry infra — xem `.claude/skills/change-request-creator/SKILL.md` cho bootstrap path).
Internal refactor không đổi contract → cập nhật ARCHITECTURE.md trong cùng commit.
