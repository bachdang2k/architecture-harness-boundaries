# GLOBAL RULES — Go (Clean Architecture)

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Rule Index (Quick Reference)

| ID | Rule | Category |
|----|------|----------|
| G1 | Constructor function injection ONLY (`NewXxx(deps...) *Xxx`), KHÔNG global singleton/package-level mutable state cho dependency | Coding |
| G2 | Mọi query/lệnh cross-tenant PHẢI filter theo tenant/business scope key (theo data-contract, KHÔNG mặc định multi-tenant nếu HLD không nói vậy) | Data |
| G3 | Dùng `time.Time` cho MỌI timestamp (audit + business), lưu UTC, convert timezone chỉ ở tầng presentation | Data |
| G4 | Transaction boundary rõ ràng — `usecase` mở transaction (qua interface `TxManager` hoặc tương đương), domain KHÔNG tự mở transaction | Data |
| G5 | Outbox pattern cho publish, Inbox unique-constraint cho dedupe (nếu event-driven) | Event |
| G6 | Error response: dùng structured error type nhất quán (RFC 7807-style nếu có HTTP endpoint), KHÔNG trả plain string error ra ngoài boundary | API |
| G7 | Godoc comment cho mọi exported type/function/method — Go convention, khác Swagger annotation của Java | API |
| G8 | COPY tên field từ HLD/data-contract, không tự đặt tên mới (Go: field JSON tag khớp contract, tên field Go theo Go convention PascalCase) | Entity |
| G9 | Correlation/tenant context lấy từ `context.Context` (đã set bởi middleware/envelope upstream), KHÔNG tự suy đoán | Security |
| G10 | Generate COMPLETE event publish code cho TẤT CẢ events trong Event Catalog khi implement 1 feature động tới outbox | Event |
| G11 | Outbox drain tránh concurrency: per-event error isolation (1 event lỗi không fail cả batch), dùng `SELECT ... FOR UPDATE SKIP LOCKED` (Postgres) hoặc tương đương nếu multi-worker | Event |
| G12 | Tuân thủ Clean Architecture package layout (xem architecture-patterns.md) | Architecture |
| G13 | Struct field tag: domain struct KHÔNG có `db` tag (persistence-specific); DTO/response struct dùng `json` tag rõ ràng | Coding |
| G19 | KHÔNG insert/update trong vòng lặp khi có batch API — dùng bulk insert/`CopyFrom` (pgx) hoặc tương đương | Data |
| G20 | Tech stack: xem `library-ref.md` cho version cụ thể — KHÔNG suy đoán, verify `go.mod` thật | Config |
| G21 | Migration tool: xác nhận công cụ thật (`golang-migrate`, `atlas`, hoặc tương đương) trước khi viết migration file | Config |
| G23 | Không đoán khi thiếu source-of-truth; ghi `missing_input_doc`/`doc_drift` và report blocker | Input |
| G24 | Go discipline: `go vet` + `staticcheck` clean, KHÔNG dùng `panic` cho expected error path, KHÔNG ignore error (`_ = err` chỉ khi thật sự an toàn và có comment giải thích tại sao) | Coding |
| G25 | Error wrapping: dùng `fmt.Errorf("...: %w", err)` giữ error chain, KHÔNG dùng string concat làm mất `errors.Is`/`errors.As` khả dụng | Error |
| G26 | Security: không log secret/token/credential/PII; secret injected qua env var hoặc secret manager, KHÔNG hardcode default | Security |
| G27 | Struct field ID type theo data-contract thật (string UUID/ULID hoặc int64 auto-increment tuỳ entity — KHÔNG mặc định đồng nhất 1 kiểu cho mọi entity) | Entity |
| G28 | Read-only query KHÔNG mở transaction viết; write operation PHẢI trong transaction rõ ràng | Data |
| G29 | Inbox idempotency bằng unique constraint trên dedupe key; duplicate insert → catch constraint-violation error → ACK + skip (idempotent no-op) | Event |
| G31 | External call dùng `net/http` client chuẩn hoặc thin wrapper — KHÔNG thêm retry/circuit-breaker library nặng ký trừ khi HLD yêu cầu; retry manual có giới hạn, KHÔNG retry lỗi 4xx | Integration |
| G32 | Testing: table-driven test là default; unit test KHÔNG cần container thật (dùng interface + fake/stub); integration test dùng `testcontainers-go` khi cần DB/broker thật | Testing |
| G34 | State machine transition dùng compare-and-swap ở tầng persistence (`UPDATE ... WHERE status = $expected`) nếu concurrent write khả dĩ — CẤM backward regression nếu BR quy định forward-only | Data |

