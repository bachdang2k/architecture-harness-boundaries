# Library Reference — Go

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.** Version cụ thể
> dưới đây là ví dụ tại thời điểm viết (2026), verify lại trước khi dùng — ecosystem Go thay đổi nhanh và
> `go.mod` thật của TARGET là nguồn sự thật cuối cùng.

Đọc `design/design/HLD.md` + `design/design/integration/*.md` + `design/contracts/event/*.md` TRƯỚC khi
implement — dùng đúng cơ chế HLD đã chỉ định, KHÔNG tự áp pattern generic nếu HLD đã quyết định khác.

---

## Quick Import Reference

| What | Package | Ghi chú |
|------|---------|---------|
| HTTP router | `net/http` (stdlib, Go 1.22+ có method-aware `ServeMux`) hoặc `github.com/go-chi/chi/v5` | Ưu tiên stdlib nếu Go ≥1.22 và routing đơn giản; `chi` khi cần middleware ecosystem phong phú hơn |
| DB query (Postgres) | `github.com/jackc/pgx/v5` | Không dùng `database/sql` generic driver trừ khi cần multi-DB portability |
| DB query (generic SQL) | `github.com/jmoiron/sqlx` | Khi cần hỗ trợ nhiều DB engine hoặc team quen SQL-first |
| ORM (chỉ khi cần) | `gorm.io/gorm` | CHỈ dùng khi có lý do rõ (nhiều relation phức tạp) — mặc định ưu tiên query builder/raw SQL nhẹ hơn |
| Validation | `github.com/go-playground/validator/v10` | Struct tag-based, tương đương Jakarta Validation của Java |
| Message broker (Kafka) | `github.com/segmentio/kafka-go` hoặc `github.com/confluentinc/confluent-kafka-go` | `segmentio/kafka-go` thuần Go (không cgo), `confluent-kafka-go` binding librdkafka (hiệu năng cao hơn, cần cgo) |
| Message broker (RabbitMQ) | `github.com/rabbitmq/amqp091-go` | Successor chính thức của `streadway/amqp` (archived) |
| Config | `github.com/spf13/viper` hoặc env-only (`os.Getenv` + struct binding thủ công) | `viper` khi cần nhiều nguồn config (file+env+flag); env-only cho service đơn giản (12-factor) |
| Logging | `log/slog` (stdlib, Go 1.21+) | JSON handler cho container log pipeline — KHÔNG cần thư viện ngoài (`zerolog`/`zap`) trừ khi cần hiệu năng cực cao |
| Distributed lock/cache | `github.com/redis/go-redis/v9` | Client Redis chuẩn cộng đồng hiện tại |
| Testing (assertion) | `github.com/stretchr/testify` (`assert`/`require`) | Không bắt buộc — `testing` chuẩn cũng đủ, `testify` phổ biến để đọc dễ hơn |
| Integration test container | `github.com/testcontainers/testcontainers-go` | Tương đương Testcontainers Java |
| Migration | `github.com/golang-migrate/migrate/v4` hoặc `ariga.io/atlas` | Xác nhận công cụ thật của TARGET trước khi viết (G21) |

---

## 1. Entity audit fields — convention thủ công (Go không có annotation-based auditing)

Go không có tương đương `@EntityListeners(AuditingEntityListener.class)` built-in. Convention: set
`CreatedAt`/`UpdatedAt` tường minh trong repository adapter (hoặc dùng DB trigger/default `NOW()` +
`ON UPDATE CURRENT_TIMESTAMP` nếu engine hỗ trợ).

```go
type orderRow struct {
    ID        string    `db:"id"`
    Status    string    `db:"status"`
    CreatedAt time.Time `db:"created_at"`
    UpdatedAt time.Time `db:"updated_at"`
}

func (r *OrderRepository) Save(ctx context.Context, order *domain.Order) error {
    now := time.Now().UTC()
    _, err := r.db.ExecContext(ctx, `
        INSERT INTO orders (id, status, created_at, updated_at)
        VALUES ($1, $2, $3, $3)
        ON CONFLICT (id) DO UPDATE SET status = $2, updated_at = $3
    `, order.ID, order.Status, now)
    return err
}
```

> Field convention theo HLD/data-contract thật của TARGET — copy nguyên tên field, KHÔNG suy đoán.
> Timestamp dùng `time.Time`, lưu UTC.

---

## 2. Error / response wrapper

Nếu boundary có HTTP endpoint công khai, chuẩn hoá lỗi trả về nhất quán (tinh thần tương đương RFC 7807
`ProblemDetail` của Java, Go không có built-in — tự định nghĩa struct):

```go
type ProblemDetail struct {
    Type   string `json:"type,omitempty"`
    Title  string `json:"title"`
    Status int    `json:"status"`
    Detail string `json:"detail,omitempty"`
    Code   string `json:"code,omitempty"` // domain error code, nếu có
}

func WriteError(w http.ResponseWriter, status int, code, detail string) {
    w.Header().Set("Content-Type", "application/problem+json")
    w.WriteHeader(status)
    json.NewEncoder(w).Encode(ProblemDetail{
        Title:  http.StatusText(status),
        Status: status,
        Detail: detail,
        Code:   code,
    })
}
```

