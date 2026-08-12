# Architecture Patterns — Clean Architecture (Go idiomatic)

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

> Boundary Go dùng **Clean Architecture** theo package layout Go idiomatic (không phải Java package-by-layer
> 1:1 dịch máy móc — Go có convention riêng: package nhỏ, cohesive, export tối thiểu).

---

## Package Structure (BẮT BUỘC)

```text
cmd/{{service}}/main.go              → entrypoint, wiring (tương đương @Configuration của Java)

internal/
├── domain/                          → PURE Go (không import framework/driver)
│   ├── {aggregate}.go               → struct + method (business logic, state machine)
│   ├── errors.go                    → domain error type (sentinel hoặc typed error)
│   └── repository.go                → repository interface (Port — CHỈ khi cần seam thật, xem relax rule)
│
├── usecase/                         → application layer (tương đương application/handler Java)
│   ├── {verb}_{noun}.go             → 1 file = 1 use case (struct + method Execute/Handle)
│   └── port/                        → output port interface (CHỈ khi cần — relax rule dưới)
│
├── adapter/                         → OUTBOUND adapters (implement domain/usecase port)
│   ├── repository/                  → DB implementation (implement domain.Repository)
│   ├── httpclient/                  → external HTTP client adapter
│   ├── messaging/
│   │   ├── outbox/                  → outbox table writer + poller
│   │   └── inbox/                   → inbox dedupe writer
│   └── cache/                       → cache client adapter
│
├── handler/                         → INBOUND adapters (framework-aware)
│   ├── http/                        → HTTP handler (net/http, chi, echo — theo library-ref.md)
│   └── consumer/                    → message consumer handler
│
└── port/                            → shared port interfaces khi > 1 adapter cần cùng contract
    (thường KHÔNG cần thư mục riêng — port interface đặt cạnh consumer của nó: domain/repository.go,
    usecase/port/*.go — chỉ tách port/ riêng khi dùng chung bởi ≥2 package con)

pkg/                                 → code dùng lại được bởi module khác (nếu có) — KHÔNG business logic
```

**Khác Java rõ rệt**: Go không có DI container (Spring). Wiring thủ công trong `cmd/{{service}}/main.go`
(constructor injection bằng cách truyền dependency qua struct field / constructor function
`NewXxx(deps...) *Xxx`), không có annotation-based wiring.

---

## Dependency Direction (BẮT BUỘC — giữ tinh thần HEX-1 của Java)

```text
handler (inbound)  → usecase → domain
adapter (outbound) → domain + usecase/port
domain → KHÔNG import package nào trong internal/{usecase,adapter,handler}, KHÔNG import 3rd-party
         framework/driver (net/http OK vì stdlib, nhưng KHÔNG import driver DB/message broker cụ thể)
```

Cấm chiều ngược: `domain` import `usecase`/`adapter`/`handler`. Go compiler tự chặn phần lớn import cycle,
nhưng KHÔNG chặn "domain import sqlx/pgx trực tiếp" — đây là rule phải tự enforce (review + lint), Go
không có annotation processor như Spring để tự động chặn.

---

## Adaptation — port/interface CHỈ khi cần seam thật (giữ tinh thần Java Adaptation 3b)

