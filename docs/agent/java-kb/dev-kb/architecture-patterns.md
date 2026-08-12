# Architecture Patterns — Hexagonal (CQRS-lite)

> Đúc kết từ 3 lần port harness Java thật — xem [README.md](../README.md). Boundary dùng **Hexagonal
> architecture** (Java 21+ + Spring Boot hexagonal DDD clean architecture) trừ khi `design/CHARTER.md`
> §Tech nói khác — verify trước khi giả định.

---

## Hexagonal Architecture — Validation Checklist

### Architecture Verification

- [ ] Domain Aggregates KHÔNG có JPA annotations (pure Java)
- [ ] Domain Aggregates chứa business logic (state machine transitions nếu có, domain invariants)
- [ ] JPA Entities ở infrastructure layer — KHÔNG extend base entity class chung (Spring Data JPA
      Auditing qua `@EntityListeners`, xem `library-ref.md §1`)
- [ ] JPA Entity suffix = `JpaEntity` (ví dụ: `OrderJpaEntity`)
- [ ] Domain Repository là interface (Port) ở domain layer
- [ ] Domain Repository trả về Aggregates, KHÔNG trả Entities
- [ ] Repository Implementation (Adapter) ở infrastructure layer
- [ ] PersistenceMapper chuyển đổi JPA Entity ↔ Domain Aggregate (khi cần — xem relax note dưới)
- [ ] KHÔNG có `@OneToMany`, `@ManyToOne` relationships

### Layer Dependency

- [ ] Application → Domain (OK)
- [ ] Infrastructure → Domain (OK)
- [ ] Domain → Application (CẤM)
- [ ] Domain → Infrastructure (CẤM)
- [ ] Infrastructure → Application (CẤM, trừ output port interface)

### Domain Layer

- [ ] Domain Aggregates chứa TẤT CẢ business logic (state machine nếu HLD/domain-model quy định)
- [ ] Domain Events trong `domain/event/` package (nếu boundary phát domain event nội bộ, phân biệt
      integration event outbox)
- [ ] Domain Services cho cross-entity logic (nếu cần — vd calculation cross-aggregate phức tạp hơn 1
      formula đơn giản)
- [ ] Value Objects là immutable

### Infrastructure Layer

- [ ] JPA Entities chỉ cho persistence (KHÔNG có business logic)
- [ ] RepositoryImpl implement Domain Repository Port
- [ ] JPA Repository extends JpaRepository
- [ ] Outbox/Inbox theo `templates/messaging_kit.md` — cơ chế cụ thể verify từ HLD target trước, KHÔNG
      generic Kafka/RabbitMQ pattern mặc định

### Package Structure

```
application/
├── command/
├── handler/
├── port/out/          # chỉ khi cần (xem relax rule HEX-2/HEX-6)
├── result/
└── mapper/

domain/
├── model/aggregate/
├── model/valueobject/
├── model/enums/
├── repository/ (Ports — interfaces)
├── service/
└── exception/

infrastructure/
├── persistence/entity/
├── persistence/jpa/
├── persistence/repository/
├── messaging/publisher/<family>/     # per event family
├── messaging/outbox/                 # outbox entity/repository/drain
├── messaging/inbox/                  # inbox entity/repository/dedupe gate
├── client/                           # WebClient adapter → external system
└── cache/                            # distributed cache — circuit breaker, rate-limit nếu cần

config/
```

---

## Adaptation — relax interface-per-collaborator

> Xem `coding-rules.md` §"Adaptation — relax interface-per-collaborator" cho quyết định đầy đủ. Tóm tắt:
> Handler được TỰ LÀ service logic đã triển khai (không bắt buộc tách UseCase interface riêng khi chỉ
> có 1 impl). Output port (HEX-2/HEX-6) chỉ bắt buộc khi cần nghịch đảo dependency ra infra thật, pattern
> lặp lại đủ ngưỡng, hoặc cần test double/multi-impl thật. **KHÔNG relax** domain purity (HEX-1/HEX-3),
> JpaEntity isolation (HEX-4), DTO isolation (HEX-5), 1-Command-1-intent (HEX-8), Query no side-effect
> (HEX-9), hay bất kỳ HEX-10..17 nào khác.

Rationale: verify qua 3 lần port harness Java thật — HLD target tự dẫn chiếu convention "port chỉ ở seam
thật" khi chưa đủ ngưỡng lặp lại (< 3 collaborator tương tự) hoặc chưa cần test-double thật. Trước khi áp
dụng relax cho TARGET mới, verify HLD thật có tự justify pattern này — KHÔNG copy máy móc như mặc định
toàn cục.
