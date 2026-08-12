# HEXAGONAL ARCHITECTURE VALIDATION CHECKLIST

> Checklist cho Hexagonal (relax interface-per-collaborator, xem `coding-rules.md`). Kết hợp HEX-1..HEX-17.
> ⚠️ Vi phạm `blocker` → review FAIL.

---

## Layer Dependency (HEX-1) — blocker nếu sai chiều

- [ ] `interfaces → application` (OK)
- [ ] `application → domain` (OK)
- [ ] `infrastructure → domain` / `application port` (OK)
- [ ] `domain → KHÔNG phụ thuộc layer nào` (PURE)
- [ ] Domain → application (FORBIDDEN)
- [ ] Domain → infrastructure (FORBIDDEN)
- [ ] infrastructure → application non-port (FORBIDDEN)

## Inbound Adapters (interfaces/) — HEX-2, HEX-5, HEX-16

- [ ] Consumer/Scheduler/Controller CHỈ gọi Handler (KHÔNG repo/JPA/mapper/domain trực tiếp) — **blocker**
- [ ] Message/Request DTO CHỈ ở `interfaces` — **blocker**
- [ ] Adapter map Message → Command (không truyền DTO vào application)
- [ ] Consumer: parse→validate kỹ thuật→map→Handler; idempotency dedupe key unique constraint (R29); ack
      behavior đúng theo semantics broker thật — **blocker**

## Application — HEX-6..HEX-10, HEX-13, HEX-17 (relax note applied)

- [ ] Mỗi state-change action = Command (record) + Handler (impl trực tiếp, KHÔNG bắt buộc UseCase
      interface riêng trừ khi cần multi-impl/test-double/swap thật)
- [ ] Command tên business intent `Verb+Noun+Command`, KHÔNG mơ hồ (Process/Handle/Save/UpdateData)
- [ ] 1 Command = 1 intent; KHÔNG `if (source==...)` gom nhiều intent — **blocker**
- [ ] Handler chỉ dùng output port khi match relax condition (i/ii/iii); nếu không, gọi adapter trực
      tiếp trong cùng layer là OK
- [ ] `@Transactional` ở command Handler; KHÔNG external call chậm (WebClient) trong tx
- [ ] Handler trả Result — KHÔNG trả domain aggregate ra interfaces — **blocker**
- [ ] Repository port ở domain (returns Aggregate, luôn bắt buộc — KHÔNG thuộc phạm vi relax)

## Domain (PURE JAVA) — HEX-3, HEX-11, HEX-12, HEX-14

- [ ] Domain KHÔNG import Spring/JPA/broker/Redis/HTTP/JSON; KHÔNG `@Service`/`@Component`/`@Entity` — **blocker**
- [ ] Aggregate: business logic, tên method nghiệp vụ, KHÔNG public setter, tự bảo vệ invariant
      (state machine forward-only nếu HLD quy định)
- [ ] Domain exception KHÔNG gắn HTTP status (map ở interfaces qua ProblemDetail nếu cần)
- [ ] KHÔNG publish message broker trực tiếp trong domain — qua outbox/port — **blocker**

## Infrastructure (adapters) — HEX-4

- [ ] JpaEntity CHỈ ở infrastructure; KHÔNG rời layer — **blocker**
- [ ] JpaEntity: PK type theo data-contract thật (verify trước, không mặc định đồng nhất); KHÔNG extends
      base class chung (dùng Spring Data JPA Auditing `@EntityListeners`)
- [ ] PersistenceMapper JpaEntity↔Aggregate
- [ ] Outbox/Inbox theo `templates/messaging_kit.md` — cơ chế cụ thể verify từ HLD target trước, KHÔNG
      generic pattern mặc định — **blocker** nếu vi phạm quyết định HLD đã chốt
- [ ] Publisher adapter → outbox writer; batch/per-event save đúng theo R19 exception cho outbox

## Event / DTO separation — HEX-13, HEX-15

- [ ] Tách rõ: Message/Request DTO (interfaces) / Result (application out) / JpaEntity (infra) / Aggregate (domain)
- [ ] Event payload giữ nested structure từ contract (R16); routing key/topic từ contract event registry (R17)
- [ ] Event payload versioning nếu contract có (nếu thiếu → `missing_input_doc`, R23)

## Package Structure

- [ ] `interfaces/{consumer,scheduler}` đầy đủ (KHÔNG có `rest/` trừ khi CHARTER cho phép REST công khai)
- [ ] `application/{command,handler,port(optional),result,mapper}`
- [ ] `domain/{model/aggregate,repository,service,exception}`
- [ ] `infrastructure/{persistence/{entity,jpa,mapper,repository},messaging/{outbox,inbox,publisher},client,cache}`
- [ ] Naming lint gate PASS (`scripts/lint` — banned-term check, xem `../naming-rules.md`)