---

## MUST DO (BẮT BUỘC)

| # | Rule |
|---|------|
| 1 | COPY tên field từ HLD/data-contract, không tự đặt tên mới |
| 2 | Outbox drain per-event error isolation — 1 lỗi không fail cả batch |
| 3 | Correlation/tenant context lấy từ `context.Context`, không tự suy đoán |
| 4 | Generate COMPLETE event publish code cho TẤT CẢ events trong Event Catalog liên quan |
| 5 | Constructor function injection (`NewXxx`), KHÔNG global mutable dependency |
| 6 | Query/lệnh filter đúng theo tenant/business scope key theo data-contract |
| 7 | `time.Time` cho MỌI timestamp, lưu UTC |
| 8 | Transaction rõ ràng cho write operation qua interface `TxManager` (hoặc tương đương theo library-ref.md) |
| 9 | Outbox pattern cho publish, Inbox unique-constraint cho dedupe (nếu event-driven) |
| 10 | Nếu có HTTP endpoint, dùng structured error response nhất quán (xem library-ref.md §2) |
| 11 | Godoc comment cho exported type/function/method khi có HTTP endpoint hoặc package public |
| 12 | Domain struct field export (PascalCase) khi cần truy cập ngoài package, unexported khi chỉ dùng nội bộ |
| 13 | KHÔNG insert/update trong vòng lặp khi có batch API tương đương — dùng bulk operation |
| 14 | Tech stack: verify version thật qua `go.mod`, KHÔNG suy đoán |
| 15 | Migration: xác nhận công cụ thật trước khi viết (G21) |
| 16 | Khi thiếu source-of-truth bắt buộc, KHÔNG tự đoán — ghi `missing_input_doc`/`doc_drift`, report blocker |
| 17 | Request struct validate bằng `go-playground/validator` tag hoặc validate method tường minh (xem library-ref.md) |
| 18 | Read-only query KHÔNG mở transaction viết |
| 19 | Domain struct dùng ID-based so sánh khi cần equality (Go không auto-generate equals — viết method `Equals` tường minh nếu cần) |
| 20 | JSON payload field dùng `json.RawMessage` hoặc struct riêng đã định nghĩa rõ, KHÔNG dùng `map[string]interface{}` cho payload có schema đã biết |
| 21 | External call auth theo config (KHÔNG hardcode default), propagate correlation ID khi context có sẵn |
| 22 | Integration test với DB/broker-specific behavior dùng `testcontainers-go`, KHÔNG mock hoàn toàn nếu cần verify behavior thật |

---

## FORBIDDEN (CẤM)

| # | Rule | Lý do |
|---|------|-------|
| 1 | KHÔNG tạo ERD riêng trong code repo | Đã có trong `design/design/domain-model.md`/`data/*.md` |
| 2 | KHÔNG dùng `map[string]interface{}` cho domain model có schema đã biết | Mất type safety, dễ lỗi runtime |
| 3 | Package-level mutable global state cho dependency (DB pool, HTTP client) truyền qua biến global thay vì inject | Không testable, race condition risk |
| 4 | `panic` cho expected error path (validation fail, not-found, business rule violation) | `panic` chỉ dùng cho lỗi lập trình không thể phục hồi (invariant vi phạm nội bộ), business error trả qua `error` return |
| 5 | Generate code cho message/event flow không nằm trong scope FEAT/HLD hiện tại | Chỉ implement yêu cầu |
| 6 | `fmt.Println`/`log.Println` cho application log | Dùng `log/slog` structured logging (xem library-ref.md) |
| 7 | Ignore error mà không xử lý hoặc comment giải thích (`_ = someFunc()` không rõ lý do) | Che giấu lỗi thật |
| 8 | Domain struct có `db`/ORM-specific tag | Domain phải thuần, persistence struct tách riêng ở adapter layer |
| 9 | Dedupe key tự phát sinh khi không có trong payload/envelope gốc | Throw error thay vì fabricate |
| 10 | Log secret, token, API key, credential, PII nhạy cảm | Security/privacy |
| 11 | Retry lỗi 4xx hoặc business-error-in-200-body downstream | Chỉ retry lỗi tạm thời (5xx/timeout) có giới hạn |
| 12 | Fallback trả `nil, nil` (nil error nhưng cũng nil kết quả hợp lệ) | Fallback phải trả error rõ ràng hoặc zero-value có ý nghĩa |
| 13 | Interface lớn (>3-4 method) chỉ để "phòng khi cần" | Vi phạm Go idiom "small interfaces"; tách nhỏ theo nhu cầu consumer thật |
| 14 | Tự thêm dependency framework nặng (ORM đầy đủ, DI container reflection-based) khi chưa có nhu cầu rõ | Giữ đơn giản theo Go idiom, xem library-ref.md trước khi thêm |

