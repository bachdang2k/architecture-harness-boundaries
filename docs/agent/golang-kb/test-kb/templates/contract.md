# Template — Contract Test (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```go
//go:build contract

package messaging_test

import (
	"encoding/json"
	"os"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/xeipuuv/gojsonschema"
)

// TestOrderCreatedEvent_MatchesContract verify payload struct Go serialize đúng theo
// JSON schema trong design/contracts/event/*.md — KHÔNG chỉ test compile được, mà test
// đúng field/type/required theo contract đã ratify.
func TestOrderCreatedEvent_MatchesContract(t *testing.T) {
	event := OrderCreatedPayload{
		OrderID:    "order-1",
		CustomerID: "cust-1",
		OccurredAt: time.Now().UTC(),
	}
	body, err := json.Marshal(event)
	require.NoError(t, err)

	schemaLoader := gojsonschema.NewReferenceLoader("file://../../design/contracts/event/order-created.schema.json")
	docLoader := gojsonschema.NewBytesLoader(body)

	result, err := gojsonschema.Validate(schemaLoader, docLoader)
	require.NoError(t, err)
	require.True(t, result.Valid(), "schema violations: %v", result.Errors())
}
```

**Đặc điểm layer `contract`**: verify event/API payload Go struct khớp JSON schema/contract đã ratify
trong `design/contracts/**` — bắt regression khi field bị đổi tên/kiểu vô tình mà không cập nhật contract
tương ứng. Chỉ cần khi TARGET có contract file dạng JSON Schema hoặc tương đương máy-đọc-được; nếu
contract chỉ là Markdown mô tả (không có schema file), layer này có thể downgrade thành assertion thủ
công field-by-field thay vì `gojsonschema`.
