# Test Naming — TC-ID ↔ @DisplayName binding

Owner: `agent-testauthor-{{BOUNDARY_NAME}}`.

## Nguyên tắc cốt lõi (T1)

Mỗi JUnit test method bind tới **đúng 1 TC-ID** trong YAML test case file qua `@DisplayName`. Đây là
cách `scripts/java/check-test-coverage.sh` map test ↔ test plan ↔ acceptance criteria.

### Format `@DisplayName`

```java
@Test
@DisplayName("TC-FEAT-{{FEAT_PREFIX}}-001-U01 — Dispatch tin nhắn thành công qua kênh external")
void dispatchesMessageSuccessfully() { ... }
```

- **Bắt buộc** mở đầu bằng TC-ID đúng pattern, theo sau ` — ` (em-dash + space) + mô tả tiếng Việt ngắn.
- TC-ID phải **tồn tại** trong YAML (`cases[].id` / `negative_cases[].id`).
- Mô tả: Vietnamese-primary + English-technical (giữ code identifier, HTTP, enum nguyên).

### Dual-mapping (1 method ↔ nhiều TC-ID)

```java
@DisplayName("TC-FEAT-{{FEAT_PREFIX}}-001-006 + TC-FEAT-{{FEAT_PREFIX}}-001-202 — Skip khi dedupe key đã tồn tại (idempotent)")
```

Validator extract **mọi** token `TC-*` trong `@DisplayName` → cả 2 TC-ID được coi là bound.

## Method name (T10)

- **camelCase**, mô tả behavior — KHÔNG nhồi TC-ID vào tên method.
- `void` package-private — KHÔNG `private`/`static`/`public`.

## TC-ID pattern (boundary: `{{BOUNDARY_NAME}}`, prefix `{{FEAT_PREFIX}}`)

| Loại | Pattern | Ví dụ | Traceability |
|---|---|---|---|
| Feature case | `TC-FEAT-{{FEAT_PREFIX}}-NNN-MMM` | `TC-FEAT-{{FEAT_PREFIX}}-001-U01` | `coverage_matrix` → AC (FEAT-{{FEAT_PREFIX}}-NNN) |
| Scope case | `TC-SCOPE-{{FEAT_PREFIX}}-<NAME>-NNN` | `TC-SCOPE-{{FEAT_PREFIX}}-DISPATCH-001` | `coverage_matrix` → AC |
| BR / unit-domain case | `TC-RULE-{{FEAT_PREFIX}}-NNN` | `TC-RULE-{{FEAT_PREFIX}}-001` | `br_matrix` → `BR-<slug>-001` |
| Contract case | `TC-CONTRACT-{{FEAT_PREFIX}}-NNN` | `TC-CONTRACT-{{FEAT_PREFIX}}-001` | `contract_matrix` → event contract |

> **TC-RULE / TC-CONTRACT:** namespace traceability RIÊNG. `TC-RULE-*` bind Business Rule canonical
> trong `design/product/business-rules/BR-*.md` qua `br_matrix`; `TC-CONTRACT-*` bind event contract
> (`design/contracts/event/*.md`) qua `contract_matrix`. KHÔNG bind 2 loại này vào AC `coverage_matrix`.

## Class naming

- unit-service: `<Handler>Test` (vd `DispatchOutboundMessageHandlerTest`).
- unit-domain: `<Aggregate>Test` (vd `OrderRecordTest`).
- unit-consumer: `<Consumer>Test`.
- contract: `<EventName>ContractTest`.
- integration: `<Scope>IntegrationTest` (extends `AbstractIntegrationTest`).
- slice-controller (nếu endpoint tồn tại): `<Controller>SliceTest`.

## Liên kết

- `@DisplayName` ↔ YAML `cases[].id` + `cases[].test_method` (Class.method).
- `cases[].acceptance_step_refs` ↔ `FEAT-{{FEAT_PREFIX}}-NNN.AC-M` trong `coverage_matrix`.
- Coverage report `docs/test-reports/coverage-<ID>.md` hiển thị bound/pending/tbd theo binding này.
