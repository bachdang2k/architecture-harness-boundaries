# Definition of Done

## First-time codegen phase

Feature được coi là đủ để close khi:

- Functional tests/checks liên quan pass.
- Không còn compile/runtime blocker trong scope feature.
- Có coverage tối thiểu đúng theo **risk-tier của AC** ("test đủ không test full"):
  - AC gán `risk: high` (dedupe / state-machine transition / retry / outbox atomicity / concurrency /
    security-sensitive) **BẮT BUỘC** có bằng chứng pass — ≥1 case happy + ≥1 negative nếu có nhánh lỗi.
    Thiếu = không close.
  - AC gán `risk: medium` (mapping có nhánh, validation): **nên** cover; được `deferred` nhưng phải có
    justification ghi trong YAML (`status: residual` + `residual_reason`).
  - AC gán `risk: low` (getter/passthrough, boilerplate): defer tự do với justification ngắn.
  - Risk gán per-AC trong `coverage_matrix[].risk` của YAML test plan bởi `test-designer-agent`; thiếu
    field → validator default `medium`.

### Unit test (Function/Handler/Use-case test)

- Test service/application/use-case method theo từng case trong FEAT §4 Acceptance Criteria.
- Mỗi AC phải có ít nhất 1 test case trực tiếp chứng minh hành vi: happy path, edge case, và nếu là state
  machine thì phải assert đủ transition (state trước → state sau).
- Naming convention và test framework: xem `docs/agent/{{STACK}}-kb/test-kb/test-naming.md`.

### Integration test — DoD chính cho flow event-driven / cross-system end-to-end

Feature touch outbox/inbox hoặc external call **BẮT BUỘC** có tier `integration` để flip `test_pass`.
Layer này:
- Real dependency (DB/broker) test-isolated (Testcontainers hoặc tương đương theo stack).
- Verify full path: consume event/request → handler/use-case → persist → outbox enqueue → (optional)
  publish.
- Coverage scope (risk-tiered): mỗi AC cần ≥1 happy path; AC `risk: high` cần ≥1 negative/edge.
- Naming: xem `docs/agent/{{STACK}}-kb/test-kb/templates/integration.md`.

DoD acceptance:
- Integration test compile + GREEN.
- Mọi AC `risk: high` có ≥1 TC layer `integration` GREEN.
- Outbox/inbox mechanism (nếu có) test đúng thiết kế thật của TARGET (không theo sample generic).

### API/contract endpoint test

Chỉ áp dụng nếu boundary có API công khai (REST/GraphQL/RPC) theo CHARTER/HLD — xem
`docs/agent/{{STACK}}-kb/test-kb/api-integration-test-pattern.md`. Nếu boundary KHÔNG có API công khai
(event-driven only), tier này không áp dụng — ghi rõ trong CHARTER §NON-NEGOTIABLES.

## Evidence bổ sung (khi áp dụng)

- **Event/outbox/inbox state, DB state**: verify khi harness tương ứng đã có hoặc khi acceptance
  criteria/business rule yêu cầu rõ.
- **Validation, error, retry/backoff boundary**: test khi nằm trong acceptance criteria hoặc BR.
- **E2E test**: chưa thuộc scope DoD mặc định cho boundary này, trừ khi user yêu cầu rõ.