---

## Go Discipline & Error Handling

### G24/G25 Chi tiết: Error handling idiom

- Return `error` là cách chuẩn Go xử lý expected failure — KHÔNG dùng exception-based control flow
  (Go không có exception).
- Wrap error giữ context: `fmt.Errorf("create order: %w", err)` — giữ khả năng `errors.Is`/`errors.As`
  ở caller.
- Sentinel error cho case cụ thể cần so sánh: `var ErrOrderNotFound = errors.New("order not found")`.
- Typed error khi cần mang thêm data: `type ValidationError struct { Field string; Reason string }`.
- KHÔNG log VÀ return error cùng lúc ở cùng 1 layer (double-logging) — log ở nơi XỬ LÝ cuối cùng (thường
  là handler/inbound adapter), layer dưới chỉ wrap và trả lên.

### G24 Chi tiết: Comment policy

Cùng tinh thần Java — chỉ viết comment khi giải thích điều KHÔNG đọc được từ code (constraint ẩn, lý do
quyết định, WHY không phải WHAT). Exported symbol PHẢI có Godoc comment (bắt đầu bằng tên symbol, theo
convention `golint`/`staticcheck`), nhưng đây là API documentation, KHÔNG phải nơi giải thích logic nội bộ.

---

## Security & Tenant Isolation

### G26 Chi tiết

- Tenant/correlation ID lấy từ `context.Context`, KHÔNG tự suy đoán từ input không tin cậy.
- Secret (API key, DB credential) inject qua env var hoặc secret manager — KHÔNG hardcode default,
  fail-fast khi thiếu ở startup (`log.Fatal` hoặc tương đương trong `main.go`, không phải panic runtime
  giữa request).

---

## Persistence & Transaction

### G28 Chi tiết

- Write operation mở transaction rõ ràng qua interface (vd `TxManager.WithinTx(ctx, func(ctx) error)`),
  KHÔNG để driver-specific transaction API rò rỉ vào usecase layer.
- Read-only query dùng connection/query thường, KHÔNG mở transaction viết không cần thiết.
- Outbox insert PHẢI trong CÙNG transaction với state change nghiệp vụ (giữ nguyên tinh thần Java R28).

### G34 Chi tiết: State machine

- Nếu BR/HLD quy định forward-only state machine, dùng compare-and-swap ở tầng SQL
  (`UPDATE orders SET status = $2 WHERE id = $1 AND status = $3`, check rows-affected = 1) — tương đương
  CAS atomic UPDATE của Java R34.

---

## Event, Integration & Testing

### G29 Chi tiết: Inbox idempotency

- Insert dedupe-key row + business processing trong CÙNG transaction.
- Duplicate → catch unique-constraint-violation error (driver-specific, vd `pgconn.PgError` code `23505`
  cho Postgres) → ACK + skip idempotent no-op.

### G31 Chi tiết: External calls

- `net/http.Client` với timeout rõ ràng (KHÔNG dùng `http.DefaultClient` không timeout) là default.
- KHÔNG thêm circuit-breaker/retry library (`sony/gobreaker`, `avast/retry-go`) trừ khi HLD yêu cầu rõ —
  ví dụ này minh hoạ 1 lựa chọn hợp lý cho wave đầu, KHÔNG phải luật cứng toàn cục; TARGET tự quyết theo
  HLD thật.
- Retry (nếu cần) chỉ với lỗi 5xx/timeout, có giới hạn số lần, backoff rõ ràng.

### G32 Chi tiết: Testing

- Table-driven test là mặc định cho unit test (Go idiom chuẩn — xem test-kb/test-rules.md).
- Unit test KHÔNG cần DB/broker thật — dùng interface (Port) + fake/stub implementation.
- Integration test dùng `testcontainers-go` khi cần verify behavior DB/broker-specific thật.

---

## Rule Priority

Khi có xung đột giữa các rule:

1. **Architecture rules** (highest) — domain purity (không import driver/framework), dependency direction
2. **Data integrity rules** (transaction, HLD/data-contract compliance, state machine CAS)
3. **Consistency rules** (event structure, multi-record event publish)
4. **Error handling rules** (wrap, không panic cho expected error)
5. **Coding rules** (patterns, conventions)
6. **Style rules** (naming, gofmt — với lint gate thật, xem `naming-rules.md`)
