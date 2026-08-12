# GLOBAL RULES — {{BOUNDARY_NAME}} (Java / Spring Boot)

> Đúc kết từ 3 lần port harness Java thật (`api-messaging-gen-service`, `messaging-push-service`,
> `report-service`) — xem [README.md](../README.md) cho coverage detail. Ví dụ dưới đây trung lập,
> không dính business fact của bất kỳ target nào đã port.

## Rule Index (Quick Reference)

| ID | Rule | Category |
|----|------|----------|
| R1 | Constructor injection ONLY (@RequiredArgsConstructor) | Coding |
| R2 | All queries filter theo tenant/business scope key thật (theo data-contract, KHÔNG mặc định multi-tenant nếu HLD không nói vậy) | Data |
| R3 | Use Instant for ALL timestamps (audit + business) | Data |
| R4 | @Transactional on write operations | Data |
| R5 | Outbox pattern cho publish, Inbox unique-constraint cho dedupe (cơ chế cụ thể theo HLD target — xem messaging_kit.md) | Event |
| R6 | Response wrapper: `ProblemDetail` (RFC 7807) cho error nếu có endpoint public/internal | API |
| R7 | Swagger info cho mọi field DTO / method controller khi có endpoint | API |
| R8 | COPY-PASTE tên field từ HLD/data-contract, không tự đặt tên mới | Entity |
| R9 | Tenant/business/correlation context lấy từ envelope event hoặc request context chuẩn, KHÔNG tự suy đoán | Security |
| R10 | Generate COMPLETE event publishing code cho TẤT CẢ events trong Event Catalog | Event |
| R11 | Outbox drain cron cần tránh concurrency (per-event save, error isolation) | Event |
| R12 | Tuân thủ architecture Hexagonal (mọi service generate qua harness này) | Architecture |
| R13 | Lombok `@Getter` thay native getter. KHÔNG `@Setter` trên Aggregate (DDD). JPA Entity: `@Getter @Setter`. DTO: record | Coding |
| R19 | KHÔNG `save()` trong vòng lặp. Dùng `saveAll()` cho batch persist | Data |
| R20 | Tech stack: xem `design/MANIFEST.md` cho version thật (Java LTS, Spring Boot, DB, build tool) — KHÔNG giả định | Config |
| R21 | Migration chuẩn dùng Flyway hoặc Liquibase — xác nhận công cụ thật trước khi viết migration (đọc `build.gradle`/`pom.xml`/MANIFEST khi cần) | Config |
| R22 | Nếu boundary không có response wrapper chung bắt buộc (event-driven only) — khi cần endpoint internal, dùng `ProblemDetail` (R6) | API |
| R23 | Không đoán khi thiếu source-of-truth; ghi `missing_input_doc` / `doc_drift` và report blocker khi docs mâu thuẫn | Input |
| R24 | Java discipline: không raw types, không `System.out.println`, không Entity `@Data`, request DTO dùng Jakarta Validation | Coding |
| R25 | Không throw raw `Exception`; validate unique/business trước `save()`; map DB conflict rõ ràng | Error |
| R26 | Security: tenant/business context lấy từ envelope/context chuẩn, không log secrets/credential | Security |
| R27 | JPA: PK type theo data-contract (String ID hoặc Long tuỳ entity — KHÔNG suy đoán), entity dùng ID-based equals/hashCode, JSONB dùng `@JdbcTypeCode(SqlTypes.JSON)` | Entity |
| R28 | Transaction: read service query dùng `@Transactional(readOnly = true)`, không đặt `@Transactional` trên controller/consumer | Data |
| R29 | Inbox idempotency bằng unique-constraint key (TTL hay permanent tuỳ HLD target — KHÔNG mặc định), duplicate insert bắt `DataIntegrityViolationException` → ACK + skip | Event |
| R31 | External call dùng `WebClient` (mặc định; `@HttpExchange`/Resilience4j CHỈ khi HLD yêu cầu rõ — xem library-ref.md §3), retry manual theo policy target, KHÔNG retry 4xx/2xx-body-error, fallback không return `null` | Integration |
| R32 | Testing: dùng Testcontainers cho DB/broker-specific behavior thay vì H2/in-memory fake khi cần verify hành vi thật; không commit `@Disabled` nếu không có blocker | Testing |
| R33 | Schema chỉ cấu hình trong config: DDL/migration/native SQL KHÔNG qualify schema, KHÔNG `CREATE SCHEMA`/`SET search_path` trong changeset. Schema resolve qua config property | Config |
| R34 | State machine forward-only (khi HLD/BR quy định) — CAS atomic UPDATE `WHERE state=<from>` mandatory mọi transition; CẤM backward regression nếu contract không cho phép | Data |
| R35 | UPSERT same row cho retry (KHÔNG spawn NEW row) CHỈ khi HLD/BR yêu cầu rõ — verify đúng entity/table trước khi áp dụng, không suy đoán áp dụng generic sang entity khác | Data |

