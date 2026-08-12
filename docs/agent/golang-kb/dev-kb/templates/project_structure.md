# Template — Project Structure (Go)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```text
{{module-name}}/
├── go.mod
├── go.sum
├── cmd/
│   └── {{service}}/
│       └── main.go                  # entrypoint, wiring thủ công (constructor injection)
├── internal/
│   ├── domain/
│   │   ├── {{aggregate}}.go         # struct + method, business logic thuần
│   │   ├── errors.go                # sentinel/typed domain error
│   │   └── repository.go            # repository interface (Port)
│   ├── usecase/
│   │   ├── create_{{noun}}.go       # 1 file = 1 use case
│   │   └── port/                    # output port interface, chỉ khi cần (xem architecture-patterns.md)
│   ├── adapter/
│   │   ├── repository/
│   │   │   └── postgres_{{entity}}_repository.go
│   │   ├── httpclient/
│   │   │   └── {{external}}_client.go
│   │   ├── messaging/
│   │   │   ├── outbox/
│   │   │   └── inbox/
│   │   └── cache/
│   └── handler/
│       ├── http/
│       │   └── {{resource}}_handler.go
│       └── consumer/
│           └── {{event}}_consumer.go
├── pkg/                              # (optional) code dùng lại được, KHÔNG business logic
├── migrations/                       # theo tool đã xác nhận (golang-migrate/atlas)
└── scripts/                          # dev-only scripts (KHÔNG lẫn với harness scripts/ ở root)
```

**Khác Java rõ rệt**: không có thư mục `src/main/java`/`src/test/java` tách biệt — Go convention là
test file `_test.go` NẰM CÙNG package với code test (không tách cây thư mục riêng). Xem
[../../test-kb/test-rules.md](../../test-kb/test-rules.md).
