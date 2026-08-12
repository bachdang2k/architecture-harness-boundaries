---
name: feature-list-generator
description: Sinh hoặc refresh root feature_list.json từ FEAT files trong design/product/feats/. Dùng sau khi workflow intake pass, khi feature_list.json thiếu hoặc stale, hoặc trước khi codegen cần feature execution contract.
---

# Feature List Generator

## Mục Đích

Tạo `feature_list.json` làm repo-level execution source of truth cho implementation và verification.

## Inputs

- Boundary: `{{BOUNDARY_NAME}}`
- FEAT files: `design/product/feats/FEAT-{{FEAT_PREFIX}}-*.md`
- BR files: `design/product/business-rules/BR-*.md`
- HLD/domain-model: `design/design/HLD.md`, `design/design/domain-model.md`
- Event contracts: `design/contracts/event/*.md`

## Quy Trình

1. Chạy `scripts/generate-feature-list` nếu script tồn tại (không cần PRD-ID arg — boundary này không có
   PRD layer, generate trực tiếp từ tất cả `FEAT-{{FEAT_PREFIX}}-*.md`; script tự derive prefix từ
   `design/MANIFEST.md` hoặc file thật, KHÔNG hardcode).
2. Với mỗi FEAT file: `id` = `feat_id` frontmatter (`FEAT-{{FEAT_PREFIX}}-NNN`), `title` = filename slug sau ID,
   `summary` = §1 Mục tiêu nghiệp vụ (rút gọn), `source_refs` = { feat: path, br: [business_rule_refs
   frontmatter] }.
3. Đảm bảo mỗi generated feature có `id`, `title`, `summary`, `priority` (derive từ `wave`/frontmatter
   order nếu không có field riêng), `source_refs`, `passes: false`, `pipeline_status: "pending"`,
   `test_cases_file: null` (schema v2.1 — KHÔNG emit AC/test_steps inline; AC canonical sống trong FEAT
   §4, KHÔNG duplicate vào feature_list).
4. Giữ mọi giá trị `passes` ban đầu là `false`.
5. Chạy `scripts/validate-feature-list feature_list.json`.
6. Nếu FEAT file thiếu §4 AC rõ ràng hoặc business_rule_refs dangling (BR không tồn tại), ghi nhận gap
   thay vì âm thầm bỏ.

## Output Rules

- `feature_list.json` nằm ở repo root.
- Priority derive từ `wave` (thấp hơn = ưu tiên cao hơn) nếu FEAT không khai priority riêng.
- Test cases thuộc TC yaml (`docs/test-cases/`) do test-designer sinh — KHÔNG emit vào feature_list.
- Không lưu verification evidence dài trong `feature_list.json`; đưa evidence vào handoff.