---

## MUST DO (BẮT BUỘC)

| # | Rule |
|---|------|
| 1 | COPY-PASTE tên field từ HLD/data-contract, không tự đặt tên mới |
| 2 | Outbox drain cron/publish per-event save để tránh 1 lỗi làm fail cả batch |
| 3 | Tenant/business/correlation context lấy từ envelope hoặc request context chuẩn (không tự suy đoán) |
| 4 | Generate COMPLETE event publishing code cho TẤT CẢ events trong Event Catalog (`design/contracts/event/*.md`) |
| 5 | Constructor injection ONLY (@RequiredArgsConstructor) |
| 6 | Queries liên quan business/tenant scope filter đúng theo data-contract (không mặc định multi-tenant pattern nếu HLD không nói vậy) |
| 7 | Use Instant for ALL timestamps (audit + business) |
| 8 | @Transactional on write operations |
| 9 | Outbox pattern (R5) cho publish, Inbox unique-constraint cho dedupe consume |
| 10 | Nếu có internal/actuator endpoint cần error response chuẩn → dùng `ProblemDetail` (RFC 7807) |
| 11 | Add Swagger info cho field DTO / method controller khi có endpoint |
| 12 | Dùng Lombok `@Getter` (NO native getter). Aggregate: NO `@Setter` (DDD). JPA Entity: `@Getter @Setter`. DTO: record. Constructor: explicit params hoặc factory method |
| 13 | KHÔNG gọi `repository.save()` trong vòng lặp cho business entities. Dùng `saveAll()` để batch persist. Ngoại lệ: outbox event processing (cần handle lỗi per event) |
| 14 | Tech stack: version thật theo `design/MANIFEST.md`, KHÔNG giả định |
| 15 | Migration: xác nhận công cụ thật (Flyway/Liquibase) trước khi viết — kiểm tra `build.gradle`/`pom.xml` + MANIFEST trước |
| 16 | Khi thiếu source-of-truth bắt buộc, KHÔNG tự đoán. Ghi `missing_input_doc` hoặc `doc_drift` trong handoff/plan và report blocker |
| 17 | Request DTO dùng class + Jakarta Validation khi có validation; response DTO ưu tiên Java record |
| 18 | Read-only service queries dùng `@Transactional(readOnly = true)`; KHÔNG đặt `@Transactional` trên controller/consumer |
| 19 | Entity dùng ID-based `equals()`/`hashCode()`, KHÔNG dùng Lombok field-based equality mặc định |
| 20 | JSONB/payload fields dùng `@JdbcTypeCode(SqlTypes.JSON)` |
| 21 | Integration/downstream calls dùng auth theo config (KHÔNG hardcode default), propagate `correlation_id`/`causation_id` khi context có sẵn |
| 22 | Integration test với DB/broker-specific behavior dùng Testcontainers thay vì mock/in-memory khi cần verify hành vi thật |

---

## FORBIDDEN (CẤM)

