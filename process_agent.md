# Process Agent

Guide cho agent về cách track session progress. Project context nằm trong `AGENTS.md` Level 0/1. Session
history được lưu trong `process_agent.local.md` (gitignored) để tránh conflict khi nhiều người cùng làm
việc trên repo.

## Local Progress Log

**File:** `process_agent.local.md` (gitignored — mỗi developer có file riêng)

### Khi bắt đầu session

1. Kiểm tra `process_agent.local.md` tồn tại chưa.
2. Nếu chưa có → tạo file, thêm entry đầu tiên theo format bên dưới.
3. Nếu đã có → đọc entry mới nhất (đầu file) để lấy context.
4. Báo cáo Session Bootstrap theo format trong `AGENTS.md`.

### Khi kết thúc session

Thêm entry mới vào **đầu file** (newest first). Giới hạn file **≤ 500 dòng** VÀ **chỉ giữ 5 session gần
nhất** — trim entries cũ (session thứ 6 trở đi, hoặc khi vượt 500 dòng — điều kiện nào tới trước). Session
bị trim mất vĩnh viễn (file gitignored, không có trong git history), nên đảm bảo handoff/next-work của
session mới nhất tự đủ context.

## Entry Format

```markdown
## Session #[N]: [YYYY-MM-DD] [HH:MM]
**Agent:** Claude [version] | **Worked on:** [feat-XXX hoặc mô tả task]
**Status:** CLEAN | HAS ISSUES | BLOCKED
<!-- CLEAN = bắt đầu bình thường | HAS ISSUES = đọc Vấn đề phát hiện trước | BLOCKED = không tiếp tục được, xem Blockers -->

### Tóm tắt
[2-3 câu: đã làm gì, kết quả, trạng thái hiện tại]

### Đã hoàn thành
- [việc cụ thể] → [kết quả/evidence]
- [việc cụ thể] → [kết quả/evidence]

### Verification
| Check | Command | Result |
|-------|---------|--------|
| Compile/build | `{{BUILD_CMD}}` | ✓/✗ |
| Tests | `{{TEST_CMD}}` | ✓ N/N passed |
| Agent check | `scripts/agent-check` | ✓ ok |

### Quyết định kỹ thuật
[Chỉ ghi khi có quyết định ảnh hưởng đến sessions sau]
**Quyết định:** [tóm tắt]
**Lý do:** [tại sao]
**Alternatives rejected:** [những gì đã xem xét và bỏ]
**Impact:** [sessions sau cần biết gì]

### Vấn đề phát hiện
- [NOTED] [mô tả], sẽ handle sau [feat-XXX] xong
- [NOTED] [mô tả], tracked as: [ISSUE-XXX]

### Git commits
[hash] [commit message]
[hash] [commit message]

### Hướng dẫn session tiếp theo
**Phải làm trước:** [điều kiện tiên quyết nếu có]
**Feature tiếp theo:** feat-[YYY] (Priority: H/M/L) — [mô tả + lý do]
**Tránh:** [điều cụ thể + lý do]
**Môi trường:** DB [✓/✗] | Broker [✓/✗] | Known issues: [nếu có]
**Rollback point:** `git reset --hard <hash>` — commit trước session này nếu cần revert
```

`{{BUILD_CMD}}`/`{{TEST_CMD}}` — điền lệnh thật theo stack (Gradle/Maven cho Java, `go build`/`go test` cho
Go, `pnpm build`/`pnpm test` cho Next.js). Xem `scripts/{{STACK}}/` cho wrapper thật.
