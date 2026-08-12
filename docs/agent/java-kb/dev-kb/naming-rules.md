# Naming Dictionary (Determinism Rules) — {{BOUNDARY_NAME}} (Java)

> Đúc kết từ 3 lần port harness Java thật — xem [README.md](../README.md).

> **MỤC ĐÍCH**: Đảm bảo output nhất quán khi nhiều agent/session cùng generate code cho service này.
> Mọi variable names, error messages, javadoc patterns PHẢI tuân theo dictionary này.

---

## Local Variable Names (BẮT BUỘC dùng đúng tên)

| Context | Variable Name | KHÔNG dùng |
|---------|--------------|------------|
| List of entities | `entities` | items, results, data, list, records |
| Single entity | `entity` | item, record, obj, model |
| Response from service | `response` | result, res, ret, output |
| Message/event received | `event` | message, payload, notification (khi là domain event) |
| Envelope wrapper (nếu event có envelope chuẩn) | `envelope` | wrapper, header |
| Saved entity | `saved` | persisted, created, stored |
| Updated entity | `updated` | modified, changed |
| Existing entity (from DB) | `existing` | current, found, fetched, loaded |
| Outbox entry | `outboxEvent` | outboxEntry, outboxRecord, outboxMessage |
| Inbox entry | `inboxEvent` | inboxEntry, inboxRecord |
| Dedupe key (theo data-contract) | tên field thật từ contract | id (ambiguous nếu contract dùng tên khác) |
| Iterator variable (loop) | `item` | e, element, entry |

---

## Error Message Patterns (BẮT BUỘC dùng đúng format)

```java
// Entity not found
"{{EntityName}} not found with id: " + id

// Invalid status transition
"Invalid state transition for {{EntityName}}: expected [" + expectedStates + "], got [" + entity.getState() + "]"

// Duplicate dedupe key (inbox dedupe)
"Duplicate dedupe key: " + dedupeKey + " — idempotent skip"

// Retry exhausted
"Max retry attempts exceeded for {{EntityName}}: " + id + ", attempts=" + retryCount

// Validation error (field required)
"{{fieldName}} is required"
```

---

## Method Javadoc Patterns (BẮT BUỘC theo template)

```java
// Command method (write operation)
/**
 * {{Action}} {{entity}}.
 * Guards: {{list of state guards}}.
 * Events: {{list of events published}}.
 */

// Query method (read operation)
/**
 * Retrieves {{entity}} by {{criteria}}.
 */

// Event handler method
/**
 * Handles {{eventName}} event.
 * Updates: {{list of entities/fields updated}}.
 */
```

---

## Aggregate Method Naming (BẮT BUỘC)

| Action | Method Name Pattern | KHÔNG dùng |
|--------|-------------------|------------|
| Create new | `create(...)` hoặc `static create(...)` factory | new, build, make, init |
| State transition | `{{action}}()` (verb = business action, vd `markSent`, `markFailed`, `scheduleRetry`) | changeState, setState |
| Validate guards | Private: `validateState(...)` | checkState, assertState |

**Ví dụ cụ thể:**
```java
public static OrderRecord create(String orderId, String businessId, ...)
public void markSent(String partnerRef)
public void markSucceeded()
public void markFailed(String errorCode, String errorMessage)
public void scheduleRetry(Instant nextAttemptAt)
```

---

## Repository Method Naming (BẮT BUỘC)

| Query | Method Name | KHÔNG dùng |
|-------|------------|------------|
| Find by ID | `findById(String id)` | getById, fetchById |
| Find by dedupe key | `findByDedupeKey(String key)` | getByKey |
| Check exists (dedupe) | `existsByDedupeKey(String key)` | isExists, hasEntity |
| Outbox pending | `findPendingOrRetryDue(Instant now)` | getPending, fetchOutbox |
| Outbox with lock | Native: `@Query("... FOR UPDATE SKIP LOCKED")` | N/A |

---

## DTO Naming (BẮT BUỘC)

| DTO Type | Pattern | Java Type |
|----------|---------|-----------|
| Event payload (outbound) | `{{EventName}}Payload` | record |
| Event message (inbound, consumer) | `{{EventName}}Message` | record |
| Result (command output) | `{{Entity}}Result` | record |

---

## CQRS Naming (BẮT BUỘC — Command/Handler, HEX-7/HEX-17)

> Determinism cho Command/Handler naming. Tên PHẢI bám **business intent**, KHÔNG bám broker/API.
> UseCase interface riêng CHỈ khi cần multi-impl/test-double/swap thật (xem `coding-rules.md`
> Adaptation relax HEX-2/HEX-6).