| # | Rule | Lý do |
|---|------|-------|
| 1 | KHÔNG tạo Entity Relationship Diagram (ERD) riêng | Đã có trong `design/design/domain-model.md`/`data/*.md` |
| 2 | KHÔNG sử dụng relationships: @OneToMany, @ManyToOne | Tạo ra N+1 problem |
| 3 | Field injection (@Autowired on fields) | Không testable |
| 4 | RestTemplate | Dùng WebClient (R31) |
| 5 | management.*, logging.*, tracing.* in application.yml tự ý override | Managed by starters, chỉ đổi khi có lý do rõ |
| 6 | Generate code cho flow không nằm trong scope FEAT/HLD hiện tại | Chỉ liệt kê yêu cầu |
| 7 | `System.out.println` | Dùng SLF4J structured logging |
| 8 | Raw types | Generics phải parameterized |
| 9 | Entity dùng Lombok `@Data` | Entity dùng `@Getter @Setter` và ID-based equals/hashCode |
| 10 | Dedupe key/business key tự phát sinh khi không có trong envelope/payload gốc | R29 — throw thay vì fabricate |
| 11 | Log secrets, token, API key, OTP, credential, PII nhạy cảm | Security/privacy |
| 12 | Retry 4xx hoặc 2xx-body-error (`code != 0`) downstream | Chỉ retry 5xx/timeout có giới hạn theo BR target |
| 13 | Fallback trả `null` | Fallback phải trả lỗi/response rõ nghĩa |
| 14 | H2/in-memory cho integration test cần hành vi DB-engine-specific | Dùng Testcontainers |
| 15 | `@Disabled` test không có documented blocker | Test gap phải được ghi blocker rõ ràng |
| 16 | Tự áp Resilience4j / `@HttpExchange` khi HLD chưa yêu cầu | Verify quyết định thật của TARGET trước khi upgrade pattern retry |
| 17 | Redis SETNX cho inbox dedupe khi HLD đã quyết định cơ chế permanent unique-constraint khác | Verify đúng cơ chế đã chốt trong HLD target — không mặc định TTL pattern nếu HLD nói permanent |

---

## CONSISTENCY RULES (BẮT BUỘC)

| ID | Rule | Category |
|----|------|----------|
| R14 | Cross-check aggregate business methods vs service usage. SAU KHI viết aggregate method (có guard/throw), KIỂM TRA tất cả service methods gọi đến nó — đảm bảo guard conditions KHÔNG block bất kỳ flow hợp lệ nào trong state machine. | Logic |
| R15 | Khi 1 action ảnh hưởng NHIỀU entities/records liên quan, PHẢI publish event cho TỪNG entity/record, không chỉ entity đầu tiên. KHÔNG dùng getFirst() hoặc iterator().next() cho event publishing. | Event |
| R16 | Event DTO phải COPY-PASTE cấu trúc JSON payload từ `design/contracts/event/*.md`. KHÔNG flatten fields — nếu contract có wrapper "payload": { ... }, Java DTO phải có inner class tương ứng. Tương tự R8 cho entity fields. | Event |
| R17 | Routing key/topic cho OutboxEvent PHẢI lấy từ contract event file (Topic/routing-key registry). KHÔNG tự suy đoán. Tất cả events cùng routing key PHẢI dùng cùng cơ chế ordering nếu contract yêu cầu. | Event |
| R18 | Outbox/Inbox mechanics: mặc định service **tự viết** trong chính repo (xem `library-ref.md §4` + `templates/messaging_kit.md`) trừ khi TARGET đã có shared kit nội bộ sẵn dùng — verify trước khi quyết. Domain KHÔNG import infra outbox/inbox trực tiếp — chỉ qua output port hẹp nếu domain cần invert dependency (xem Adaptation HEX-2/HEX-6 relaxation dưới). | Outbox/Inbox |

### R14 Chi tiết: Cross-check Aggregate Guards

SAU KHI viết aggregate method có guard (throw IllegalStateException), KIỂM TRA:

1. Liệt kê tất cả chỗ service/handler gọi method đó
2. Với mỗi chỗ gọi → check state tại thời điểm gọi
3. Nếu guard block flow hợp lệ trong state machine (theo transition table thật của
   `design/design/domain-model.md`) → FIX: mở rộng guard, hoặc tách method riêng per flow.

