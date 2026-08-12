---
name: dev-lite
description: >
  Dùng skill này khi user yêu cầu feature NHỎ — compose logic/dữ liệu có sẵn,
  không đụng core (ví dụ "thêm status-check retry variant nhỏ", "tính năng
  nhỏ Z dùng handler đã có"). Flow nhẹ 1 session: clarify → routing gate (lớn →
  STOP chuyển CR) → đề xuất scope → doc-first → feature entry + TC yaml mini →
  code + unit test 1 mạch → test_pass. DoD = unit test done. KHÔNG dùng khi
  ĐỔI contract/state machine hiện có.
---

# Dev Lite (feature nhỏ — 1 session, không qua 5 agent)

## Mục đích

Deliver feature nhỏ (compose cái có sẵn) trong **1 session duy nhất** thay vì full pipeline
designer→review→author→review→runner. Giữ NGUYÊN mọi contract của harness (feature entry chuẩn, TC yaml
canonical DoD, validator, doc-first) — chỉ cắt số bước/agent hop.

---

## Quy trình bắt buộc — 7 bước

### Bước 1 — Intake + clarify (front-load)

Clear yêu cầu bằng câu hỏi dồn **1 lượt ngay đầu**: ai/cái gì trigger, input/output, nguồn dữ liệu
(entity/handler nào đã có), edge case chính, NFR đặc biệt.

**Goal mode** (autonomous): đọc source-of-truth TRƯỚC (HLD/domain-model/BR/event contract) để tự trả
lời; phần không tự trả lời được → hỏi user ngay lúc đầu, 1 lượt.

### Bước 2 — Routing gate (BẮT BUỘC)

**Chạm BẤT KỲ dòng "Lớn" nào → STOP, báo user cần scope lớn hơn (CR-style change nếu boundary có quy
trình đó, hoặc handoff cho Architecture Authority nếu đổi HLD/contract):**

| | Tiêu chí |
|---|---|
| **Lớn** | ĐỔI/break event contract đang có; đụng state machine forward-only của domain model; outbox/inbox mechanism mới; module/bounded-context mới |
| **Lite (OK)** | Compose logic/handler có sẵn; field thêm từ dữ liệu đã có trong entity hiện tại; retry/backoff tuning trong phạm vi BR đã chốt |

Nghi ngờ giữa 2 mức → mặc định "Lớn" (an toàn hơn).

### Bước 3 — Đề xuất scope + flow (1 round confirm)

Trình cho user: files sẽ tạo/sửa, cách compose từ handler/aggregate có sẵn, lượng test dự kiến (3–5 unit
case), out-of-scope. Chờ user confirm 1 lần rồi chạy 1 mạch.

### Bước 4 — Doc-first (vẫn bắt buộc, bản rẻ)

- Nếu thay đổi chạm data-contract/event-contract → đó là tín hiệu "Lớn", quay lại Bước 2.
- Đặt tên theo `docs/agent/{{STACK}}-kb/dev-kb/naming-rules.md`.

### Bước 5 — Feature entry + TC yaml mini

1. Thêm entry `feature_list.json` đầy đủ schema v2.1: `summary`, `source_refs` (trỏ FEAT/BR liên quan),
   `dod`, `test_cases_file`.
2. Sinh TC yaml mini theo [_TEMPLATE-TC.yaml](../../../docs/test-cases/_TEMPLATE-TC.yaml): 3–5 case unit.
3. `scripts/validate-feature-list` phải pass.

### Bước 6 — Code + unit test (1 mạch cùng session)

1. Implement theo `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`.
2. Viết unit tests bind TC-ID (100% case trong TC yaml, dùng đúng binding convention của stack —
   `@DisplayName` cho Java, table-driven cho Go, `test.each` cho Next.js/Vitest).
3. Chạy test suite scoped tới feature — 100% GREEN.

> Exemption boundary: skill main-session, không phải pipeline agent — được viết cả production code +
> test code.

### Bước 7 — Closeout

1. Set `pipeline_status: test_pass` + `passes: true` kèm evidence.
2. `scripts/validate-feature-list` pass.
3. Commit `feat({{BOUNDARY_NAME}}): <feature>` — message ghi FEAT-id + TC yaml.

---

## Anti-patterns

- ❌ Lách routing gate → contract break không tracked = downstream consumer gãy không truy vết được.
- ❌ Bỏ TC yaml "vì nhỏ".
- ❌ Code trước, doc sau.

## Tham khảo

- Pipeline đầy đủ: [dev-agent](../dev-agent/SKILL.md)
- DoD: [docs/agent/dod.md](../../../docs/agent/dod.md)
