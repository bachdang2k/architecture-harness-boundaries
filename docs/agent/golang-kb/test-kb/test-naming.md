# Test Naming — Go

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Test function naming (BẮT BUỘC)

Pattern: `Test{{Subject}}_{{MethodOrScenario}}` — Go convention chuẩn (`go test` discover theo prefix
`Test`), khác `@DisplayName`/method name tự do của JUnit.

```go
func TestOrder_MarkConfirmed(t *testing.T)               // subject = Order, method = MarkConfirmed
func TestCreateOrderUseCase_Execute_Success(t *testing.T) // + scenario suffix khi cần phân biệt
func TestCreateOrderUseCase_Execute_DuplicateID(t *testing.T)
```

Table-driven sub-test dùng `t.Run(name, ...)` với `name` mô tả scenario bằng tiếng Việt hoặc tiếng Anh
ngắn gọn (nhất quán trong 1 file) — đây là nơi mô tả chi tiết case, KHÔNG cần nhồi hết vào tên function
`Test...`.

```go
t.Run("confirms order from pending state", func(t *testing.T) { ... })
t.Run("rejects double confirmation", func(t *testing.T) { ... })
```

## TC-ID binding (tương đương @DisplayName ↔ TC-ID của Java)

Khi test bind với TC-ID trong YAML test plan (`docs/test-cases/FEAT-<PREFIX>-*.yaml`), ghi TC-ID trong
comment ngay phía trên test function hoặc trong `t.Run` name:

```go
// TC-FEAT-EXAMPLE-001-001: confirms order from pending state (happy path)
func TestOrder_MarkConfirmed(t *testing.T) {
	t.Run("TC-FEAT-EXAMPLE-001-001: confirms from pending", func(t *testing.T) { ... })
}
```

## File naming

- Test file: `{{source_file}}_test.go` — CÙNG package, CÙNG thư mục với file test (Go bắt buộc theo
  convention `go test`).
- Package test riêng (black-box): `{{source_file}}_test.go` với `package xxx_test` (hậu tố `_test`) khi
  chỉ test qua public API.

## Layer tag (dùng trong comment hoặc build tag, KHÔNG có annotation như JUnit `@Tag`)

| Layer | Build tag / convention |
|-------|------------------------|
| unit-domain | Không cần tag — mặc định `go test ./...` chạy |
| unit-usecase | Không cần tag — mặc định `go test ./...` chạy (dùng fake, không cần external dep) |
| integration | `//go:build integration` — tách khỏi default run |
| contract | `//go:build contract` (nếu cần verify schema/contract riêng, ví dụ JSON schema event payload) |
