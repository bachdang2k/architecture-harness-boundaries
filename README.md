# harness-boundaries

Sample đa-stack, dùng làm **SOURCE chuẩn** để port kiến trúc Java/Golang/Next.js coding-agent harness
sang boundary thật khác. Đây KHÔNG phải một boundary có business code — mọi nội dung `{{BOUNDARY_NAME}}`,
`{{BASE_PACKAGE}}`, `{{FEAT_PREFIX}}`, `{{STACK}}` là placeholder, điền khi port.

## Vì sao repo này tồn tại

Sau 3 lần port thật kiến trúc harness Java từ `tuf-rating-service` sang 3 boundary
(`api-messaging-gen-service`, `messaging-push-service`, `report-service`), mỗi lần port phải lặp lại việc
lọc business content + viết lại dev-kb/test-kb + tự chế lint gate từ đầu. `harness-boundaries` tổng hợp
có chọn lọc kết quả 3 lần port đó (phần Java, đã kiểm chứng qua port thật) + thiết kế mới cho Golang và
Next.js (chưa qua port thật — xem cảnh báo bên dưới).

## Đa-stack

| Stack | Trạng thái | Ghi chú |
|---|---|---|
| Java (Spring Boot, Hexagonal) | **Đã kiểm chứng qua 3 lần port thật** | Xem `docs/agent/java-kb/README.md` |
| Golang (Clean Architecture) | **Thiết kế mới, CHƯA qua port thật** | Xem `docs/agent/golang-kb/README.md` — cần kiểm chứng ở lần port đầu tiên |
| Next.js (App Router) | **Thiết kế mới, CHƯA qua port thật** | Xem `docs/agent/nextjs-kb/README.md` — cần kiểm chứng ở lần port đầu tiên |

## Cách dùng repo này

1. **Muốn port harness sang một boundary thật khác?** Dùng [PORT-GUIDE.md](PORT-GUIDE.md) — đây là prompt
   tự chứa, dán thẳng vào session Claude Code/Codex khác mở tại TARGET repo.
2. **Muốn hiểu cấu trúc harness generic?** Đọc [AGENTS.md](AGENTS.md) (navigation map) rồi
   [ARCHITECTURE.md](ARCHITECTURE.md).
3. **Muốn xem coding rule cụ thể theo stack?** `docs/agent/{java,golang,nextjs}-kb/`.

## Agent Harness

Bắt đầu tại đây:

- [AGENTS.md](AGENTS.md): entry point cho AI coding agents — rules, source-of-truth map, pipeline status,
  Level 0 Stack Resolver.
- [CLAUDE.md](CLAUDE.md): entry point cho Claude Code, forward về AGENTS.md.
- [process_agent.md](process_agent.md): hướng dẫn track session progress.
- [ARCHITECTURE.md](ARCHITECTURE.md): layout chuẩn + dependency direction theo stack.
- [PORT-GUIDE.md](PORT-GUIDE.md): playbook port harness này sang TARGET boundary khác.
- `design/`: **rỗng có chủ đích** (chỉ `.gitkeep`) — sample này không có boundary spec thật. Khi port,
  TARGET đã có `design/**` riêng.
- `docs/handoffs/`, `docs/exec-plans/`: schema/template, không có lịch sử thật (sample).

## Cấu trúc `docs/agent/`

```text
docs/agent/
  conventions.md, dod.md, ecosystem-sync.md, handoff.md, workflow.md   (generic, stack-agnostic)
  java-kb/
    dev-kb/**, test-kb/**   (đúc kết từ 3 lần port thật)
  golang-kb/
    dev-kb/**, test-kb/**   (thiết kế mới)
  nextjs-kb/
    dev-kb/**, test-kb/**   (thiết kế mới)
```

## Examples (skeleton project mẫu, KHÔNG business code)

| Thư mục | Stack | Trạng thái build |
|---|---|---|
| `examples/java-skeleton/` | Gradle + Spring Boot | Chưa build trong session này — cần xin phép user (xem `harness-boundaries-build-report.md`) |
| `examples/golang-skeleton/` | Go module | Chưa build — cần xin phép user |
| `examples/nextjs-skeleton/` | Next.js App Router | Chưa build — cần xin phép user |

## Local Validation

```sh
scripts/agent-check
```

## KHÔNG làm gì trong repo này

- KHÔNG commit business logic của bất kỳ target Java nào đã port trước đó.
- KHÔNG tự ý chạy build (Java/Go/Next.js) — xin phép trước.
- KHÔNG tự ý commit/push hoặc tạo remote GitHub — chỉ khi user yêu cầu rõ.
