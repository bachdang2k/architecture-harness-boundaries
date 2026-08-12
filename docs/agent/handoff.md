# Handoff Rules

## Khi nào cần handoff

- Với task non-trivial, duy trì execution plan trong `docs/exec-plans/active/`.
- Execution plan phải theo [template kế hoạch thực thi](../exec-plans/_TEMPLATE-EXEC-PLAN.md).
- Trong handoff/plan, path trỏ trực tiếp tới 1 file phải dùng Markdown link relative path.
- Exec-plan naming thông thường: `exec-plan-YYYYMMDD-<kebab-scope>.md`; pipeline/feature:
  `exec-plan-YYYYMMDD-feat-XXX-<kebab-scope>.md`.
- Trước khi dừng khi task chưa xong, tạo handoff note trong `docs/handoffs/` theo template
  `docs/handoffs/_TEMPLATE-HANDOFF.md`.
- Naming thông thường: `handoff-YYYYMMDD-<kebab-scope>.md`.
- Naming pipeline: `handoff-YYYYMMDD-feat-XXX-<transition>.md` trong đó `<transition>` là một trong:
  - `dev2review` — dev agent → review agent
  - `review2test` — review pass → test agent
  - `review2fix` — review fail → fix agent
  - `test2fix` — test fail → fix agent
  - `fix2review` — fix agent → review agent
  - `test-closeout` — test pass, feature closed
  - `design2review` — test-designer → review (test-plan-review)
  - `testplan-pass` / `testplan2design` — review test-plan → dev-agent / designer
  - `author2review` — test-author → review (test-code-review)
  - `testcode-pass` / `testcode2author` — review test-code → runner/dev / test-author

## Artifact lifecycle

Pipeline artifact root folder là **active/current**:

| Artifact | Active/current | Completed archive |
|---|---|---|
| Review report | `docs/review/*.md` | `docs/review/completed/*.md` |
| Handoff | `docs/handoffs/handoff-*.md` | `docs/handoffs/completed/handoff-*.md` |
| Test report | `docs/test-reports/test*.md` | `docs/test-reports/completed/test*.md` |
| Bugfix note | `docs/bugfixes/bugfix-*.md` | `docs/bugfixes/completed/bugfix-*.md` |
| Exec plan | `docs/exec-plans/active/*.md` | `docs/exec-plans/completed/*.md` |

Completed archive folders được `.gitignore`; chúng là local evidence/history, không phải source-of-truth.
Source-of-truth phải nằm trong `design/**`, `docs/agent/`, `docs/test-cases/*.yaml`, hoặc `feature_list.json`.

Trước khi move artifact sang `completed/`:
- Artifact phải có status/verdict terminal.
- Nếu artifact chứa reusable rule/runbook/decision, cập nhật KB trước; không để source-of-truth nằm trong
  `completed/`.
- Downstream agent đọc root active/current trước; chỉ đọc `completed/` khi user yêu cầu audit/history.

## Nội dung handoff

Handoff cần nêu rõ:
- Completed (đã làm gì)
- Current state (trạng thái hiện tại)
- Next steps (bước tiếp theo)
- Files touched
- Verification evidence
- Blockers

## Khi mark feature passes: true

Handoff hoặc execution plan phải ghi bằng chứng verification:
- Tỷ lệ pass, test cases đã chạy
- Event consume/produce flow đã thực hiện (nếu event-driven)
- Outbox/inbox state evidence nếu có
- Commands đã chạy, files touched
- Residual risk

## Session Isolation

Context tích lũy noise qua nhiều bước — planning artifacts, intermediate reasoning, discarded options. Khi
chuyển giữa các phase lớn, session mới đọc `AGENTS.md` + `process_agent.local.md` sẽ sạch và focused hơn
là tiếp tục session cũ.

**Agent**: Khi hoàn thành một phase lớn (planning → implementation, implementation → testing/verification),
update `process_agent.local.md` và execution plan đầy đủ, sau đó gợi ý user mở session mới.

**Các boundary nên mở session mới:**

| Boundary | Dấu hiệu |
|---|---|
| Planning → Implementation | FEAT/HLD đã reviewed, `feature_list.json` đã có, sẵn sàng codegen |
| Implementation → Verification | Feature code đã xong, cần verify độc lập |
| Verification → Close/Next feature | Tất cả features pass |

## Task Creation After Handoff (bắt buộc)

