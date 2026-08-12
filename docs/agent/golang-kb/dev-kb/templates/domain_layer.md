# Template — Domain Layer (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
package domain

import (
	"errors"
	"time"
)

// {{Aggregate}} represents {{mô tả ngắn business concept — copy từ HLD/domain-model.md}}.
type {{Aggregate}} struct {
	id        string
	status    {{Aggregate}}Status
	createdAt time.Time
	// ... fields khác theo design/design/data/*.md — COPY tên field, không tự đặt (entity-rules.md)
}

type {{Aggregate}}Status string

const (
	StatusPending   {{Aggregate}}Status = "PENDING"
	StatusConfirmed {{Aggregate}}Status = "CONFIRMED"
	// ... theo domain-model.md state machine thật
)

var (
	ErrInvalidTransition = errors.New("invalid state transition")
	Err{{Aggregate}}NotFound = errors.New("{{aggregate}} not found")
)

// New{{Aggregate}} tạo {{aggregate}} mới ở trạng thái khởi tạo.
func New{{Aggregate}}(id string) *{{Aggregate}} {
	return &{{Aggregate}}{
		id:        id,
		status:    StatusPending,
		createdAt: time.Now().UTC(),
	}
}

// MarkConfirmed chuyển {{aggregate}} sang CONFIRMED.
// Guard: chỉ hợp lệ từ PENDING (forward-only nếu BR yêu cầu — xem coding-rules.md G34).
func (a *{{Aggregate}}) MarkConfirmed() error {
	if a.status != StatusPending {
		return fmt.Errorf("%w: expected PENDING, got %s", ErrInvalidTransition, a.status)
	}
	a.status = StatusConfirmed
	return nil
}

func (a *{{Aggregate}}) ID() string               { return a.id }
func (a *{{Aggregate}}) Status() {{Aggregate}}Status { return a.status }
```

**Nguyên tắc (giữ tinh thần HEX-1/HEX-3/HEX-11 của Java)**:
- KHÔNG import bất kỳ package nào ngoài stdlib + package domain khác trong cùng module.
- Field unexported (lowercase) mặc định — chỉ export field khi thật sự cần truy cập ngoài package (ưu
  tiên getter method hơn export field trực tiếp để giữ khả năng thêm validation sau).
- Method tên theo business action (`MarkConfirmed`, không phải `SetStatus`).
- Guard/invariant nằm TRONG method domain, không nằm ở usecase layer.
