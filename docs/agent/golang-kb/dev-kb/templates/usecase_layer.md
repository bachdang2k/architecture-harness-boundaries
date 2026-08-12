# Template — Use Case Layer (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
package usecase

import (
	"context"
	"fmt"

	"{{module}}/internal/domain"
)

// {{Verb}}{{Noun}}Command là input cho {{Verb}}{{Noun}}UseCase.
type {{Verb}}{{Noun}}Command struct {
	// fields theo FEAT §4 AC / data-contract — COPY tên, không tự đặt
}

// {{Verb}}{{Noun}}Result là output.
type {{Verb}}{{Noun}}Result struct {
	ID string
}

// {{Verb}}{{Noun}}UseCase implement 1 business intent duy nhất (tương đương HEX-8 Java:
// 1 Command = 1 intent, KHÔNG gom nhiều intent bằng field switch/if-else).
type {{Verb}}{{Noun}}UseCase struct {
	repo      domain.{{Aggregate}}Repository // interface — cần vì luôn cần test double cho repo
	txManager TxManager
	// KHÔNG thêm output port nếu chỉ có 1 impl thật và không cần swap/test-double riêng
	// (xem architecture-patterns.md §Adaptation)
}

func New{{Verb}}{{Noun}}UseCase(repo domain.{{Aggregate}}Repository, txManager TxManager) *{{Verb}}{{Noun}}UseCase {
	return &{{Verb}}{{Noun}}UseCase{repo: repo, txManager: txManager}
}

// Execute thực hiện {{business intent mô tả ngắn}}.
func (uc *{{Verb}}{{Noun}}UseCase) Execute(ctx context.Context, cmd {{Verb}}{{Noun}}Command) (*{{Verb}}{{Noun}}Result, error) {
	var result *{{Verb}}{{Noun}}Result
	err := uc.txManager.WithinTx(ctx, func(ctx context.Context) error {
		entity := domain.New{{Aggregate}}(cmd.ID) // hoặc load existing qua repo tuỳ use case

		if err := entity.MarkConfirmed(); err != nil { // domain method chứa guard, KHÔNG check ở đây
			return fmt.Errorf("mark confirmed: %w", err)
		}

		if err := uc.repo.Save(ctx, entity); err != nil {
			return fmt.Errorf("save {{aggregate}}: %w", err)
		}

		// outbox insert TRONG CÙNG transaction nếu use case này publish event
		// (xem templates/messaging_kit.md)

		result = &{{Verb}}{{Noun}}Result{ID: entity.ID()}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return result, nil
}
```

**Nguyên tắc**:
- Use case struct field kiểu concrete/interface tuỳ nhu cầu seam thật (xem architecture-patterns.md
  §Adaptation) — KHÔNG mặc định mọi dependency đều phải là interface.
- Transaction boundary MỞ ở use case layer (`WithinTx`), KHÔNG mở ở domain hay handler.
- `ctx` LUÔN là tham số đầu tiên của `Execute`.
- Tên use case bám business intent (`ConfirmOrderUseCase`), KHÔNG bám kỹ thuật (`OrderServiceImpl`).
