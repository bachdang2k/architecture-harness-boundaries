# nextjs-kb — THIẾT KẾ MỚI, CHƯA QUA PORT THẬT

> **CẢNH BÁO BẮT BUỘC ĐỌC TRƯỚC KHI DÙNG**

Khác với [`../java-kb/`](../java-kb/README.md) (đúc kết từ 3 lần port harness Java thật — mỗi rule/pattern
đã có bằng chứng verify trên code thật), nội dung trong `nextjs-kb/` này là **thiết kế ban đầu** viết
trong cùng 1 session dựng `harness-boundaries`, dựa trên:

1. Nguyên lý Clean Architecture/DDD-lite generic, áp dụng có chọn lọc cho frontend (không ép mọi component
   qua domain layer như backend — chỉ tách khi có business logic đủ phức tạp).
2. App Router convention chính thức của Next.js (Server/Client Component, Server Actions, Route Handlers).
3. Tinh thần adaptation đã verify cho Java (không ép interface cho mọi collaborator, naming lint gate,
   contract-first thay vì tự generate spec) — áp dụng lại có điều chỉnh cho frontend, KHÔNG áp dụng máy
   móc (backend hexagonal port/adapter KHÔNG map 1:1 sang frontend).

**Chưa có port thật nào dùng bộ rule này để implement 1 boundary Next.js cụ thể.** Nghĩa là:

- Chưa có bằng chứng naming-lint gate (`scripts/nextjs/lint-naming.py`) bắt đúng violation thật trên code
  TypeScript/React thật.
- Chưa có bằng chứng `examples/nextjs-skeleton/` build pass (`pnpm build`/`next lint`) — xem
  `harness-boundaries-build-report.md` ở root cho trạng thái build thật đã/chưa chạy.
- Ranh giới Server/Client Component + Server Actions trong `dev-kb/coding-rules.md` là thiết kế theo tài
  liệu chính thức Next.js, chưa verify qua review thật trên codebase lớn.
- Ví dụ code trong `dev-kb/library-ref.md`, `dev-kb/templates/**` chưa compile/lint thật trong bất kỳ
  project Next.js nào.

## Khi port sang 1 boundary Next.js thật lần đầu (BẮT BUỘC làm)

1. Đọc kỹ toàn bộ `dev-kb/`/`test-kb/` ở đây NHƯNG đối chiếu kỹ hơn — không copy mù như Java.
2. Verify OSS lib mapping trong `library-ref.md` còn đúng thời điểm port (Next.js/React ecosystem thay
   đổi nhanh — App Router conventions đã qua vài lần điều chỉnh giữa các major version).
3. Chạy thật `scripts/nextjs/lint-naming.py` trên code TypeScript/React thật đầu tiên — sửa false
   positive/negative ngay và ghi lại learnings.
4. Sau khi port xong 1 lần, cập nhật file này (hoặc ghi ở TARGET) đánh dấu "đã kiểm chứng qua port thật
   lần 1 — ngày X, boundary Y".
5. Áp dụng đầy đủ 9 câu hỏi challenge QA trong [`../../../PORT-GUIDE.md`](../../../PORT-GUIDE.md)
   §Checklist QA.

## Cấu trúc

Song song với `java-kb/`:

```text
nextjs-kb/
  README.md                          (file này)
  dev-kb/
    architecture-patterns.md         App Router + feature-based/DDD-lite
    coding-rules.md                  Server/Client Component boundary, Server Actions
    entity-rules.md                  Ràng buộc generate type/schema từ data-contract
    library-ref.md                   OSS lib mapping (form, data-fetching, styling, testing)
    naming-rules.md                  Naming dictionary + banned-term lint gate (React/Next idiom)
    templates/
      project_structure.md
      domain_layer.md
      feature_module.md
      server_action.md
      route_handler.md
  test-kb/
    test-rules.md
    test-naming.md
    templates/
      unit-domain.md
      component.md
      integration.md
      e2e.md
```
