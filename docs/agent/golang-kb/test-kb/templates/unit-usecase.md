# Template — Unit Test, Use Case Layer (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
package usecase_test

import (
	"context"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	"{{module}}/internal/usecase"
)

func TestCreateOrderUseCase_Execute(t *testing.T) {
	t.Run("TC-FEAT-EXAMPLE-001-001: creates order successfully", func(t *testing.T) {
		repo := newFakeOrderRepository() // hand-written fake, xem test-rules.md T5
		txManager := newNoopTxManager()  // fake chạy fn trực tiếp, không transaction thật
		uc := usecase.NewCreateOrderUseCase(repo, txManager)

		result, err := uc.Execute(context.Background(), usecase.CreateOrderCommand{
			CustomerID: "cust-1",
		})

		require.NoError(t, err)
		assert.NotEmpty(t, result.ID)
		saved, err := repo.FindByID(context.Background(), result.ID)
		require.NoError(t, err)
		assert.Equal(t, "cust-1", saved.CustomerID())
	})

	t.Run("TC-FEAT-EXAMPLE-001-101: propagates repository error", func(t *testing.T) {
		repo := newFailingOrderRepository(errors.New("db unavailable"))
		txManager := newNoopTxManager()
		uc := usecase.NewCreateOrderUseCase(repo, txManager)

		_, err := uc.Execute(context.Background(), usecase.CreateOrderCommand{CustomerID: "cust-1"})

		require.Error(t, err)
	})
}
```

**Đặc điểm layer `unit-usecase`**: fake cho repository/port interface, KHÔNG cần DB/broker thật. Nếu
`TxManager` là interface thật (không noop), fake nó chạy callback trực tiếp không mở transaction thật —
mục đích unit test chỉ verify orchestration logic của use case, không verify transaction behavior thật
(đó là việc của integration test).