### R16 Chi tiết: Event DTO Structure từ contract

Nếu event contract JSON có cấu trúc nested (envelope + payload nghiệp vụ theo convention của TARGET), Java
DTO phải giữ nguyên cấu trúc — KHÔNG flatten envelope vào payload hay ngược lại.

### R17 Chi tiết: Routing key từ contract

1. Đọc `design/contracts/event/*.md` → tìm routing key/topic trong bảng Topic/Exchange Registry.
2. Dùng ĐÚNG giá trị đó cho publish. KHÔNG tự suy đoán từ tên aggregate.

### R18 Chi tiết: Outbox/Inbox — verify trước khi tự viết hay dùng shared kit

> Đọc `design/design/HLD.md §2.1` (hoặc section tương đương) TRƯỚC — HLD của TARGET quyết định outbox/
> inbox dùng shared kit nội bộ sẵn có hay tự viết trong repo. KHÔNG copy máy móc quyết định "tự viết" từ
> sample này — đây từng đúng cho 1 lần port cụ thể (chưa đủ ngưỡng dùng chung ≥3 boundary), TARGET có thể
> khác.

**Quy tắc outbox/inbox (mặc định khi tự viết trong `infrastructure/`):**
1. Outbox entity + repository + cron drain (hoặc poller) ở `infrastructure/messaging/outbox/`.
2. Inbox entity (unique constraint trên dedupe key) + repository ở `infrastructure/messaging/inbox/`.
3. Publisher adapter implement output port hẹp (`{{Family}}EventPublisherPort` — 1 port = 1 business
   intent, HEX-17) ở `application/port/out/`, adapter ở `infrastructure/messaging/publisher/{{family}}/`.
4. `domain` KHÔNG import broker/JPA trực tiếp (HEX-3 giữ nguyên).
5. Model PHẢI có field routing key/topic — lấy từ contract event file, KHÔNG hardcode.
6. Chi tiết implementation: [templates/messaging_kit.md](templates/messaging_kit.md).

### R19 Chi tiết: Batch Save — KHÔNG save() trong vòng lặp

```java
// SAI
for (SubmissionItem item : items) {
    itemRepository.save(item);  // N+1 writes
}

// ĐÚNG
itemRepository.saveAll(items);
```

Ngoại lệ: OutboxEvent/InboxEvent processing — mỗi row cần `save()` riêng để mark sent/failed per event
(error isolation).

---

## Input & Source-of-Truth Rules

### R23 Chi tiết: Không đoán khi thiếu source-of-truth

Khi HLD/domain-model/event-contract/data-contract/FEAT hoặc assigned input docs thiếu contract bắt buộc:

1. KHÔNG tự suy diễn business/event/data/workflow behavior.
2. Ghi rõ một trong hai trạng thái: `missing_input_doc` (thiếu tài liệu nguồn bắt buộc) hoặc `doc_drift`
   (tài liệu nguồn mâu thuẫn hoặc lệch nhau).
3. Report blocker trong plan/handoff.
4. Chỉ tiếp tục phần không phụ thuộc contract bị thiếu.

---

## Java Discipline & Error Handling

### R24 Chi tiết: Java clean code discipline

- KHÔNG dùng raw types; generics phải parameterized.
- KHÔNG dùng `System.out.println`; dùng SLF4J.
- Entity dùng `@Getter @Setter`, KHÔNG dùng `@Data`.
- Request DTO có validation dùng class + Jakarta Validation.
- Response DTO ưu tiên Java record.
- KHÔNG dead code, commented-out code, unused imports.

**Comment policy (enforce khi viết và review):**

Chỉ viết comment khi nó giải thích điều **không đọc được từ code**. Test bằng câu hỏi: *"Xoá comment này,
reader có bị mất thông tin quan trọng không?"* Nếu không → xoá.

| Được phép ✅ | Cấm ❌ |
|---|---|
| Constraint ẩn (rule domain, CHARTER NON-NEG, ID rule cụ thể) | Paraphrase code |
| Lý do layer placement không self-evident | Changelog: `// D6: replaces X`, `// CR-...` |
| Priority/fallback logic của business | Lịch sử: `// replaces X`, `// was incorrectly in infra` |
| WHY một quyết định kỳ lạ tồn tại (vd "NO Resilience4j — legacy fact verified") | WHAT code đang làm |

