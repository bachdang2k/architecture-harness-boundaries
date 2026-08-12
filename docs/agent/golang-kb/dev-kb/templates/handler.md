# Template — Handler Layer (Go, inbound)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

## HTTP handler

```go
package http

import (
	"encoding/json"
	"net/http"

	"{{module}}/internal/usecase"
)

type {{Resource}}Handler struct {
	createUseCase *usecase.Create{{Noun}}UseCase
}

func New{{Resource}}Handler(createUseCase *usecase.Create{{Noun}}UseCase) *{{Resource}}Handler {
	return &{{Resource}}Handler{createUseCase: createUseCase}
}

// Create{{Noun}} handles POST /{{resource}}.
func (h *{{Resource}}Handler) Create{{Noun}}(w http.ResponseWriter, r *http.Request) {
	var req Create{{Noun}}Request
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteError(w, http.StatusBadRequest, "invalid_request", err.Error())
		return
	}
	if err := req.Validate(); err != nil {
		WriteError(w, http.StatusBadRequest, "validation_failed", err.Error())
		return
	}

	cmd := usecase.Create{{Noun}}Command{ /* map từ req — KHÔNG truyền request struct thẳng vào usecase */ }
	result, err := h.createUseCase.Execute(r.Context(), cmd)
	if err != nil {
		// map domain error → HTTP status theo error type/sentinel — KHÔNG generic 500 cho mọi lỗi
		WriteError(w, http.StatusInternalServerError, "internal_error", err.Error())
		return
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	json.NewEncoder(w).Encode(result)
}
```

## Message consumer handler

```go
package consumer

import (
	"context"
	"encoding/json"

	"{{module}}/internal/usecase"
)

type {{Event}}Consumer struct {
	ingestUseCase *usecase.IngestUseCase
}

// Handle nhận raw message → parse → validate kỹ thuật → map sang Command → gọi UseCase.
// KHÔNG update DB trực tiếp, KHÔNG chứa domain logic (tương đương HEX-16 Java).
func (c *{{Event}}Consumer) Handle(ctx context.Context, rawMessage []byte, dedupeKey string) error {
	var msg {{Event}}Message
	if err := json.Unmarshal(rawMessage, &msg); err != nil {
		return fmt.Errorf("unmarshal {{event}} message: %w", err)
	}

	cmd := usecase.IngestCommand{
		DedupeKey: dedupeKey, // lấy từ envelope/broker metadata, KHÔNG tự suy đoán
		Payload:   msg.Payload,
	}
	if err := c.ingestUseCase.Execute(ctx, cmd); err != nil {
		return fmt.Errorf("ingest {{event}}: %w", err)
	}
	return nil // ACK — broker-specific ack/nack logic nằm ở tầng gọi Handle, không ở đây
}
```

**Nguyên tắc (giữ tinh thần HEX-2/HEX-5/HEX-16 của Java)**:
- Handler CHỈ gọi use case, KHÔNG gọi thẳng repository/DB.
- Message DTO (`{{Event}}Message`) CHỈ tồn tại ở handler layer — KHÔNG truyền vào usecase/domain, phải map
  sang Command trước.
- Response struct (`Create{{Noun}}Request`) tách biệt Command struct của usecase — không dùng chung 1
  struct cho cả 2 tầng dù field trùng nhau, để tránh coupling HTTP schema với business input schema.
