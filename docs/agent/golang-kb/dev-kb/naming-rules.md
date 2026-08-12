# Naming Dictionary (Determinism Rules) — Go

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.** Naming lint gate
> mô tả dưới đây CHƯA được test trên code Go thật (khác Java — 3 lần port đã verify bắt lỗi thật, kể cả
> brownfield). Verify kỹ khi lần port Go đầu tiên chạy `scripts/golang/lint-naming.py`.

> **MỤC ĐÍCH**: Đảm bảo output nhất quán khi nhiều agent/session cùng generate code Go cho boundary này.

---

## Local Variable Names (BẮT BUỘC dùng đúng tên)

| Context | Variable Name | KHÔNG dùng |
|---------|--------------|------------|
| List of entities | `entities` (hoặc `orders`/tên số nhiều cụ thể nếu rõ hơn) | `items`, `results`, `data`, `list` |
| Single entity | `entity` (hoặc tên cụ thể `order`) | `item`, `record`, `obj`, `model` |
| Response từ service | `resp` hoặc `response` | `result`, `res`, `ret`, `output` |
| Error (Go convention BẮT BUỘC) | `err` | `error` (shadow builtin type), `e` |
| Context (Go convention BẮT BUỘC) | `ctx` (luôn tham số đầu tiên) | `context`, `c` (ambiguous với các use khác) |
| Saved entity | `saved` | `persisted`, `created`, `stored` |
| Existing entity (từ DB) | `existing` | `current`, `found`, `fetched` |
| Outbox entry | `outboxEvent` | `outboxEntry`, `outboxRecord` |
| Inbox entry | `inboxRecord` | `inboxEntry`, `inboxEvent` (tránh trùng tên với domain Event) |
| Dedupe key | `dedupeKey` | `messageID` (trừ khi field HLD ghi rõ khác), `id` (ambiguous) |
| Loop variable | tên số ít của slice (`order` cho `orders`) | `e`, `element`, `item` (khi có tên rõ nghĩa hơn) |

---

## Error Message Patterns (BẮT BUỘC dùng đúng format — dùng cho `fmt.Errorf`)

```go
// Entity not found
fmt.Errorf("%s not found: id=%s", entityName, id)

// Invalid status transition
fmt.Errorf("invalid state transition for %s: expected one of %v, got %s", entityName, expectedStates, current)

// Duplicate dedupe key
fmt.Errorf("duplicate dedupe key: %s — idempotent skip", dedupeKey)

// Retry exhausted
fmt.Errorf("max retry attempts exceeded for %s: id=%s, attempts=%d", entityName, id, retryCount)

// Validation error (field required) — dùng validator tag thay vì tự viết khi có thể (library-ref.md §7)
fmt.Errorf("%s is required", fieldName)
```

---

## Godoc Patterns (BẮT BUỘC theo template)

```go
// {{FunctionName}} {{action mô tả ngắn}}.
//
// Guards: {{list of state guards, nếu có}}.
// Events: {{list of events published, nếu có}}.
func (uc *CreateOrderUseCase) Execute(ctx context.Context, cmd CreateOrderCommand) (*OrderResult, error)

// {{FunctionName}} retrieves {{entity}} by {{criteria}}.
func (r *OrderRepository) FindByID(ctx context.Context, id string) (*Order, error)
```

Go convention: Godoc comment BẮT ĐẦU BẰNG chính tên symbol (linter `golint`/`staticcheck` enforce), khác
Javadoc của Java không có ràng buộc này.

---

## Domain Method Naming (BẮT BUỘC)

| Action | Method Name Pattern | KHÔNG dùng |
|--------|-------------------|------------|
| Create new (factory) | `New{{Entity}}(...)` (package-level function, KHÔNG method) | `Create{{Entity}}`, `Build{{Entity}}` (trừ khi convention team khác đã chốt) |
| State transition | `{{action}}()` (verb = business action, vd `MarkSent`, `MarkFailed`, `ScheduleRetry`) | `ChangeState`, `SetState` |
| Validate guards | unexported: `validateState(...)` (lowercase = package-private, Go convention thay `private` keyword) | `checkState`, `assertState` |