### R25 Chi tiết: Exception và DB conflict

- KHÔNG throw raw `Exception`.
- Dùng typed exception cục bộ (xem `library-ref.md §2`).
- Service PHẢI validate unique/business constraints trước `repository.save()` khi có thể.
- `DataIntegrityViolationException` cho inbox dedupe: bắt và ACK+skip (idempotent no-op), KHÔNG để
  thành 500/unhandled.

---

## Security & Business Isolation

### R26 Chi tiết: Security rules

- Tenant/business/correlation context lấy từ envelope event hoặc request context chuẩn, KHÔNG tự suy đoán.
- Không log password, token, API key, credential, PII nhạy cảm.
- Secret (external service credential) KHÔNG hardcode default trong `application.yml` — fail-fast startup
  nếu env unset.

---

## JPA, Transaction & Entity Integrity

### R27 Chi tiết: Entity identity và JSONB

- PK dùng đúng kiểu theo data-contract (String ID hoặc auto-increment Long tuỳ entity — xem
  `design/design/data/*.md`, KHÔNG suy đoán/áp dụng đồng nhất 1 kiểu cho mọi entity).
- Entity dùng ID-based `equals()`/`hashCode()`.
- JSONB/payload field dùng `@JdbcTypeCode(SqlTypes.JSON)`.
- Cross-boundary relationship dùng ID reference + event/API contract; KHÔNG direct DB/FK sang boundary
  khác.

### R28 Chi tiết: Transaction boundaries

- Write operations có `@Transactional`.
- Read-only queries có `@Transactional(readOnly = true)`.
- KHÔNG đặt `@Transactional` trên controller/consumer.
- Outbox insert PHẢI trong CÙNG transaction với state change nghiệp vụ.

### R33 Chi tiết: Schema chỉ cấu hình trong config

- DDL/migration/native SQL dùng tên bảng KHÔNG qualify schema. KHÔNG `CREATE SCHEMA`/`SET search_path`
  trong changeset.
- Schema resolve qua config property tương ứng với migration tool thật đang dùng (xác nhận trước khi
  viết migration — R21/R15 MUST DO).

### R34 Chi tiết: Forward-only state machine (khi HLD/BR quy định)

- CAS atomic `UPDATE ... WHERE state = <expected_from>` mandatory cho MỌI transition trên entity chính,
  khi HLD/domain-model quy định forward-only.
- CẤM backward regression nếu contract không cho phép (vd `SENT → REQUESTED` khi domain-model cấm).
- State loop-back hợp lệ (vd retry state) là hợp lệ khi domain-model quy định, không phải lỗi.

### R35 Chi tiết: UPSERT retry — chỉ khi BR yêu cầu rõ

- Nếu BR quy định UPSERT same row (không spawn NEW row) cho retry — verify đúng nội dung BR file thật
  trước khi code, KHÔNG suy đoán áp dụng generic pattern "mỗi retry = record mới" mặc định.

---

## Event, Integration & Testing

### R29 Chi tiết: Inbox idempotency

- Insert inbox row (unique constraint trên dedupe key) + business processing trong CÙNG transaction.
- Duplicate → `DataIntegrityViolationException` → ACK + skip (idempotent no-op).
- TTL vs permanent dedupe: theo quyết định HLD target — KHÔNG mặc định 1 trong 2 nếu chưa verify.

### R31 Chi tiết: External calls

- `WebClient` là default cho external HTTP call (KHÔNG `RestTemplate`, KHÔNG `@HttpExchange`/Resilience4j
  trừ khi HLD yêu cầu rõ — xem `library-ref.md §3`).
- Timeout: verify giá trị thật theo contract/HLD trước khi hardcode.
- Retry: theo policy target (manual backoff hoặc lib retry), chỉ retry 5xx/timeout, max attempts theo BR.
- KHÔNG retry 4xx hoặc 2xx-body-error (`code != 0` — HTTP-200 body-error rule nếu API dùng convention này).
- Fallback KHÔNG return `null`.

