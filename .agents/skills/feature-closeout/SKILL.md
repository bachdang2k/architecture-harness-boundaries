---
name: feature-closeout
description: Close verified features bằng cách update passes trong feature_list.json, ghi verification evidence, và archive loop docs. Dùng sau khi test-runner pass hoặc khi verification fail cần handoff.
---

# Feature Closeout

## Mục đích

Giữ `feature_list.json` là nguồn pass/fail gọn, lưu bằng chứng chi tiết trong handoff, và đóng vòng đời
tài liệu của feature: mọi rule archive/status được thực thi tại đây; `scripts/check-doc-lifecycle` (trong
agent-check) là verifier bắt khi bước nào bị skip.

## Pass path

1. Xác nhận test-runner đã pass cho feature được chọn (`pipeline_status: test_pass`).
2. Chỉ update `passes` của feature đó thành `true`.
3. Chạy `scripts/validate-feature-list feature_list.json`.
4. Ghi evidence vào active execution plan hoặc `docs/handoffs/`.
5. Update entry `[current — in progress]` trong `process_agent.local.md` khi workflow state hoặc next
   actions thay đổi.

Evidence phải có:

- pass ratio (map qua TC yaml coverage_matrix)
- TC-ID đã chạy + layer breakdown
- Outbox/inbox transition evidence nếu liên quan
- commands đã chạy
- files touched
- residual risk

## Doc-lifecycle writer (BẮT BUỘC khi feature terminal)

Chạy NGAY trong cùng đợt closeout, theo thứ tự:

1. **Archive loop docs** của feature: mọi file ở root `docs/review/`, `docs/handoffs/`,
   `docs/test-reports/`, `docs/bugfixes/` mang feature-id → move sang `completed/` subfolder (local
   ignored archive — `mv` thường, không `git mv`). Chỉ move khi downstream stage đã consume xong.
2. **Checklist review** (nếu boundary dùng `docs/review/checklist-*.yaml` cho CR/round nào đó): nếu
   verdict đầy đủ → set terminal rồi move sang `docs/review/completed/`.
3. **Verify**: chạy `scripts/check-doc-lifecycle` → phải `ok`.

> Nếu boundary chưa bootstrap CR registry / knowledge.yaml — check C2/C3/C5/C6 (registry-dependent)
> skip gracefully, không phải lỗi. Nếu tương lai thêm cơ chế đó, mở rộng bước closeout tương ứng.

## Fail path

Nếu verification fail:

1. Giữ nguyên `passes`.
2. Ghi failing TC-IDs, actual results, blockers, và next fix.
3. Không close feature, không archive loop docs (fix-agent còn cần đọc).

## Workflow close

Khi tất cả feature có `passes: true`, chạy `scripts/agent-check`, update process notes, update
`Status`/`Completed` trong active plan, và move plan đã hoàn tất sang `docs/exec-plans/completed/` bằng
`git mv` khi phù hợp.
