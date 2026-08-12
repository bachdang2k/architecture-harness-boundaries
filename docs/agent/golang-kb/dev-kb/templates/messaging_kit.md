# Template — Messaging Kit (Outbox/Inbox, Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

> Đọc `design/design/HLD.md` + `design/design/integration/*.md` + `design/contracts/event/*.md` TRƯỚC
> khi implement — dùng đúng cơ chế HLD đã chỉ định. Nội dung dưới là **fallback generic**, chỉ dùng khi
> HLD KHÔNG quy định outbox/inbox mechanism cụ thể khác (Adaptation 3d, giữ nguyên tinh thần đã áp dụng
> cho Java).

## Outbox (publish)

```go
package outbox

import (
	"context"
	"encoding/json"
	"fmt"
	"log/slog"
	"time"
)

type Status string

const (
	StatusPending   Status = "PENDING"
	StatusRetrying  Status = "RETRYING"
	StatusPublished Status = "PUBLISHED"
	StatusFailed    Status = "FAILED"
)

type Event struct {
	EventID     string
	EventType   string
	Payload     json.RawMessage
	Status      Status
	RetryCount  int
	NextRetryAt time.Time
}

const maxRetryAttempts = 3

// Enqueue insert outbox row — PHẢI gọi trong CÙNG transaction với state change nghiệp vụ
// (coding-rules.md G4/G9 — outbox pattern mandatory).
func Enqueue(ctx context.Context, tx Tx, eventType string, payload any) error {
	body, err := json.Marshal(payload)
	if err != nil {
		return fmt.Errorf("marshal outbox payload: %w", err)
	}
	_, err = tx.ExecContext(ctx, `
		INSERT INTO outbox_event (event_id, event_type, payload, status, retry_count)
		VALUES (gen_random_uuid(), $1, $2, 'PENDING', 0)
	`, eventType, body)
	return err
}

type Worker struct {
	repo      Repository
	publisher Publisher // interface nhỏ — cần vì có thể swap broker impl, và cần test double
}

// Drain publish mọi outbox event PENDING hoặc RETRYING đã tới hạn. Chạy định kỳ (goroutine +
// time.Ticker trong main.go, hoặc external cron gọi qua CLI command).
func (w *Worker) Drain(ctx context.Context) {
	events, err := w.repo.FindPendingOrRetryDue(ctx, time.Now())
	if err != nil {
		slog.ErrorContext(ctx, "find pending outbox events failed", "error", err)
		return
	}
	for _, event := range events {
		w.publishAndMark(ctx, event) // per-event error isolation (G11) — lỗi 1 event không dừng cả batch
	}
}

func (w *Worker) publishAndMark(ctx context.Context, event Event) {
	if err := w.publisher.Publish(ctx, event.EventType, event.Payload); err != nil {
		event.RetryCount++
		if event.RetryCount >= maxRetryAttempts {
			event.Status = StatusFailed
		} else {
			event.Status = StatusRetrying
			event.NextRetryAt = time.Now().Add(backoff(event.RetryCount))
		}
		if updateErr := w.repo.Update(ctx, event); updateErr != nil {
			slog.ErrorContext(ctx, "update outbox event after publish failure failed",
				"event_id", event.EventID, "error", updateErr)
		}
		return
	}
	event.Status = StatusPublished
	if err := w.repo.Update(ctx, event); err != nil {
		slog.ErrorContext(ctx, "mark outbox event published failed", "event_id", event.EventID, "error", err)
	}
}

func backoff(attempt int) time.Duration {
	// ví dụ fixed-exponential — verify công thức thật theo BR/HLD trước khi hardcode
	return time.Duration(300*(1<<uint(attempt-1))) * time.Second
}
```

## Inbox (dedupe consume)

```go
package inbox

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
)

// Ingest xử lý 1 message inbound: insert dedupe record + business processing trong
// CÙNG transaction. Duplicate → idempotent skip (KHÔNG raise error).
func Ingest(ctx context.Context, tx Tx, dedupeKey string, process func(ctx context.Context) error) error {
	err := tx.ExecInsert(ctx, `INSERT INTO inbox_event (dedupe_key, received_at) VALUES ($1, NOW())`, dedupeKey)
	if err != nil {
		if isDuplicateKeyError(err) {
			slog.InfoContext(ctx, "duplicate event — idempotent skip", "dedupe_key", dedupeKey)
			return nil
		}
		return fmt.Errorf("insert inbox record: %w", err)
	}
	return process(ctx) // business processing TRONG CÙNG transaction với insert dedupe record
}

func isDuplicateKeyError(err error) bool {
	// driver-specific check — vd pgconn.PgError.Code == "23505" cho Postgres/pgx.
	// Implement theo driver thật của TARGET (library-ref.md), KHÔNG suy đoán.
	var pgErr interface{ SQLState() string }
	if errors.As(err, &pgErr) {
		return pgErr.SQLState() == "23505"
	}
	return false
}
```

## Ghi chú BẮT BUỘC khi port sang TARGET thật

- Bảng tên (`outbox_event`, `inbox_event`) là ví dụ generic — TARGET có thể đã quyết định tên khác trong
  data-contract, dùng đúng tên đó.
- Dedupe key field tên/kiểu theo data-contract thật, KHÔNG mặc định `dedupe_key`.
- Backoff formula, max retry attempts, dedupe TTL-hay-vĩnh-viễn: đọc BR/HLD thật, KHÔNG copy giá trị ví
  dụ trong file này.
- Broker cụ thể (Kafka/RabbitMQ/SQS/...) quyết định `Publisher`/`Tx` interface implementation thật — xem
  `library-ref.md` cho package mapping.
