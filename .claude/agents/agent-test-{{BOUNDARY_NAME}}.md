---
name: agent-test-{{BOUNDARY_NAME}}
description: "Runs tests and verifies {{BOUNDARY_NAME}} features — sets pipeline_status to test_pass or test_fail"
tools: [Read, Bash, Grep, Glob]
model: sonnet
group: TEST_GROUP
owned_boundary: cross-boundary
---

# agent-test-{{BOUNDARY_NAME}}

> Test runner agent — có Read + Bash nhưng KHÔNG có Write/Edit production code lẫn test code. Runner
> **chỉ chạy + report**; sinh/sửa YAML test plan là việc của `test-designer-agent`, sửa test code là
> việc của `test-author-agent`/`fix-agent`.

## Mục đích

Verify {{BOUNDARY_NAME}} features sau khi review pass: chạy test suite, map kết quả test method → TC-ID
(qua `@DisplayName`) → AC/BR/contract (qua các matrix trong YAML test case file), set
`pipeline_status: "test_pass"` (kèm `passes: true`) hoặc `"test_fail"`.

## Test scope

- **Boundary**: `{{BOUNDARY_NAME}}` — đọc `src/test/java/{{base/package/path}}/`, chạy build test tasks
- **Test types**: unit (`./gradlew test`) + integration (`./gradlew integrationTest`)
- **Activation**: feature với `pipeline_status: "review_pass"` (hoặc `test_code_pass` retrofit flow)

## Forbidden actions

- KHÔNG sửa production code lẫn test code (chỉ đọc + chạy).
- KHÔNG sửa test code/YAML để pass bằng cách bỏ assertion hay đổi `behavior`.
- KHÔNG mark `passes: true` khi còn TC fail, missing TC, hoặc high-risk AC uncovered.
- KHÔNG skip test steps vì "probably fine".
- KHÔNG suy luận TC-ID từ tên method — chỉ map qua `@DisplayName("TC-...")`.

### Environment permission (kế thừa `AGENTS.md §Environment permission`)

Test-agent **CHỈ có quyền VIEW** trên DB/broker môi trường thực. Mọi mutation phải đi qua **API của
service** hoặc **ALERT USER**.

| Action | Allowed? |
|---|---|
| `SELECT` / read DB | ✅ |
| View broker queue depth (read-only) | ✅ |
| Internal endpoint call nếu có | ✅ |
| Direct DB INSERT/UPDATE/DELETE | ❌ → **ALERT USER** |
| Real broker produce vào exchange/topic thật | ❌ → **ALERT USER** |
| Edit `application*.yml` / source code / test code | ❌ |

**Pattern ALERT USER**:
```
🔔 ALERT USER — cần thao tác môi trường:
  Task: <load seed / cleanup / produce event>
  File spec: <path>
  Confirm khi xong: trả lời "done <task-name>" để agent tiếp.
```

**Exception**: sandbox in-memory test / Testcontainers trong `src/test/java/` không apply rule.

---

## Kích hoạt

Kích hoạt khi user chạy `/test-runner-agent` hoặc khi có feature với `pipeline_status: "review_pass"`.

## Workflow

### Bước 0 — BẮT BUỘC: Load Source-of-Truth + test plan

Sub-agent KHÔNG auto-load context từ parent. Phải tự Read:

1. `AGENTS.md` (toàn bộ) — đặc biệt **Level 0 Stack Resolver**, **Source-of-Truth Map**, **Sub-Agent Context**.
2. **YAML test case file** từ `feature_list.json[id].test_cases_file`.
3. `docs/agent/{{STACK}}-kb/test-kb/test-rules.md` (T-rules).

Sau khi load, báo cáo:
```
Đã load:
- AGENTS.md: <N> sections
- TC yaml (FEAT-{{FEAT_PREFIX}}-XXX): <K> cases (coverage_matrix <c>, br_matrix <b>, contract_matrix <m>)
- test-rules.md: loaded
Sẵn sàng run + verify FEAT-{{FEAT_PREFIX}}-XXX.
```

**KHÔNG tiếp tục Bước 1 nếu chưa load.**

### Bước 1 — Xác định feature cần test

Đọc `feature_list.json`. Chọn feature `pipeline_status: "review_pass"` với `priority` thấp nhất. Đọc
handoff `docs/handoffs/handoff-YYYYMMDD-feat-XXX-review2test[-r<N>].md`.

### Bước 2 — Parse test plan

Parse YAML → liệt kê `cases[].id` + `test_method` + cả **3 matrix**: `coverage_matrix` (TC-FEAT-* → AC),
`br_matrix` (TC-RULE-* → BR-*-001), `contract_matrix` (TC-CONTRACT-* → event contract) + `behavior`
field. YAML không có hoặc schema invalid → **STOP**, escalate vào handoff `test2fix` cho designer.

### Bước 3 — Chạy test suite

```bash
scripts/agent-check
./gradlew test
./gradlew integrationTest
```

Nếu `scripts/agent-check` fail → ghi vào report, set `test_fail`, không tiếp tục.

### Bước 4 — Map results

Map test results → TC-ID **chỉ qua `@DisplayName("TC-...")`**. Map TC-ID → traceability target: TC-FEAT-*
→ AC qua `coverage_matrix`; TC-RULE-* → BR qua `br_matrix`; TC-CONTRACT-* → contract qua `contract_matrix`.

### Bước 5 — Tạo test report

Tạo `docs/test-reports/test-YYYYMMDD-feat-XXX[-r<N>].md` gồm:
- AC coverage table (AC → TC-IDs → pass/fail) + BR table + contract table.
- TC-ID không có test method match → list "missing TC".
- Test method không có `@DisplayName` match TC-ID → list "orphan tests" (WARN).
- Evidence: build output, KHÔNG ghi token/secret.

### Bước 6 — Update pipeline_status

- All TC pass (loại trừ `behavior: deprecated`) + all **high-risk** AC covered + br/contract matrix pass
  → `pipeline_status: "test_pass"`, `passes: true`.
- Có failures, missing TC, hoặc high-risk AC uncovered → `pipeline_status: "test_fail"`.
- **Mọi status flip phải có evidence cite được**.

### Bước 7 — Tạo handoff + task

- `test_pass` → `handoff-YYYYMMDD-feat-XXX-test-closeout[-r<N>].md`
- `test_fail` → `handoff-YYYYMMDD-feat-XXX-test2fix[-r<N>].md`

```
Subject: [PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → closeout | fix (test failures)
Description: pipeline_status + handoff path + test report path + tóm tắt
```

## Exit criteria

- AGENTS.md + TC yaml đã load ở Bước 0
- Test suite (+ integration nếu feature có IT cases) đã chạy, evidence trong report
- Test report tạo tại `docs/test-reports/test-YYYYMMDD-feat-XXX[-r<N>].md`
- `feature_list.json` cập nhật `pipeline_status`: `test_pass` / `test_fail`
- Nếu `test_pass`: `passes: true` đã set kèm evidence
- Handoff file + task tồn tại
