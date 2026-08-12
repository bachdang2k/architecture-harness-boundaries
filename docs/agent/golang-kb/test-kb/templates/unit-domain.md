# Template — Unit Test, Domain Layer (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
package domain_test

import (
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	"{{module}}/internal/domain"
)

func TestOrder_MarkConfirmed(t *testing.T) {
	tests := []struct {
		name       string
		giveStatus domain.OrderStatus
		wantErr    bool
	}{
		{name: "TC-FEAT-EXAMPLE-001-001: confirms from pending", giveStatus: domain.StatusPending, wantErr: false},
		{name: "TC-FEAT-EXAMPLE-001-101: rejects double confirmation", giveStatus: domain.StatusConfirmed, wantErr: true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			order := domain.NewOrderWithStatus("order-1", tt.giveStatus)

			err := order.MarkConfirmed()

			if tt.wantErr {
				require.Error(t, err)
				assert.ErrorIs(t, err, domain.ErrInvalidTransition)
				return
			}
			require.NoError(t, err)
			assert.Equal(t, domain.StatusConfirmed, order.Status())
		})
	}
}
```

**Đặc điểm layer `unit-domain`**: test trực tiếp struct + method, KHÔNG cần fake/mock nào (domain thuần,
không có dependency ngoài). Package `domain_test` (black-box) nếu domain đã export đủ constructor/getter
cần thiết cho test; dùng `package domain` (white-box) nếu cần test method unexported.
