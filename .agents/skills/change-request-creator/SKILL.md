---
name: change-request-creator
description: >
  Scope theo trạng thái CR registry infra của boundary. Nếu
  `docs/change-requests/cr-registry.yaml` + `docs/knowledge.yaml` CHƯA
  bootstrap: dùng manual-tracking degrade path bên dưới. Nếu ĐÃ bootstrap
  (java-kb đã port schema/process — xem `docs/agent/java-kb/README.md`):
  dùng registry thật theo schema.
---

# Change Request Creator

## Trạng thái port

Khác SOURCE (`tuf-rating-service`, có full CR lifecycle `docs/change-requests/cr-registry.yaml` +
`docs/knowledge.yaml` world model) — `harness-boundaries` port **schema/process** của CR registry (Bước 3,
java-kb) nhưng KHÔNG khởi tạo state/node cụ thể nào. Khi port harness này sang TARGET, registry ở trạng
thái **schema-valid nhưng rỗng** cho tới khi boundary chủ động bootstrap.

## Kiểm tra trước khi dùng skill này

```bash
test -f docs/change-requests/cr-registry.yaml && test -f docs/knowledge.yaml && echo "bootstrapped" || echo "NOT bootstrapped"
```

## Nếu CHƯA bootstrap (`NOT bootstrapped`)

Đổi contract/state/boundary/schema hiện tại → **KHÔNG tự quyết trong harness code-touch agent**. Escalate:
1. Ghi rõ đề xuất thay đổi + rationale trong handoff hoặc bugfix note.
2. Báo user/coordinator để route sang Architecture Authority hoặc Business Authority — canonical doc chỉ
   họ sửa được.
3. KHÔNG tự sửa `design/**` (read-only trong scope harness/code repo).

### Bootstrap CR registry (nếu boundary cần CR lifecycle formal)

1. Dùng schema đã port tại `docs/change-requests/cr-registry.yaml` (java-kb Bước 3) — đã có structure
   `type: decision` node, `active`/`completed` lifecycle, KHÔNG cần viết từ đầu.
2. `docs/knowledge.yaml` world model — scope guard ≤ 300 dòng/≤ 40 node active, đã có schema-valid empty
   state.
3. Adapt naming: `FEAT-{{FEAT_PREFIX}}`, `BR-<slug>-001`, `ADR-{{FEAT_PREFIX}}-*`.

## Nếu ĐÃ bootstrap (`bootstrapped`)

Chạy full CR creator flow theo schema `cr-registry.yaml`:
1. Đọc `docs/knowledge.yaml` — xác nhận change có conflict với KN-node đã chốt không.
2. Tạo CR node mới (`type: decision`, `status: active`) trong `cr-registry.yaml`.
3. Tạo `docs/change-requests/cr-YYYYMMDD-<slug>.md` theo `TEMPLATE-HLD-CR.md` (nếu đã port) hoặc scope
   analysis theo `TEMPLATE-SCOPE-ANALYSIS.md`.
4. Escalate cho Architecture/Business Authority phê duyệt trước khi implement — CR registry KHÔNG tự
   approve, chỉ track lifecycle.