### R32 Chi tiết: Testing

- Unit tests bắt buộc cho service business logic, entity guard methods, mapper non-trivial, event
  handler pure logic, state machine transition.
- Integration test dùng Testcontainers khi cần verify hành vi DB-engine-specific hoặc broker publish/
  consume thật — KHÔNG dùng H2/in-memory cho behavior engine-specific.
- KHÔNG commit skipped tests (`@Disabled`) nếu không có documented blocker.

---

## HEXAGONAL CQRS ARCHITECTURE RULES (HEX-*)

> ⚠️ **MANDATORY — BẮT BUỘC TUÂN THỦ, trừ phần đã relax dưới đây (Adaptation)**.
> Nguồn: bộ 16-section DDD+Hexagonal checklist port từ SOURCE, đúc kết + verify qua 3 lần port thật.

### Package structure (BẮT BUỘC)

```
interfaces/{consumer,scheduler,rest}   → INBOUND adapters (framework-aware) — chỉ có rest/ nếu boundary có API công khai
application/{command,query,usecase,handler,port,result,mapper}  → use cases / orchestration
domain/{model,repository,service,event,exception}  → PURE JAVA (no framework)
infrastructure/{persistence,messaging,client,cache}  → OUTBOUND adapters
config/  → @Configuration wiring (gồm @Bean cho domain service)
```

### HEX Rule Index