> Go không có interface-heavy DI như Spring. Định nghĩa interface ở nơi CONSUME nó (Go idiom: "accept
> interfaces, return structs"), KHÔNG định nghĩa interface ở nơi implement.

**Quy tắc relax (cùng tinh thần Java HEX-2/HEX-6, áp dụng cho Go)**:

- Use case struct field kiểu concrete struct OK khi chỉ có 1 implementation thật và không cần test
  double/multi-impl/swap thật.
- Định nghĩa `interface` (Port) CHỈ khi: (i) cần đảo dependency ra infra thật (domain cần gọi ra ngoài
  mà không import trực tiếp driver), (ii) cần test double (interface nhỏ, 1-3 method, để mock trong unit
  test), hoặc (iii) có ≥2 implementation thật cần swap runtime.
- **KHÔNG relax**: domain package hoàn toàn không import driver/framework (tương đương HEX-1/HEX-3 Java —
  đây là ranh giới cứng, không thương lượng theo threshold nào).
- Interface Go nên NHỎ (1-3 method — "the bigger the interface, the weaker the abstraction", idiom Go
  chuẩn), khác Java nơi interface có thể lớn hơn theo convention Spring repository.

**Ví dụ interface nhỏ hợp lý (Port thật cần thiết)**:

```go
// domain/repository.go — Port, domain định nghĩa, adapter/repository implement
type OrderRepository interface {
    FindByID(ctx context.Context, id string) (*Order, error)
    Save(ctx context.Context, order *Order) error
}
```

**Ví dụ KHÔNG cần interface (chỉ 1 impl, gọi trực tiếp struct)**:

```go
// usecase/create_order.go — dùng struct cụ thể, không cần OrderNotifierPort nếu chỉ có 1 kênh
// notify duy nhất và không cần test double riêng cho nó (unit test có thể fake ở tầng khác)
type CreateOrderUseCase struct {
    repo OrderRepository // interface — cần vì repo luôn cần test double
    // KHÔNG: notifier NotifierPort — nếu chỉ 1 impl thật, dùng *EmailNotifier trực tiếp
}
```

---

## Persistence convention

Không dùng ORM nặng ký (GORM) trừ khi HLD/team quyết định — mặc định `sqlx`/`pgx` (query gần SQL thật,
kiểm soát rõ, hiệu năng tốt hơn cho service backend thuần). Model persistence (struct + tag `db:"..."`)
đặt tại `adapter/repository/`, KHÔNG đặt trong `domain/` — domain struct thuần không có tag ORM (tương
đương HEX-4 JpaEntity-không-rời-infra của Java, nhưng ở Go là "đừng để struct domain dính `db`/`json` tag
phục vụ riêng cho persistence — tag `json` cho domain struct chấp nhận được nếu domain expose ra ngoài
qua event/API, nhưng `db` tag persistence-specific phải ở struct riêng tại adapter layer").

Ví dụ tách domain struct vs persistence struct:

```go
// domain/order.go — thuần business, KHÔNG có db tag
type Order struct {
    ID     string
    Status OrderStatus
    // ...
}

// adapter/repository/order_row.go — persistence-specific, có db tag, convert 2 chiều
type orderRow struct {
    ID     string `db:"id"`
    Status string `db:"status"`
}

func (r orderRow) toDomain() *domain.Order { /* ... */ }
func fromDomain(o *domain.Order) orderRow { /* ... */ }
```

---

## Messaging convention (nếu boundary event-driven)

Đọc `design/design/HLD.md` + `design/design/integration/*.md` + `design/contracts/event/*.md` TRƯỚC khi
chọn cơ chế outbox/inbox — chỉ dùng pattern generic dưới làm fallback khi HLD KHÔNG quy định khác (cùng
nguyên tắc Adaptation 3d đã áp dụng cho Java).

**Outbox (fallback generic, khi HLD không quy định khác)**: bảng outbox insert trong CÙNG transaction
DB với state change nghiệp vụ, poller/worker riêng (goroutine + `time.Ticker`, hoặc cron job ngoài process)
drain và publish, backoff + max retry theo BR/HLD thật.

**Inbox (dedupe)**: unique constraint trên dedupe key (tương đương `msg_id` của Java), transaction cùng
lúc insert dedupe row + xử lý business. Duplicate → catch constraint violation error → ACK + skip
idempotent, KHÔNG raise error.

Chi tiết implementation: [templates/messaging_kit.md](templates/messaging_kit.md).

---

## Context propagation (thay cho tenant/user context của Java)

Go dùng `context.Context` xuyên suốt mọi function boundary (không phải field truyền tay như Java field
injection) — tương đương `business_id`/`correlation_id` propagation của Java qua envelope. Convention:

```go
func (uc *CreateOrderUseCase) Execute(ctx context.Context, cmd CreateOrderCommand) (*OrderResult, error) {
    // lấy correlation_id/business context từ ctx nếu upstream đã set (middleware/interceptor)
    correlationID := ctxutil.CorrelationID(ctx)
    // ...
}
```

`ctx` LUÔN là tham số đầu tiên của mọi method chạm I/O (DB, HTTP, message broker) — Go idiom chuẩn, không
tuỳ chọn.
