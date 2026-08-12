---
type: handoff
status: IN PROGRESS
created: YYYY-MM-DD
session: "#N"
task: feat-XXX
---

# Handoff: [YYYYMMDD]-[kebab-scope]

## 1. Status Summary

| Field | Value |
|---|---|
| Task | [feat-XXX — mô tả ngắn] |
| Stopped at | [HH:MM] |
| Reason | [context limit / blocked / needs review / ...] |
| Compiles | YES / NO |
| Tests | [X/Y pass] |
| `scripts/agent-check` | PASS / FAIL |

## 2. WIP Commits

```
[hash] [commit message]
[hash] [commit message]
```

**Rollback point:** `git reset --hard <hash-trước-khi-bắt-đầu-task>`

## 3. Completed

| Việc đã làm | Evidence |
|---|---|
| [mô tả cụ thể] | [test pass / file created / API returns 200 / ...] |

## 4. Remaining

- [ ] [việc cụ thể cần làm tiếp]
- [ ] [việc cụ thể cần làm tiếp]

## 5. Entry Confirmation

Agent pick up thực hiện theo thứ tự, điền Status:

| # | Command | Expected | Status |
|---|---|---|---|
| 1 | `scripts/agent-check` | ok | — |
| 2 | `git log --oneline -5` | WIP commits ở mục 2 tồn tại | — |
| 3 | `<test command theo stack>` | [X/Y pass] | — |
| 4 | [lệnh hoặc action tiếp theo cụ thể] | [kết quả mong đợi] | — |

Nếu bất kỳ check nào FAIL → đọc mục 7 trước khi tiếp tục.

## 6. Context

[Decisions đã đưa ra, constraints phát hiện, lý do chọn approach hiện tại. Chỉ ghi những gì KHÔNG obvious từ code hoặc commit message.]

## 7. Known Issues

| ID | Severity | Description | Target |
|---|---|---|---|
| NOTED-001 | LOW / MED / HIGH / CRITICAL | [mô tả] | [sau feat-XXX / wave tiếp theo / ...] |

## 8. ĐỪNG làm

- [điều cụ thể + lý do]

## 9. References

| Resource | Link |
|---|---|
| Feature spec | `feature_list.json` entry [feat-XXX] |
| Execution plan | `docs/exec-plans/active/[file].md` |
| ADR liên quan | [link nếu có] |

---
<!-- Naming: handoff-YYYYMMDD-<kebab-scope>.md — xóa comment này trước khi commit -->
