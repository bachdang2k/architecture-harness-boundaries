# Test Rules — Go

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Rule Index

| ID | Rule |
|----|------|
| T1 | Table-driven test là DEFAULT cho unit test — không viết N test function riêng cho N case tương tự |
| T2 | Test file `_test.go` NẰM CÙNG package với code test (Go convention — KHÔNG tách `test/` directory riêng như Java `src/test/java`) |
| T3 | Package test: `package xxx` (white-box, truy cập unexported) mặc định; `package xxx_test` (black-box) khi muốn test qua public API only — ưu tiên black-box cho package library, white-box cho internal logic phức tạp |
| T4 | Unit test domain: KHÔNG cần DB/broker thật — test trực tiếp struct method |
| T5 | Unit test usecase: dùng fake/stub cho repository/port interface (Go idiom: hand-written fake struct implement interface, KHÔNG cần mock framework nặng cho interface nhỏ) |
| T6 | `testify/assert` cho assertion không cần dừng test khi fail; `testify/require` khi fail phải dừng ngay (tránh nil pointer panic ở assertion sau) |
| T7 | Integration test dùng `testcontainers-go`, tag bằng build tag `//go:build integration` để tách khỏi `go test ./...` mặc định |
| T8 | Mọi AC (Acceptance Criteria) từ FEAT §4 PHẢI có ít nhất 1 test case trực tiếp |
| T9 | KHÔNG dùng `time.Sleep` để chờ async trong test — dùng channel/context timeout hoặc polling có deadline rõ ràng |
| T10 | Test tên method PHẢI mô tả rõ scenario + expected outcome (xem test-naming.md) |

---

## T1 Chi tiết: Table-driven test

```go
func TestOrder_MarkConfirmed(t *testing.T) {
	tests := []struct {
		name       string
		giveStatus domain.OrderStatus
		wantErr    bool
	}{
		{name: "confirms from pending", giveStatus: domain.StatusPending, wantErr: false},
		{name: "rejects from already confirmed", giveStatus: domain.StatusConfirmed, wantErr: true},
		{name: "rejects from cancelled", giveStatus: domain.StatusCancelled, wantErr: true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			order := domain.NewOrderWithStatus("order-1", tt.giveStatus)
			err := order.MarkConfirmed()
			if tt.wantErr {
				require.Error(t, err)
				return
			}
			require.NoError(t, err)
			assert.Equal(t, domain.StatusConfirmed, order.Status())
		})
	}
}
```

## T5 Chi tiết: Fake thay vì mock framework

Go idiom ưu tiên hand-written fake cho interface nhỏ (1-3 method) thay vì mock framework generate code
(`gomock`/`mockery`) — chỉ dùng mock framework khi interface lớn hoặc cần verify call sequence phức tạp.

```go
type fakeOrderRepository struct {
	orders map[string]*domain.Order
}

func newFakeOrderRepository() *fakeOrderRepository {
	return &fakeOrderRepository{orders: make(map[string]*domain.Order)}
}

func (f *fakeOrderRepository) FindByID(_ context.Context, id string) (*domain.Order, error) {
	order, ok := f.orders[id]
	if !ok {
		return nil, domain.ErrOrderNotFound
	}
	return order, nil
}

func (f *fakeOrderRepository) Save(_ context.Context, order *domain.Order) error {
	f.orders[order.ID()] = order
	return nil
}
```

## T7 Chi tiết: Integration test tách bằng build tag

```go
//go:build integration

package repository_test

func TestPostgresOrderRepository_Save(t *testing.T) {
	ctx := context.Background()
	container, pool := setupPostgresContainer(t, ctx) // testcontainers-go helper
	defer container.Terminate(ctx)

	repo := repository.NewPostgresOrderRepository(pool)
	// ... test thật với DB container
}
```

Chạy: `go test -tags=integration ./...` (tách khỏi `go test ./...` mặc định — unit test nhanh, integration
test chạy riêng ở CI stage khác hoặc khi cần).