| ID | Rule | Severity | Category |
|----|------|----------|----------|
| **HEX-1** | 4-layer dependency: `interfaces → application → domain`; `infrastructure → domain/app-port`; **domain → KHÔNG phụ thuộc layer nào**. CẤM chiều ngược. | major | Architecture |
| **HEX-2** | Inbound adapter (consumer/scheduler/controller) **CHỈ** gọi UseCase input port. CẤM gọi thẳng `JpaRepository`/repository impl/domain — **NGOẠI LỆ (relax, xem Adaptation dưới)**: khi handler chỉ có 1 impl và không cần multi-impl/test-double/swap thật, handler được tự chứa service logic (không bắt buộc tách UseCase interface riêng). | major | Architecture |
| **HEX-3** | Domain layer **KHÔNG** import Spring/JPA/broker/Redis/HTTP/JSON. KHÔNG annotation framework (`@Service`, `@Component`, `@Entity`, `@Table`...) trong `domain`. Wiring domain service qua `@Configuration` (`@Bean`). | **blocker** | Domain |
| **HEX-4** | JPA Entity (`*JpaEntity`) **KHÔNG** rời infrastructure layer — không return/expose ra application/domain/interfaces. | **blocker** | Boundary |
| **HEX-5** | Message DTO (broker/HTTP) **CHỈ** tồn tại ở `interfaces`. KHÔNG truyền vào application/domain. Adapter PHẢI map message → Command. | **blocker** | Boundary |
| **HEX-6** | Handler **KHÔNG** gọi `JpaRepository`/broker template/`RedisTemplate`/`WebClient` trực tiếp — chỉ qua output port (interface) khi (i) domain cần nghịch đảo dependency ra infra thật, (ii) pattern lặp lại ổn định đủ ngưỡng (≥3 collaborator tương tự), hoặc (iii) cần test double/multi-impl thật. Nếu không match 1 trong 3 điều kiện này — **relax**: gọi trực tiếp adapter cụ thể trong cùng layer, không bắt buộc port riêng. | major | Architecture |
| **HEX-7** | Mỗi business action (thay đổi trạng thái) = 1 `Command` (record, intent `Verb+Noun`) + Handler (implement service logic trực tiếp — UseCase interface riêng CHỈ khi cần multi-impl/test-double/swap thật, xem HEX-2 relax). CẤM tên mơ hồ: `ProcessCommand`, `HandleCommand`, `SaveCommand`, `UpdateDataCommand`. | major | CQRS |
| **HEX-8** | 1 Command = 1 business intent. **CẤM** gom nhiều intent bằng `source`/`type`/`mode` + `if/else`. Khác actor/source/permission/rule/audit/retry/idempotency → PHẢI tách Command riêng. KHÔNG tách theo số lượng field. | **blocker** | CQRS |
| **HEX-9** | Query CHỈ đọc: KHÔNG write DB, KHÔNG publish event, KHÔNG gọi external side-effect, KHÔNG gọi domain behavior gây đổi state, KHÔNG transaction write. | **blocker** | CQRS |
| **HEX-10** | Transaction boundary đặt ở **command Handler** (`@Transactional`); query Handler `@Transactional(readOnly = true)`. KHÔNG `@Transactional` ở interfaces hay domain. KHÔNG gọi external HTTP/service chậm bên trong transaction. | major | Data |
| **HEX-11** | Domain method tên theo nghiệp vụ (verb rõ nghĩa, vd `markSent`, `markFailed`, `scheduleRetry`). Aggregate KHÔNG public setter, tự bảo vệ invariant (đặc biệt state machine forward-only nếu HLD quy định, R34). Domain Service CHỈ dùng cho cross-aggregate logic. | major | Domain |
| **HEX-12** | Domain exception là business exception thuần — KHÔNG gắn HTTP status. | major | Error |
| **HEX-13** | Tách rõ các loại DTO theo boundary: Message/Request DTO (interfaces), Result/View (application out), JpaEntity (infra), Domain Aggregate (domain). Handler trả `Result`/`View` — **KHÔNG** trả aggregate thẳng ra interfaces. | **blocker** | Boundary |
| **HEX-14** | Command = ý định; Event = việc đã xảy ra (tên quá khứ). **CẤM** publish message broker trực tiếp trong domain — qua outbox/port. KHÔNG publish event trước khi transaction chính commit. | **blocker** | Event |
| **HEX-15** | Event payload có `version` khi contract có khả năng đổi (lấy từ contract event file; nếu contract không có version → `missing_input_doc`, R23). | minor | Event |
| **HEX-16** | Consumer/ingestion CHỈ: nhận message → parse → validate kỹ thuật → map sang Command → gọi UseCase/Handler. KHÔNG update DB trực tiếp, KHÔNG chứa domain logic. PHẢI idempotency bằng dedupe key unique-constraint (R29). | **blocker** | Event |
| **HEX-17** | Naming: `Verb+Noun+Command` / `Verb+Noun+Handler`; Port đặt tên theo nhu cầu application (KHÔNG theo công nghệ). CẤM `CommonService`/`BaseService`/`Helper`/`Utils` chứa nghiệp vụ (đề cao — xem lint gate `naming-rules.md`). | major | Naming |

**Ví dụ Command ĐÚNG:** `DispatchOutboundMessageCommand`, `MarkOrderShippedCommand`, `ScheduleRetryCommand`
**Ví dụ Command SAI:** `ProcessMessageCommand`, `HandleDataCommand`, `SaveMessageCommand`

### Adaptation — relax interface-per-collaborator

> **Phạm vi relax (CHỈ đúng chỗ này, không lan sang chỗ khác)** — quyết định đã verify qua 3 lần port
> Java thật, evidence gốc: HLD của target thật tự dẫn chiếu convention "chỉ port ở seam thật" khi pattern
> chưa lặp lại đủ ngưỡng (≥3 collaborator tương tự) hoặc chưa cần multi-impl/test-double/swap thật.
> - **Application layer, cùng layer**: Handler được phép TỰ LÀ service logic đã triển khai — KHÔNG bắt
>   buộc tách UseCase interface riêng rồi Handler implement nó, khi không có nhu cầu multi-impl/
>   test-double/swap thật.
> - **HEX-2/HEX-6** (output port bắt buộc ra infra): chỉ bắt buộc Port khi (i) domain cần nghịch đảo
>   dependency ra infra thật, (ii) pattern lặp lại ổn định đủ ngưỡng, hoặc (iii) cần test double/multi-impl
>   thật. Nếu không match, gọi trực tiếp adapter cụ thể trong cùng layer.
> - **GIỮ NGUYÊN không đổi**: HEX-1/HEX-3 (domain purity), HEX-4 (JpaEntity không rời infra), HEX-5 (DTO
>   không vào domain), HEX-8/HEX-9 (1 Command = 1 intent, Query no side-effect), HEX-10..HEX-16, toàn bộ
>   R-rules coding/data/event/security, và phần checklist khác của `architecture-patterns.md` — KHÔNG
>   relax thêm gì ngoài phạm vi đã nêu.

