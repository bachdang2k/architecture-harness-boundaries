# PROJECT STRUCTURE (HEXAGONAL)

> ⚠️ **MANDATORY**: Cấu trúc này áp dụng cho `{{BOUNDARY_NAME}}`. Tuân thủ rule cụm **HEX-1..HEX-17**
> (xem `../coding-rules.md`), với relax note interface-per-collaborator đã ghi ở đó.

## Layer Overview (4 layer + config)

| Layer | Package | Responsibility | Can Depend On | Rule |
|-------|---------|----------------|---------------|------|
| **Interfaces** | `interfaces/` | Inbound adapters: message consumer, scheduler, REST controller (nếu CHARTER cho phép) | application | HEX-2, HEX-5 |
| **Application** | `application/` | Command, Handler (service logic trực tiếp — relax UseCase interface), output port khi cần, Result, mapper | domain, port | HEX-6..HEX-10 |
| **Domain** | `domain/` | Aggregate, Value Object, Repository port, Domain Service, business exception. **PURE JAVA** | **None** | HEX-1, HEX-3, HEX-11 |
| **Infrastructure** | `infrastructure/` | Outbound adapters: JPA persistence, message outbox/inbox, WebClient, cache | domain, application port | HEX-4 |
| **Config** | `config/` | `@Configuration` wiring | all | HEX-3 |

**Chiều phụ thuộc (HEX-1):** `interfaces → application → domain`; `infrastructure → domain/app-port`.
Domain KHÔNG phụ thuộc layer nào. CẤM chiều ngược.

---

## Package Naming Convention

```
Base package: {{base.package}}   (theo design/MANIFEST.md/HLD §package convention — verify không suy đoán)
```

> **LƯU Ý doc_drift**: nếu HLD ghi package convention khác code scaffold thật đã tồn tại, dùng base
> package của code thật + ghi `doc_drift` — KHÔNG tự sửa HLD (canonical doc thuộc source spec ngoài repo).

---

## Complete Folder Structure

```
{{boundary-root}}/
├── src/main/java/{{base/package/path}}/
│   ├── {{Application}}.java
│   │
│   ├── interfaces/                       # INBOUND ADAPTERS (framework-aware)
│   │   ├── consumer/
│   │   │   ├── {{Topic}}Consumer.java              # message consumer (HEX-16)
│   │   │   ├── message/{{...}}Message.java          # Message DTO — CHỈ ở đây (HEX-5)
│   │   │   └── mapper/{{Topic}}MessageMapper.java   # Message→Command
│   │   ├── scheduler/
│   │   │   └── {{Name}}Scheduler.java               # polling/scheduled trigger
│   │   └── rest/                        # CHỈ nếu CHARTER cho phép REST công khai
│   │
│   ├── application/                      # ORCHESTRATION (relax: Handler = service logic trực tiếp)
│   │   ├── command/{{Verb}}{{Noun}}Command.java     # record, business intent (HEX-7, HEX-8)
│   │   ├── handler/{{Verb}}{{Noun}}Handler.java      # impl trực tiếp, @Transactional (HEX-10)
│   │   ├── port/out/                    # OUTPUT PORTS — chỉ khi cần (xem relax rule)
│   │   │   ├── {{Family}}EventPublisherPort.java  # → outbox (1 port = 1 intent, HEX-17)
│   │   │   └── {{External}}ClientPort.java        # nếu cần test double cho WebClient call
│   │   ├── result/{{Entity}}Result.java            # Handler output — KHÔNG là aggregate
│   │   └── mapper/{{Entity}}AppMapper.java          # Command↔domain input, domain→Result
│   │
│   ├── domain/                          # DOMAIN LAYER (PURE JAVA — no framework, HEX-3)
│   │   ├── model/
│   │   │   ├── aggregate/{{Entity}}.java           # business logic, no setter
│   │   │   ├── valueobject/
│   │   │   └── enums/{{State}}.java                # theo domain-model.md — KHÔNG suy đoán giá trị
│   │   ├── repository/
│   │   │   └── {{Entity}}Repository.java           # Repository PORT (interface, returns Aggregate)
│   │   ├── service/                     # Domain Service (PURE, cross-aggregate only, NO @Service)
│   │   └── exception/DomainBusinessException.java   # business exception, NO HTTP (HEX-12)
│   │
│   ├── infrastructure/                  # OUTBOUND ADAPTERS (framework-aware)
│   │   ├── persistence/
│   │   │   ├── entity/{{Entity}}JpaEntity.java     # CHỈ ở infra (HEX-4)
│   │   │   ├── jpa/{{Entity}}JpaRepository.java
│   │   │   ├── mapper/{{Entity}}PersistenceMapper.java
│   │   │   └── repository/{{Entity}}RepositoryImpl.java # impl domain Repository port
│   │   ├── messaging/
│   │   │   ├── outbox/                  # outbox entity/repo/drain cron (templates/messaging_kit.md)
│   │   │   ├── inbox/                   # inbox entity/repo/dedupe gate (unique constraint)
│   │   │   └── publisher/{{family}}/    # per event family
│   │   │       ├── {{Family}}EventPublisherAdapter.java
│   │   │       └── {{Family}}Payload.java          # wire DTO COPY từ contract event (R8/R16)
│   │   ├── client/
│   │   │   └── {{External}}WebClientAdapter.java   # WebClient → external system (R31)
│   │   └── cache/                                  # distributed cache — nếu cần (circuit breaker, rate-limit)
│   │
│   ├── config/                          # @Configuration WIRING
│   │   ├── DomainConfig.java            # @Bean cho DomainService nếu có
│   │   ├── JpaAuditingConfig.java       # @EnableJpaAuditing
│   │   ├── MessagingConfig.java         # broker config theo HLD
│   │   └── {{External}}ClientConfig.java # WebClient bean, timeout config
│   │
│   └── (shared/kit riêng CHỈ khi pattern lặp lại đủ ngưỡng — xem coding-rules.md R18 chi tiết)
│
├── src/main/resources/
│   ├── application.yml
│   └── db/migration hoặc changelog/     # xác nhận công cụ thật trước khi viết (R21)
│
└── src/test/java/{{base/package/path}}/
    ├── unit/
    └── integration/
```

---

## Naming Conventions

| Type | Convention | Example | Rule |
|------|------------|---------|------|
| **Command** | `Verb+Noun+Command` | `DispatchOutboundMessageCommand` | HEX-7, HEX-17 |
| **Handler** | `Verb+Noun+Handler` | `DispatchOutboundMessageHandler` | HEX-7 |
| **Output port** (khi cần) | theo nhu cầu app | `EventPublisherPort`, `ExternalServiceClientPort` | HEX-17 |
| **Outbound adapter** | theo công nghệ | `OrderRecordRepositoryImpl`, `ExternalServiceWebClientAdapter` | HEX-17 |
| **Domain Aggregate** | PascalCase, singular | `OrderRecord` | — |
| **JPA Entity** | Aggregate + JpaEntity | `OrderRecordJpaEntity` | HEX-4 |
| **Table Name** | snake_case, singular/matches contract | `order_record` | — |
| **Domain Repository (port)** | Entity + Repository | `OrderRecordRepository` | — |

❌ CẤM: banned-term list (`Helper`/`Util(s)`/`Manager`/`Common`/`Base`/`Process`/`Handle`/`Data`/`Impl`
khi phần phân biệt duy nhất) — xem `naming-rules.md §Naming Lint Gate` cho gate thật.
