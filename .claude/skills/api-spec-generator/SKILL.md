---
name: api-spec-generator
description: >
  Detect-missing-contract + escalate — KHÔNG tự generate API-SPEC tự do (khác
  SOURCE). Contract là artifact ratified từ Architecture Authority
  (`design/contracts/api/*.md`), không phải thứ agent code-repo tự sinh. Chỉ
  áp dụng nếu boundary CÓ REST API công khai (xem `design/CHARTER.md`
  §NON-NEGOTIABLES); nếu boundary event-driven only → SKIP hoàn toàn, dùng
  `api-verification` cho event flow thay thế.
---

# API-SPEC Generator (detect-missing-contract, escalate)

## Vì sao KHÔNG generate tự do

SOURCE có REST API công khai nên `api-spec-generator` là gate bắt buộc trước codegen (sinh `API-SPEC-*.md`
khi thiếu). Trong ADLC này, **contract API là artifact ratified từ Architecture Authority**
(`design/contracts/api/*.md`) — code repo tự generate API-SPEC sẽ tạo ra 2 nguồn sự thật song song
(source-of-truth conflict). Skill này re-scope thành **detect-missing-contract + escalate**, KHÔNG tự sinh
nội dung contract.

## Bước 0 — Xác nhận boundary có API công khai không

Đọc `design/CHARTER.md` §Capabilities exposed / §NON-NEGOTIABLES. Nếu boundary event-driven only (không
REST inbound) → **N/A cho boundary này, SKIP_SOURCE_BUSINESS**. Dùng `api-verification` skill (đã re-scope
cho event flow) thay thế. KHÔNG chạy tiếp các bước dưới.

## Nếu boundary CÓ API công khai

1. Đọc `design/contracts/api/*.md` — đây là nguồn contract ratified duy nhất.
2. Nếu FEAT/HLD yêu cầu 1 endpoint mà `design/contracts/api/*.md` KHÔNG có contract tương ứng → **STOP**,
   ghi `missing_input_doc` vào handoff, escalate cho Architecture Authority. KHÔNG tự bịa request/response
   schema.
3. KHÔNG tạo file API-SPEC mới trong code repo — contract phải push từ nguồn spec ngoài repo
   (`learn-adlc-architect`/tương đương) trước.

## Thay thế cho luồng event-driven

- Contract nguồn cho luồng chính = `design/contracts/event/*.md` (event contract, không phải API-SPEC).
- Verify contract: dùng `api-verification` skill (xem [.claude/skills/api-verification/SKILL.md](../api-verification/SKILL.md)).