Trước khi áp dụng relax cho TARGET mới: verify HLD thật của TARGET có tự justify pattern này không (đọc
`design/design/HLD.md` §kiến trúc/package convention). KHÔNG copy relax này như mặc định toàn cục nếu HLD
target không nói gì — mặc định vẫn là HEX-2/HEX-6 strict (port bắt buộc) trừ khi có evidence rõ.

### FORBIDDEN (Hexagonal — REJECT NGAY)

| # | KHÔNG làm | Rule |
|---|-----------|------|
| H1 | Consumer/Scheduler/Controller gọi thẳng Repository/JPA (bỏ qua Handler) | HEX-2 — lint gate `scripts/lint-architecture.py` FAIL build |
| H2 | Domain import Spring/JPA/broker/Redis/HTTP (annotation framework trong domain) | HEX-3 — lint gate `scripts/lint-architecture.py` FAIL build |
| H3 | Command dùng chung cho nhiều business intent (`if source == X/Y`) | HEX-8 |
| H4 | Query có side-effect (write/publish/external mutate) | HEX-9 |
| H5 | JPA Entity đi ra khỏi infrastructure (hoặc bị import từ layer khác) | HEX-4 — lint gate `scripts/lint-architecture.py` FAIL build |
| H6 | Message/Request DTO đi vào domain (hoặc application) | HEX-5 |
| H7 | Handler chứa `if/else` theo source để xử lý nhiều intent | HEX-8 |
| H8 | Message broker publish trực tiếp trong domain | HEX-14 (nửa "domain không import broker" đã cover bởi H2/lint-architecture) |
| H9 | Naming banned-term (`Helper`/`Util(s)`/`Manager`/`Common`/`Base`/`Process`/`Handle`/`Data`/`Impl`) làm phần phân biệt duy nhất, không kèm domain context | HEX-17 — lint gate `scripts/lint-naming` (qua `scripts/lint`) FAIL build |
| H10 | Layer import sai chiều (domain phụ thuộc bất kỳ layer nào; application import interfaces; infrastructure import interfaces) | HEX-1 — lint gate `scripts/lint-architecture.py` FAIL build |

`scripts/lint-architecture.py` (static text scan, không cần build — xem docstring script cho scope
chính xác, chỉ implement cho stack `java`) enforce H1/H2/H5/H10 (HEX-1/2/3/4) tự động, chạy như 1
phần `scripts/agent-check`. Các rule Hexagonal còn lại (HEX-5/9/13/14 phần return-type, HEX-6/7/8/
11/12/15/16) cần phân tích sâu hơn import-scan (return type, method body) — vẫn do `review-agent`
(LLM judgment) verify.

**Câu chốt cho agent:**
> Code phải bám business intent, không bám broker/external API cụ thể.
> Application điều phối. Domain quyết định nghiệp vụ (state machine, retry eligibility). Infrastructure
> chỉ triển khai kỹ thuật (HTTP call, broker publish, DB persist).

---

## Rule Priority

Khi có xung đột giữa các rules:

1. **Architecture rules** (highest priority) — gồm HEX-1, HEX-3, HEX-4 (boundary purity, không relax)
2. **Data integrity rules** (entity constraints, HLD/data-contract compliance, R34 state machine)
3. **Consistency rules** (R14 cross-check, R15 multi-entity, R16 event structure)
4. **CQRS / Domain modeling rules** (HEX-7..HEX-12, HEX-14..HEX-17)
5. **Coding rules** (patterns, conventions)
6. **Style rules** (naming, formatting — với lint gate thật, xem `naming-rules.md`)
