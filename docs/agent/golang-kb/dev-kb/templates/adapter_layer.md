# Template — Adapter Layer (Go, outbound)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
package repository

import (
	"context"
	"database/sql"
	"errors"
	"fmt"

	"github.com/jackc/pgx/v5/pgxpool"

	"{{module}}/internal/domain"
)

// {{entity}}Row là persistence-specific struct — TÁCH RIÊNG khỏi domain.{{Aggregate}}
// (domain struct KHÔNG có db tag — xem architecture-patterns.md §Persistence convention).
type {{entity}}Row struct {
	ID        string `db:"id"`
	Status    string `db:"status"`
	CreatedAt time.Time `db:"created_at"`
}

func (r {{entity}}Row) toDomain() *domain.{{Aggregate}} {
	// convert row → domain aggregate (dùng constructor/factory nếu domain expose,
	// hoặc reflection-free field-by-field nếu domain không expose setter)
	return nil // TODO: implement theo domain aggregate thật
}

// Postgres{{Aggregate}}Repository implement domain.{{Aggregate}}Repository (Port).
type Postgres{{Aggregate}}Repository struct {
	pool *pgxpool.Pool
}

func NewPostgres{{Aggregate}}Repository(pool *pgxpool.Pool) *Postgres{{Aggregate}}Repository {
	return &Postgres{{Aggregate}}Repository{pool: pool}
}

func (r *Postgres{{Aggregate}}Repository) FindByID(ctx context.Context, id string) (*domain.{{Aggregate}}, error) {
	var row {{entity}}Row
	err := r.pool.QueryRow(ctx, `SELECT id, status, created_at FROM {{table}} WHERE id = $1`, id).
		Scan(&row.ID, &row.Status, &row.CreatedAt)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, domain.Err{{Aggregate}}NotFound
	}
	if err != nil {
		return nil, fmt.Errorf("query {{table}}: %w", err)
	}
	return row.toDomain(), nil
}

func (r *Postgres{{Aggregate}}Repository) Save(ctx context.Context, entity *domain.{{Aggregate}}) error {
	// INSERT ... ON CONFLICT DO UPDATE, hoặc CAS UPDATE nếu state machine forward-only (G34)
	return nil // TODO
}
```

**Nguyên tắc**:
- Adapter implement đúng interface domain đã định nghĩa (Port) — KHÔNG thêm method thừa vào interface
  chỉ vì adapter tiện làm.
- Mọi lỗi driver-specific (constraint violation, connection error) WRAP thành domain error hoặc generic
  error trước khi trả lên use case layer — use case KHÔNG nên biết `pgx`/driver cụ thể nào đang chạy bên
  dưới.
