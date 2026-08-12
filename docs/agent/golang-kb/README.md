# golang-kb — THIẾT KẾ MỚI, CHƯA QUA PORT THẬT

> **CẢNH BÁO BẮT BUỘC ĐỌC TRƯỚC KHI DÙNG**

Khác với [`../java-kb/`](../java-kb/README.md) (đúc kết từ 3 lần port harness Java thật —
`api-messaging-gen-service`, `messaging-push-service`, `report-service` — mỗi rule/pattern đã có bằng
chứng verify trên code thật), nội dung trong `golang-kb/` này là **thiết kế ban đầu** viết trong cùng
1 session dựng `harness-boundaries`, dựa trên:

1. Nguyên lý Clean Architecture/DDD generic (không riêng Go).
2. Idiom Go chuẩn cộng đồng (effective Go, `golang-standards/project-layout` — tham khảo, không phải
   chuẩn chính thức nhưng phổ biến rộng).
3. Tinh thần adaptation đã verify cho Java (không ép interface cho mọi collaborator, naming lint gate,
   outbox/inbox theo HLD target) — áp dụng lại có điều chỉnh cho idiom Go, KHÔNG áp dụng máy móc.

**Chưa có port thật nào dùng bộ rule này để implement 1 boundary Go cụ thể.** Nghĩa là:

- Chưa có bằng chứng naming-lint gate (`scripts/golang/lint-naming.py`) bắt đúng violation thật trên code
  Go thật (khác Java — 3 lần port đã verify `lint-naming.py`/`check-naming-lint.py` bắt lỗi thật, kể cả
  brownfield 166-file codebase thật của report-service).
- Chưa có bằng chứng `examples/golang-skeleton/` build pass (`go build`/`go test`) — xem
  `harness-boundaries-build-report.md` ở root cho trạng thái build thật đã/chưa chạy.
- Chưa có bằng chứng dispatch hook (`scripts/hooks/check_agent_dispatch.py`) hoạt động đúng khi
  `.claude/agents/agent-*-<go-boundary>.md` tồn tại thật — hook hiện tại đã generic (không riêng Java),
  nên về lý thuyết hoạt động, nhưng CHƯA test thật trên 1 target Go.
- Ví dụ code trong `dev-kb/library-ref.md`, `dev-kb/templates/**` là **minh hoạ pattern**, chưa compile
  thật trong bất kỳ project Go nào.

## Khi port sang 1 boundary Go thật lần đầu (BẮT BUỘC làm)

1. Đọc kỹ toàn bộ `dev-kb/`/`test-kb/` ở đây NHƯNG đối chiếu kỹ hơn — không copy mù như Java (Java có 3
   lần port thật làm bằng chứng, Go thì không).
2. Verify từng OSS lib mapping trong `library-ref.md` còn đúng thời điểm port (version, API có breaking
   change không).
3. Chạy thật `scripts/golang/lint-naming.py` trên code Go thật đầu tiên — nếu phát hiện false positive/
   negative, sửa NGAY và ghi lại learnings vào file này hoặc `docs/decisions/` của TARGET.
4. Sau khi port xong 1 lần, cân nhắc quay lại cập nhật `golang-kb/README.md` này (hoặc ghi riêng ở
   TARGET) để đánh dấu rõ "đã kiểm chứng qua port thật lần 1 — ngày X, boundary Y" — giúp lần port Go thứ
   2 có bằng chứng thật tương tự Java.
5. Áp dụng đầy đủ 9 câu hỏi challenge QA trong [`../../../PORT-GUIDE.md`](../../../PORT-GUIDE.md) §Checklist
   QA — đặc biệt câu 2 (rule có thực sự viết lại theo adaptation không) và câu 3 (naming lint gate có chạy
   được thật, bắt lỗi thật không).

## Cấu trúc

Song song với `java-kb/`:

```text
golang-kb/
  README.md                          (file này)
  dev-kb/
    architecture-patterns.md         Clean Architecture theo package layout Go idiomatic
    coding-rules.md                  Convert tinh thần HEX-1..17 sang Go idiom
    entity-rules.md                  Ràng buộc generate struct/model từ data-contract
    library-ref.md                   OSS lib mapping (HTTP framework, ORM, validation, message broker, config, logging)
    naming-rules.md                  Naming dictionary + banned-term lint gate (Go idiom, KHÔNG copy máy móc banned-list Java)
    templates/
      project_structure.md
      domain_layer.md
      usecase_layer.md
      adapter_layer.md
      handler.md
      messaging_kit.md
  test-kb/
    test-rules.md
    test-naming.md
    templates/
      unit-domain.md
      unit-usecase.md
      integration.md
      contract.md
```
