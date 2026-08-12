---
name: bugfix
description: >
  Dùng skill này khi user báo BUG từ QC/test trên feature ĐÃ ĐÓNG (test_pass)
  — ví dụ "fix bug X", "QC báo lỗi Y". Flow nhẹ 1 session: clarify front-load
  → spec check → fix khoanh vùng → regression test bind TC-ID → bugfix note →
  commit. KHÔNG dùng cho pipeline fail states (`review_fail`/`test_fail` →
  `/fix-agent`) và KHÔNG dùng khi cần ĐỔI spec.
---

# Bugfix (bug QC trên feature đã đóng — lightweight)

## Mục đích

Fix bug do QC/test phát hiện **sau khi** feature đã `test_pass` mà KHÔNG chạy lại full pipeline.

**Phân biệt 3 đường fix**:

| Tình huống | Đường đúng |
|---|---|
| Feature đang trong pipeline, `review_fail`/`test_fail` | `/fix-agent` |
| Bug QC: code chạy SAI so với spec hiện hành | **skill này** |
| "Bug" thực ra là spec sai / cần đổi behavior/contract | Escalate cho Architecture/Business Authority (đổi spec ≠ bugfix) |

---

## Quy trình bắt buộc — 6 bước

### Bước 1 — Intake

Nhận từ user: mô tả bug + scope khởi đầu nếu user khoanh được (handler/aggregate/consumer) + evidence.

### Bước 2 — Clarify round (BẮT BUỘC, front-load)

**TRƯỚC khi grep/đọc bất kỳ code nào**, hỏi user MỌI thông tin còn thiếu trong 1 lượt: reproduce steps,
env, input cụ thể + output thực tế + output mong đợi, expected behavior căn cứ FEAT/BR nào, xuất hiện từ
khi nào.

**Goal mode**: tự trả lời tối đa bằng source-of-truth (FEAT §4/BR/HLD/domain-model + TC yaml + git log)
TRƯỚC; phần không tự trả lời được → hỏi user ngay lúc đầu.

### Bước 3 — Spec check (GATE — trước khi sửa)

Đọc đúng FEAT §4/BR/HLD/domain-model liên quan + TC yaml của feature → xác định expected behavior
canonical. Phân loại:

- **Code sai vs spec** → tiếp Bước 4.
- **Spec sai/mơ hồ đến mức phải đổi behavior** → **STOP**, báo user — cần Architecture/Business Authority
  quyết. Bugfix không được đổi spec.

### Bước 4 — Root cause + fix (trong vùng đã khoanh)

1. Đọc code bắt đầu từ scope user đưa; chỉ mở rộng khi có evidence dẫn ra ngoài.
2. Tìm root cause thật; fix production code theo
   [coding-rules](../../../docs/agent/java-kb/dev-kb/coding-rules.md) (hoặc `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`
   tương ứng stack đang dùng).
3. Đánh giá scope ảnh hưởng của fix.

### Bước 5 — Regression test (BẮT BUỘC)

1. Thêm 1–3 case `tier: regression` vào TC yaml của feature liên quan.
2. Viết test bind `@DisplayName ↔ TC-ID` (hoặc equivalent binding theo stack) — test phải FAIL trước fix,
   PASS sau fix.
3. Chạy test suite liên quan.

> Exemption boundary: skill này chạy main-session — được sửa cả production code + test code trong 1 mạch.

### Bước 6 — Bugfix note + closeout

1. Ghi `docs/bugfixes/bugfix-YYYYMMDD-<slug>.md`: bug, root cause, fix, TC-ID regression, scope ảnh
   hưởng, evidence test. KHÔNG đặt FEAT-id trong filename.
2. Spec sync (chỉ khi cần): fix làm rõ chỗ spec mơ hồ → note trong file (KHÔNG tự sửa canonical HLD/FEAT
   — đó thuộc nguồn spec ngoài repo, chỉ Architecture/Business Authority sửa).
3. Verify xong → archive note sang `docs/bugfixes/completed/` cùng đợt.
4. Commit `fix({{BOUNDARY_NAME}}): <bug>` — message ghi TC-ID regression. KHÔNG đụng `feature_list.json`.

---

## Anti-patterns

- ❌ Grep cả codebase trước khi hỏi user.
- ❌ Fix mà không có regression test bind TC-ID.
- ❌ "Tiện tay" đổi behavior/spec trong lúc fix.
- ❌ Reset pipeline_status của feature.
- ❌ Đặt FEAT-id vào filename bugfix note.

## Tham khảo

- Pipeline fix: [fix-agent](../fix-agent/SKILL.md)
- Test rules: `docs/agent/{{STACK}}-kb/test-kb/`