Sau khi handoff file đã viết và `pipeline_status` đã cập nhật trong `feature_list.json`, agent **phải tạo
task** cho agent tiếp theo trước khi commit và dừng. User sẽ assign task — agent không tự kích hoạt agent
tiếp theo.

### Mapping pipeline_status → task

| `pipeline_status` mới | Subject task | Agent tiếp theo |
|---|---|---|
| `dev_done` | `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → review` | user assign `/review-agent` |
| `review_pass` | `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → test` | user assign `/test-runner-agent` |
| `review_fail` | `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → fix (review findings)` | user assign `/fix-agent` |
| `test_fail` | `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → fix (test failures)` | user assign `/fix-agent` |
| `test_pass` | `[PIPELINE] FEAT-{{FEAT_PREFIX}}-XXX → closeout` | user assign `/feature-closeout` |

### Nội dung task (description)

```
pipeline_status: <new_status>
Handoff: [<handoff-filename>](../handoffs/<handoff-filename>.md)
Review report (nếu có): [<review-filename>](../review/<review-filename>.md)
Execution plan (nếu có): [<plan-filename>](../exec-plans/active/<plan-filename>.md)

<2-3 câu: cần làm gì, findings cần fix / ACs cần verify>
```

### Execution plan closing rule

Khi task của feature được mark done (passed/closed):

- Cập nhật plan trong `docs/exec-plans/active/`:
  - `Status: Completed`
  - `Completed: YYYY-MM-DD`
  - `Bằng chứng verification` đã đủ commands/evidence chính
  - `Handoff / Next Task` đã ghi rõ next owner/action hoặc "none"
- Di chuyển file sang `docs/exec-plans/completed/`.

---

## Khi tiếp tục task

Đọc `process_agent.local.md`, handoff gần nhất, và execution plan active **trước khi sửa code**.

## End-of-Session Ritual

Thực hiện theo thứ tự này, không bỏ bước nào.

### Bước 1 — Final Verification

```bash
scripts/agent-check
```

- Exit code 0 → tiếp tục bước 2
- Exit code ≠ 0 → **fix trước, không bỏ qua, không chuyển sang bước tiếp**

### Bước 2 — Update Feature Status

Với mỗi feature đã verify trong session: set `passes: true` trong `feature_list.json`. Feature làm dở:
giữ `passes: false`, trạng thái ghi trong progress log (bước 3).

### Bước 3 — Write Progress Log Entry

Thêm entry mới vào **đầu** `process_agent.local.md` theo format trong `process_agent.md`. Bắt đầu bằng
Status label: `CLEAN | HAS ISSUES | BLOCKED`.

### Bước 4 — Final Git Commit

```bash
git status                        # review changes lần cuối
git add <specific-files>          # tránh git add -A nếu có thể
git commit -m "type(scope): msg"  # dùng wip(...) nếu feature chưa xong
git log --oneline -3              # confirm commit đúng
```

### Bước 5 — Final Check

Tự hỏi: **"Next agent có thể bắt đầu từ đây không?"**

- `scripts/agent-check` pass ✓
- `process_agent.local.md` có entry mới nhất đủ thông tin ✓
- Git state clean, không có untracked changes cần address ✓

Nếu NO ở bất kỳ điểm nào → quay lại bước tương ứng.

## Emergency Protocols

### Context Window Gần Đầy

Khi nhận thấy context gần hết giữa implementation:

1. **Dừng implement ngay** — không cố thêm tính năng
2. Assess compile state: compiles → bước 3; không compile → `git stash` trước
3. **WIP commit** theo format trong [conventions.md](conventions.md)
4. **Ghi emergency note** vào `process_agent.local.md`:
   ```
   ⚠️ EMERGENCY WRAP-UP [HH:MM]: Context limit reached.
   Compiles: yes/no | Tests: X/Y pass
   Next session MUST: [action cụ thể, file:line nếu có]
   ```
5. **Không mark** `passes: true` nếu chưa chạy verification

### Critical Bug Phát Hiện Cuối Session

Khi phát hiện bug nghiêm trọng trong feature đã closed:

1. **Không fix ngay** — tránh cascade changes thiếu thời gian verify
2. Document chính xác: bug là gì, reproduction steps, impact
3. Ghi **rollback point** trong progress log entry: `git reset --hard <hash-trước-bug>`
4. Tag trong "Vấn đề phát hiện": `[CRITICAL-BUG]`
5. **Session tiếp theo: fix bug này trước mọi thứ khác**
6. Nếu bug đủ nghiêm trọng: `git revert <commit-đã-introduce-bug>`