**Ví dụ cụ thể**:
```go
func NewOrder(id, customerID string) *Order { /* ... */ }
func (o *Order) MarkConfirmed() error { /* ... */ }
func (o *Order) MarkShipped(trackingRef string) error { /* ... */ }
func (o *Order) MarkCancelled(reason string) error { /* ... */ }
func (o *Order) ScheduleRetry(nextAttemptAt time.Time) error { /* ... */ }
```

---

## Repository Method Naming (BẮT BUỘC)

| Query | Method Name | KHÔNG dùng |
|-------|------------|------------|
| Find by ID | `FindByID(ctx, id string) (*Entity, error)` | `GetByID`, `FetchByID` |
| Find by dedupe key | `FindByDedupeKey(ctx, key string) (*Entity, error)` | `GetByDedupeKey` |
| Check exists (dedupe) | `ExistsByDedupeKey(ctx, key string) (bool, error)` | `IsExists`, `HasEntity` |
| Outbox pending | `FindPendingOrRetryDue(ctx, now time.Time) ([]Entity, error)` | `GetPending`, `FetchOutbox` |
| Outbox with lock (Postgres) | Raw SQL: `... FOR UPDATE SKIP LOCKED` | N/A |

**Go interface naming convention riêng** (khác Java): interface tên ngắn theo `-er` suffix khi interface
chỉ có 1-2 method mô tả HÀNH ĐỘNG (`Reader`, `Writer`, `Notifier`), hoặc tên danh từ khi interface đại
diện 1 khái niệm nghiệp vụ rõ ràng có nhiều method (`OrderRepository`). KHÔNG dùng prefix `I` (không phải
convention Go, khác C#/`IOrderRepository`).

---

## DTO / Struct Naming (BẮT BUỘC)

| Struct Type | Pattern | Ghi chú |
|----------|---------|---------|
| Event payload (outbound) | `{{EventName}}Payload` | struct, marshal JSON |
| Event message (inbound, consumer) | `{{EventName}}Message` | struct, unmarshal JSON |
| Result (use case output) | `{{Entity}}Result` | struct |
| Persistence row (adapter layer) | `{{entity}}Row` (unexported, lowercase — chỉ dùng nội bộ package adapter) | struct với `db` tag |

---

## Use Case Naming (tương đương Command/Handler của Java)

> Determinism cho use case naming. Tên PHẢI bám **business intent**, KHÔNG bám framework/driver API.
> Interface (Port) riêng CHỈ khi cần multi-impl/test-double/swap thật (xem `coding-rules.md` §Adaptation).

| Artifact | Pattern | Ví dụ ĐÚNG | KHÔNG dùng |
|----------|---------|-----------|------------|
| Command struct (write intent input) | `{{Verb}}{{Noun}}Command` | `CreateOrderCommand`, `MarkOrderShippedCommand` | `ProcessCommand`, `HandleCommand`, `UpdateDataCommand` |
| Use case struct (impl trực tiếp) | `{{Verb}}{{Noun}}UseCase` | `CreateOrderUseCase` | `OrderService` (quá chung, không rõ action) |
| Output port (khi cần, theo relax rule) | `{{Capability}}er` hoặc `{{Capability}}Port` theo nhu cầu | `EventPublisher`, `AggregatorClient` | `RabbitPort`, `SQLPort` (KHÔNG theo công nghệ) |
| Repository port (domain) | `{{Entity}}Repository` | `OrderRepository` | — |
| Outbound adapter (impl) | tên theo công nghệ + `Repository`/tên port | `PostgresOrderRepository`, `HTTPAggregatorClient` | — |

**Package determinism:**
- Command struct: cùng file với use case (`usecase/create_order.go`)
- Use case: `internal/usecase/`
- Output port (khi cần): định nghĩa cạnh nơi consume (`internal/usecase/port/` nếu dùng chung nhiều use
  case, hoặc ngay trong file usecase nếu chỉ 1 nơi dùng)
- Repository port: `internal/domain/repository.go` (cạnh aggregate liên quan)
- Inbound adapter: `internal/handler/{http,consumer}/`

---

## Naming Lint Gate (BẮT BUỘC — enforcement thật, không chỉ doc)

> **Cùng tinh thần Adaptation 3c của Java** — rule cấm tên mơ hồ có gate lint thật, không chỉ ghi trong
> doc. **CHƯA test trên code Go thật** (xem cảnh báo đầu file) — verify kỹ khi port lần đầu.

**Banned terms** (khi là phần phân biệt DUY NHẤT trong tên type/function/method/field, KHÔNG kèm domain
verb/noun rõ nghĩa):

```
Helper, Util, Utils, Manager, Common, Base, Process, Handle, Data
```

**Khác biệt QUAN TRỌNG so với banned-list Java — KHÔNG copy máy móc**:

- **KHÔNG cấm `Impl` suffix** vì Go **không có khái niệm "Impl" như Java**. Go idiom là struct cụ thể
  implement interface ngầm định (structural typing) — không có convention đặt tên `XxxImpl` để phân biệt
  với interface `Xxx`. Nếu code Go xuất hiện tên `XxxImpl`, đây thường là dấu hiệu code đang bị ảnh hưởng
  bởi thói quen Java/C# không phù hợp idiom Go — nên bị flag ở review (không phải banned-term lint, mà là
  "code smell: non-idiomatic Go"), không nhất thiết phải fail gate cứng như banned-term thật.
