# Quality Harness

Quality checks nên rẻ, repeatable, và chạy được bởi cả humans lẫn agents — bất kể stack.

## Current Baseline

- `scripts/agent-check` validate required harness files và delegate sang `scripts/{{STACK}}/` (test/lint
  theo stack thật).
- Build-system-specific checks được skip cho đến khi repo có build file thật (`build.gradle`/`pom.xml`
  cho Java, `go.mod` cho Go, `package.json` cho Next.js).
- CI chạy cùng command `scripts/agent-check`.

## Expectations (chung mọi stack)

- Behavior mới cần có tests ở level thấp nhất nhưng vẫn thực tế (unit trước, integration khi cần verify
  cross-boundary/DB/broker thật).
- Business rules được cover bằng unit tests.
- API/contract behavior được cover bằng contract, controller/handler, hoặc integration tests sau khi API
  stack tồn tại.
- Tránh files quá lớn và mixed responsibilities; split theo domain concept hoặc layer.
- Naming rule (banned-term gate) là gate BẮT BUỘC — không chỉ ghi trong doc mà agent có thể bỏ qua. Xem
  `docs/agent/{{STACK}}-kb/dev-kb/naming-rules.md` và lint script tương ứng.

## Stack-specific quality notes

Không lặp lại rule chi tiết ở đây — mọi rule cụ thể theo ngôn ngữ (coverage tool, style checker, static
analysis) nằm trong `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md` và `scripts/{{STACK}}/`.
