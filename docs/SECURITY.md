# Security Harness

Security-sensitive behavior cần explicit và được check bằng cơ chế tự động khi thực tế — bất kể stack.

## Rules (chung mọi stack, OWASP-style)

- Không commit secrets, credentials, private keys, tokens, hoặc local environment files
  (`.env*`, `application-local.yml`, v.v.).
- Validate mọi external input tại boundaries (request body, event payload, query param) — dùng
  validation library chuẩn của stack (xem `docs/agent/{{STACK}}-kb/dev-kb/library-ref.md`), không tự viết
  parser thủ công cho input untrusted.
- Apply authorization trước khi execute state-changing use case/handler.
- Tránh log secrets, tokens, passwords, hoặc sensitive personal data (PII) — mask/redact trước khi log.
- Ưu tiên allow-lists cho enum-like values do external input cung cấp; reject giá trị lạ thay vì cố parse.
- Injection prevention: dùng parameterized query/ORM binding (không string-concat SQL); dùng templating
  engine auto-escape cho output nếu boundary có render HTML (Next.js — JSX tự escape by default, tránh
  `dangerouslySetInnerHTML` với input chưa sanitize).
- Dependency: không tự thêm library chưa được duyệt vào `library-ref.md`; nếu cần lib mới, escalate.

## Stack-specific security notes

Không lặp lại rule chi tiết ở đây. Rule cụ thể theo ngôn ngữ (ví dụ: Spring Security filter chain cho
Java, `context.Context` cancellation cho Go, Server Action CSRF cho Next.js) nằm trong
`docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.