- **KHÔNG cấm suffix `-er` cho interface** (`Reader`, `Writer`, `Notifier`) — đây là convention Go chuẩn,
  hoàn toàn khác `Manager`/`Helper` (banned vì mơ hồ, không mô tả rõ single responsibility).

**Ví dụ VI PHẠM** (banned term là phần định danh chính, không rõ domain):
- `OrderHelper` ❌ → tên theo domain action cụ thể (vd `OrderPriceCalculator` nếu là tính giá) ✅
- `CommonService` ❌ → tách theo business intent cụ thể (vd `CreateOrderUseCase`) ✅
- `ProcessCommand` ❌ → `CreateOrderCommand` ✅
- `DataUtils` ❌ → tên theo domain action cụ thể ✅

**KHÔNG vi phạm** (banned term xuất hiện nhưng có domain context rõ):
- `OrderDataMapper` — `Data` có domain context rõ (`OrderData` không mơ hồ khi ghép cụ thể — nhưng CẦN
  xét kỹ: nếu tên có thể rút gọn thành `OrderMapper` mà không mất nghĩa, `Data` là thừa và nên bỏ, không
  nhất thiết vi phạm gate nhưng review nên gợi ý đơn giản hoá).
- `PaymentGatewayClient` — không match banned term nào.

**Cơ chế gate**: script `scripts/golang/lint-naming.py` scan `internal/**/*.go` (hoặc thư mục nguồn theo
`design/MANIFEST.md`) theo regex banned-term list trên type/function/method identifier (parse bằng
regex/AST đơn giản trên source Go text, KHÔNG cần Go compiler), fail nếu match mà KHÔNG kèm domain
verb/noun rõ nghĩa. Chi tiết implementation: [../../../../scripts/golang/lint-naming.py](../../../../scripts/golang/lint-naming.py)
(khi đã tạo — xem PORT-GUIDE.md cho hướng dẫn tạo lần port đầu tiên, KHÔNG copy máy móc
`scripts/java/lint-naming.py` vì token/AST shape khác nhau giữa 2 ngôn ngữ).
