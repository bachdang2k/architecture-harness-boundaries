# Template — Integration Test (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
//go:build integration

package repository_test

import (
	"context"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/testcontainers/testcontainers-go/modules/postgres"

	"{{module}}/internal/adapter/repository"
)

func TestPostgresOrderRepository_SaveAndFindByID(t *testing.T) {
	ctx := context.Background()
	pgContainer, err := postgres.RunContainer(ctx,
		postgres.WithDatabase("test"),
		postgres.WithUsername("test"),
		postgres.WithPassword("test"),
	)
	require.NoError(t, err)
	defer pgContainer.Terminate(ctx)

	pool := connectPool(t, ctx, pgContainer) // helper: build pgxpool.Pool từ container connection string
	runMigrations(t, pool)                   // helper: chạy migration thật lên container

	repo := repository.NewPostgresOrderRepository(pool)
	order := domain.NewOrder("order-1")

	err = repo.Save(ctx, order)
	require.NoError(t, err)

	found, err := repo.FindByID(ctx, "order-1")
	require.NoError(t, err)
	require.Equal(t, order.ID(), found.ID())
}
```

**Đặc điểm layer `integration`**: dùng `testcontainers-go` cho DB/broker thật — verify persistence
behavior thật (constraint, transaction, query) mà fake/mock không thể verify chính xác. Build tag
`integration` tách khỏi `go test ./...` mặc định — chạy riêng: `go test -tags=integration ./...`.

**Outbox/inbox integration test**: nếu feature touch outbox/inbox, integration test PHẢI verify:
1. Outbox row insert trong CÙNG transaction với state change nghiệp vụ (rollback cả 2 nếu 1 phần lỗi).
2. Duplicate inbox insert → idempotent skip, KHÔNG lỗi 500/panic.
3. (Nếu broker container có sẵn) Publish thật lên broker test container, verify message content.
