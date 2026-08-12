# Reliability Harness

Reliability expectations cần quan sát được qua tests, logs, metrics, và runbooks — bất kể stack.

## Baseline

- Mọi repeatable validation đi qua `scripts/agent-check`.
- Public API errors nên stable và được documented sau khi APIs tồn tại.
- State-changing operations nên idempotent khi business process cần retries (outbox pattern, dedupe theo
  unique constraint, hoặc idempotency key theo HLD thật).

## Observability Expectations (chung mọi stack)

- Log important lifecycle events với structured fields (JSON, không plain string interpolation) — dùng
  logging library chuẩn của stack (xem `docs/agent/{{STACK}}-kb/dev-kb/library-ref.md`).
- Include correlation hoặc trace identifiers khi có (`business_id`/`correlation_id`/`causation_id` hoặc
  tương đương theo event envelope của TARGET).
- Ghi đủ context để debug failures mà không expose secrets.

## Retry & backoff

Retry/backoff mechanism (nếu có) phải theo đúng cấu hình HLD thật của TARGET — không tự chọn library retry
generic nếu HLD đã quy định cơ chế cụ thể (ví dụ: manual fibonacci backoff cho legacy compat). Chi tiết:
`docs/agent/{{STACK}}-kb/dev-kb/architecture-patterns.md`.

## Stack-specific reliability notes

Không lặp lại rule chi tiết ở đây. Circuit breaker, rate-limit, cache TTL cụ thể theo stack nằm trong
`docs/agent/{{STACK}}-kb/dev-kb/library-ref.md`.