| Artifact | Pattern | Ví dụ ĐÚNG | KHÔNG dùng |
|----------|---------|-----------|------------|
| Command (write intent) | `{{Verb}}{{Noun}}[Qualifier]Command` (record) | `DispatchOutboundMessageCommand`, `MarkOrderShippedCommand`, `ScheduleRetryCommand` | `ProcessCommand`, `HandleCommand`, `SaveCommand`, `UpdateDataCommand` |
| Handler (impl, service logic trực tiếp) | `{{Verb}}{{Noun}}[Qualifier]Handler` | `DispatchOutboundMessageHandler` | `MessageServiceImpl` |
| Output port (khi cần, theo relax rule) | `{{Capability}}Port` (theo nhu cầu app) | `EventPublisherPort`, `ExternalServiceClientPort` | `RabbitPort`, `JpaPort` (KHÔNG theo công nghệ) |
| Repository port (domain) | `{{Entity}}Repository` | `OrderRecordRepository` | — |
| Outbound adapter | tên theo công nghệ impl | `OrderRecordRepositoryImpl`, `ExternalServiceWebClientAdapter` | — |

**Package determinism:**
- Command: `application.command`
- Handler: `application.handler`
- Output port (khi cần): `application.port.out` (Repository port: `domain.repository`)
- Result: `application.result`
- Inbound adapter: `interfaces.{consumer,scheduler,rest}` (message DTO: `interfaces.consumer.message`)

---

## Naming Lint Gate (BẮT BUỘC — enforcement thật, không chỉ doc)

> **Đề cao qua 3 lần port harness Java thật**: rule cấm tên mơ hồ KHÔNG relax — ĐỀ CAO hơn với 1 lint
> gate thật chạy qua `scripts/lint` (đăng ký trong `scripts/agent-check`). Doc rule một mình không đủ vì
> agent có thể lơ đi; gate phải fail build khi vi phạm.

**Banned terms** (khi là phần phân biệt DUY NHẤT trong tên class/method/field, KHÔNG kèm domain
verb/noun rõ nghĩa):

```
Helper, Util, Utils, Manager, Common, Base, Process, Handle, Data, Impl
```

**Ví dụ VI PHẠM** (banned term là phần định danh chính, không rõ domain):
- `MessageHelper` ❌ → `OutboundMessageFormatter` ✅ (nếu là formatting logic cụ thể)
- `CommonService` ❌ → tách theo business intent cụ thể (vd `DispatchOutboundMessageHandler`) ✅
- `ProcessCommand` ❌ → `DispatchOutboundMessageCommand` ✅
- `DataUtils` ❌ → tên theo domain action cụ thể ✅

**KHÔNG vi phạm** (banned term xuất hiện nhưng có domain context rõ, hoặc là suffix kỹ thuật chuẩn có
định nghĩa rõ trong convention khác):
- `OrderRecordRepositoryImpl` — `Impl` là suffix kỹ thuật chuẩn cho adapter implement port, KHÔNG
  phải phần phân biệt nghiệp vụ duy nhất (tên gốc `OrderRecordRepository` đã rõ domain).
- `ExternalServiceWebClientConfig` — không match banned term nào.

**Cơ chế gate**: script `scripts/java/lint-naming.py` (đăng ký trong `scripts/lint`, xem
`scripts/agent-check`) scan `src/main/java/**/*.java` theo regex banned-term list trên class/method/field
identifier, fail nếu match mà KHÔNG kèm domain verb/noun rõ nghĩa (heuristic: prefix trước banned term
dài đủ để coi là domain context thật). Có mode `--report-only` cho brownfield (code sẵn có) — chỉ báo
cáo, không block. Chi tiết implementation: [../../../../scripts/java/lint-naming.py](../../../../scripts/java/lint-naming.py).

### Exact-ban — filler word đứng MỘT MÌNH (ported từ api-messaging-gen-service)

Ngoài suffix ban ở trên (`Helper`/`Util(s)`/...), script còn có 1 cơ chế thứ 2 — **exact-match,
case-insensitive, tuyệt đối không allowlist**: các filler word sau bị CẤM khi CHÍNH LÀ toàn bộ tên
field/local var/method param/catch-variable (không phải suffix — có domain qualifier ghép vào thì
PASS):

```
context, ctx, tx, temp, tmp, obj, val, info, str, num, arr, list, map, item, items,
result, res, resp, req, params, args, opts, flag, state, entry, meta, misc, stuff, thing
```

**Ví dụ FAIL**: `String context;`, `void handle(AcceptMessageCommand req)`, `catch (Exception temp)`.
**Ví dụ PASS** (ghép domain noun — không phải exact-match): `requestContext`, `walletTxId`,
`acceptedItems`. **Ngoại lệ hẹp duy nhất**: `args` trong đúng `public static void main(String[] args)`.

Scan phủ method parameter + catch-clause variable (ngoài class/field/local-var/method name qua
`DECL_PATTERN` hiện có) — xem `scripts/java/lint-naming.py` (`SIGNATURE_RE`/`CATCH_RE`).