Domain error định nghĩa local trong package domain (sentinel hoặc typed), handler layer map sang HTTP
status + `ProblemDetail`.

---

## 3. External HTTP client

```go
func NewExternalServiceClient(baseURL string, timeout time.Duration) *ExternalServiceClient {
    return &ExternalServiceClient{
        httpClient: &http.Client{Timeout: timeout}, // LUÔN set timeout — http.DefaultClient KHÔNG có timeout
        baseURL:    baseURL,
    }
}

func (c *ExternalServiceClient) Send(ctx context.Context, req Request) (*Response, error) {
    body, err := json.Marshal(req)
    if err != nil {
        return nil, fmt.Errorf("marshal request: %w", err)
    }
    httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, c.baseURL+"/endpoint", bytes.NewReader(body))
    if err != nil {
        return nil, fmt.Errorf("build request: %w", err)
    }
    resp, err := c.httpClient.Do(httpReq)
    if err != nil {
        return nil, fmt.Errorf("call external service: %w", err)
    }
    defer resp.Body.Close()
    // ... decode, xử lý theo status code — KHÔNG retry 4xx (coding-rules.md G31/FORBIDDEN #11)
    return nil, nil
}
```

> Ví dụ trên minh hoạ 1 lựa chọn hợp lý cho service backend đơn giản — KHÔNG phải luật cứng toàn cục.
> TARGET tự quyết theo HLD/library-ref của mình (có thể cần retry library, circuit breaker theo yêu cầu
> thật) — KHÔNG copy máy móc.

---

## 4. Outbox / Inbox — thiết kế theo HLD thật, KHÔNG theo kit generic mặc định

> Đọc `design/design/HLD.md` + `design/design/integration/*.md` + `design/contracts/event/*.md` TRƯỚC
> khi implement.

**Outbox (fallback generic khi HLD không quy định khác)**:

```go
type OutboxEvent struct {
    EventID     string
    Status      string // PENDING | RETRYING | PUBLISHED | FAILED
    RetryCount  int
    NextRetryAt time.Time
    EventType   string
    Payload     json.RawMessage
}

func (w *OutboxWorker) Drain(ctx context.Context) error {
    events, err := w.repo.FindPendingOrRetryDue(ctx, time.Now())
    if err != nil {
        return fmt.Errorf("find pending outbox events: %w", err)
    }
    for _, event := range events {
        if err := w.publishAndMark(ctx, event); err != nil {
            // per-event error isolation — 1 lỗi không fail cả batch (G11)
            slog.ErrorContext(ctx, "publish outbox event failed", "event_id", event.EventID, "error", err)
            continue
        }
    }
    return nil
}
```

**Inbox dedupe**:

```go
func (uc *IngestUseCase) Ingest(ctx context.Context, dedupeKey string, payload Payload) error {
    return uc.txManager.WithinTx(ctx, func(ctx context.Context) error {
        if err := uc.inboxRepo.Insert(ctx, dedupeKey); err != nil {
            if isDuplicateKeyError(err) {
                slog.InfoContext(ctx, "duplicate event — idempotent skip", "dedupe_key", dedupeKey)
                return nil // idempotent no-op, KHÔNG raise error
            }
            return fmt.Errorf("insert inbox record: %w", err)
        }
        // proceed: xử lý business trong CÙNG transaction
        return nil
    })
}
```

Chi tiết implementation đầy đủ: [templates/messaging_kit.md](templates/messaging_kit.md).

---

## 5. Context propagation

```go
type ctxKey string

const correlationIDKey ctxKey = "correlation_id"

func WithCorrelationID(ctx context.Context, id string) context.Context {
    return context.WithValue(ctx, correlationIDKey, id)
}

func CorrelationID(ctx context.Context) string {
    if id, ok := ctx.Value(correlationIDKey).(string); ok {
        return id
    }
    return ""
}
```

> Tương đương R9 của Java: correlation/tenant context lấy từ envelope/middleware upstream, KHÔNG tự suy
> đoán hoặc lấy từ payload không qua context.

---

## 6. Distributed lock / cache

```go
// go-redis/v9 — SET NX EX pattern cho distributed lock đơn giản
locked, err := redisClient.SetNX(ctx, "lock:refresh:"+tenantID, "1", 30*time.Second).Result()
if err != nil {
    return fmt.Errorf("acquire lock: %w", err)
}
if !locked {
    return nil // lock held elsewhere, skip
}
defer redisClient.Del(ctx, "lock:refresh:"+tenantID)
```

---

## 7. Validation

```go
type CreateOrderRequest struct {
    CustomerID string `json:"customer_id" validate:"required"`
    Amount     int64  `json:"amount" validate:"required,gt=0"`
}

var validate = validator.New()

func (r CreateOrderRequest) Validate() error {
    return validate.Struct(r)
}
```
