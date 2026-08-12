# harness-boundaries — Build Report

Báo cáo cuối cho việc dựng repo `harness-boundaries` — sample đa-stack (Java/Golang/Next.js) làm SOURCE
chuẩn cho các lần port harness sau. Thực thi theo
`/home/edu_admin/ACN/kiennt/agentic-development/learn-adlc/learn-adlc-boundaries/Plan/harness-template-plan.md`
(7 bước), đã được user duyệt trước khi bắt đầu.

## 1. Canonical paths

- Repo mới: `/home/edu_admin/ACN/kiennt/agentic-development/learn-adlc/learn-adlc-boundaries/harness-boundaries/`
  (`git init` local, chưa commit, chưa remote — đúng constraint plan).
- Baseline Java chính: `messaging-push-service` (COMPLETED, parity cao nhất).
- Cross-check: `api-messaging-gen-service` (có `agent-testplan-critic-gen.md`), `report-service` (có
  naming-lint `--report-only` verified trên code Java thật, layout `scripts/lint-naming.py`).
- SOURCE gốc: `tuf-rating-service` (bù 3 agent role thiếu: checklist-author, checklist-critic,
  testplan-critic; CR/knowledge registry schema).
- 2 file quyết định gốc đã đọc đầy đủ: `temp/harness-port-plan.md` (1202 dòng), `temp/harness-port-challenge-round1.md`
  (607 dòng).

## 2. Coverage theo bước

| Bước | Nội dung | Trạng thái |
|---|---|---|
| 1 | Scaffold khung repo đa-stack | ✅ Hoàn thành |
| 2 | Port khung harness generic (stack-agnostic) | ✅ Hoàn thành |
| 3 | `docs/agent/java-kb/` (đúc kết port thật) | ✅ Hoàn thành |
| 4 | `docs/agent/golang-kb/` (thiết kế mới) | ✅ Hoàn thành |
| 5 | `docs/agent/nextjs-kb/` (thiết kế mới) | ✅ Hoàn thành |
| 6 | `PORT-GUIDE.md` | ✅ Hoàn thành |
| 7 | Source identity cleanup + verify | ✅ Hoàn thành (bên dưới) |

## 3. Files created — tổng quan

- Tổng: **204 file** (không tính `.git/`).
- `docs/agent/` — 5 file generic (`conventions.md`, `dod.md`, `ecosystem-sync.md`, `handoff.md`,
  `workflow.md`) + 3 thư mục stack:
  - `java-kb/` — 24 file (5 dev-kb top + 8 template + 3 test-kb top + 7 template + README.md).
  - `golang-kb/` — 19 file (5 dev-kb top + 7 template + 2 test-kb top + 4 template + README.md).
  - `nextjs-kb/` — 17 file (5 dev-kb top + 5 template + 2 test-kb top + 4 template + README.md).
- `.claude/agents/` + `.agents/agents/` — 9 agent role × 2 ecosystem = 18 file, parity xác nhận
  (`diff` rỗng).
- `.claude/skills/` + `.agents/skills/` — 21 skill × 2 ecosystem, parity xác nhận (`diff` rỗng).
- `scripts/` — 10 generic dispatcher (`agent-check`, `lint`, `format`, `test`, `workflow-run`,
  `sync-skills`, `verify-workflow-readiness`, `generate-feature-list`, `validate-feature-list`,
  `check-doc-lifecycle`, `render-test-plan.sh`) + `scripts/hooks/check_agent_dispatch.py` (evidence-based
  v2, đã copy bug-fix từ push-service) + `scripts/java/{lint-naming.py, check-test-coverage.sh,
  render-test-plan.sh}`. `scripts/golang/`, `scripts/nextjs/` để trống có chủ đích (chưa có port thật để
  tạo lint-naming.py cho 2 stack đó — tránh fabricate deliverable chưa kiểm chứng).
- `docs/{QUALITY,SECURITY,RELIABILITY}.md`, loop lifecycle templates
  (`docs/{exec-plans,handoffs,review,test-cases}/_TEMPLATE-*`), `docs/knowledge.yaml`,
  `docs/change-requests/cr-registry.yaml` — schema-valid empty state.
- `examples/{java,golang,nextjs}-skeleton/` — skeleton tối giản, KHÔNG business code.
- Root: `AGENTS.md`, `CLAUDE.md`, `ARCHITECTURE.md`, `README.md`, `PORT-GUIDE.md`, `process_agent.md`,
  `workflow.json`, `.gitignore`, `.claude/settings.json`, `BUILD-PROGRESS.md` (log tiến độ chi tiết theo
  từng bước, giữ lại làm audit trail).

## 4. Commands verified thật (không suy đoán)

| Check | Command | Result |
|---|---|---|
| Python syntax | `python3 -c "import ast; ast.parse(...)"` cho `check_agent_dispatch.py`, `lint-naming.py`, `sync-skills`, `verify-workflow-readiness`, `generate-feature-list`, `validate-feature-list`, `check-doc-lifecycle` | ✅ 7/7 OK |
| Shell syntax | `sh -n` cho 6 script `sh`-shebang, `bash -n` cho 3 script `bash`-shebang (`check-test-coverage.sh` cần `bash -n` không phải `sh -n` — đã xác nhận đúng interpreter) | ✅ 9/9 OK |
| JSON syntax | `python3 -c "import json; json.load(...)"` cho `workflow.json`, `.claude/settings.json`, `examples/nextjs-skeleton/{package,tsconfig}.json` | ✅ 4/4 OK |
| YAML syntax | `python3 -c "import yaml; yaml.safe_load(...)"` cho `docs/knowledge.yaml`, `docs/change-requests/cr-registry.yaml`, `docs/review/_TEMPLATE-CHECKLIST.yaml`, `docs/test-cases/_TEMPLATE-{TC,SCOPE}.yaml` | ✅ 5/5 OK — **1 bug tự phát hiện + đã sửa** (xem §6) |
| Naming lint positive path | Tạo file tạm `CommonHelper.java` (method `process()`) trong scratchpad, chạy `scripts/java/lint-naming.py <path>` | ✅ exit=1, bắt đúng violation `'process' — banned term 'Process'` |
| Naming lint negative path (report-only) | `scripts/java/lint-naming.py --report-only <path>` trên cùng file vi phạm | ✅ exit=0, vẫn in report đầy đủ |
| Dispatch hook — empty-state fail-open | `echo '{...}' \| CLAUDE_PROJECT_DIR=$(pwd) python3 scripts/hooks/check_agent_dispatch.py` với `.claude/agents/` chứa file `agent-*-{{BOUNDARY_NAME}}.md` (placeholder chưa resolve) | ✅ exit=0 (allow) — đúng hành vi kỳ vọng: hook không route được vì agent filename chưa được rename khỏi placeholder (`{{BOUNDARY_NAME}}` không match known_boundary `harness-boundaries` cũng không match regex fallback). Xác nhận qua gọi trực tiếp `discover_routing()` → `routes={}`. |
| Skills ecosystem parity | `diff <(ls .claude/skills/) <(ls .agents/skills/)` | ✅ rỗng — 21/21 khớp |
| Agents ecosystem parity | `diff <(ls .claude/agents/) <(ls .agents/agents/)` | ✅ rỗng — 9/9 khớp |
| Source identity grep (SOURCE gốc + business tokens) | `grep -rniE 'lrt\|lesson[ -]?rating\|tuf[-_]?rating\|...\|BR-cross-module-dedupe\|PUSH_OUTBOX_EVENT\|VNPT\|Brandname\|vivas\.omni\|...'` toàn repo, loại trừ `.git` | ✅ Tất cả match còn lại là prose provenance hợp lệ ("Ported từ SOURCE tuf-rating-service...") trong `PORT-GUIDE.md`/`BUILD-PROGRESS.md`/attribution header của java-kb — **2 leak thật đã tìm thấy + sửa** (xem §6) |
| Absolute SOURCE path leak | `grep -rn "/home/edu_admin/ACN/kiennt"` | ✅ Rỗng ngoài `PORT-GUIDE.md`/`BUILD-PROGRESS.md` (tự thân, hợp lệ) |
| Git dirty-tree | `git status --short` | ✅ Toàn bộ untracked (chưa commit gì — đúng constraint "không tự ý commit") |
| Business leak trong examples/ | `grep -rin "vivas.omni\|messaging-push\|VNPT\|Brandname\|tuf-rating"` trong `examples/` | ✅ Rỗng |

## 5. CHƯA build thật — cần permission

Theo đúng constraint plan ("KHÔNG tự ý chạy `./gradlew build`/`go build`/`pnpm build`"), 3 skeleton project
**CHƯA được build thật** trong session này:

- `examples/java-skeleton/` — Gradle wrapper 8.14.4 (copy nguyên văn từ `messaging-push-service`, giữ
  executable bit `gradlew`), `build.gradle` Spring Boot 3.5.3 + Java 21 toolchain, `logback.xml` 2-appender
  pattern (mirror `report-service/logback.xml`, generic hoá). **Chưa chạy `./gradlew build`.**
- `examples/golang-skeleton/` — `go.mod` (Go 1.22), `cmd/skeleton/main.go` + `internal/{domain,handler/http}`.
  **Chưa chạy `go build`/`go test`** (máy này không có `go` binary cài sẵn — `command -v go` → not found,
  nên kể cả có permission cũng chưa verify được build pass tại đây).
- `examples/nextjs-skeleton/` — `package.json` (Next.js 14+, React 18+), App Router tối giản
  (`layout.tsx`+`page.tsx`). **Chưa chạy `pnpm install`/`pnpm build`.**

**Cần user xác nhận trước khi chạy build thật** cho cả 3 — máy không cài Go, chưa rõ máy có Node/pnpm hay
Gradle JDK 21 sẵn sàng hay không; đây là residual verification chưa đóng, không phải lỗi bị bỏ qua im lặng.

## 6. Vấn đề tự phát hiện + đã sửa trong quá trình verify (Bước 7)

1. **YAML syntax bug trong `docs/review/_TEMPLATE-CHECKLIST.yaml`** — khi genericize `FEAT-PUSH-NNN` →
   `FEAT-{{FEAT_PREFIX}}-NNN` bên trong flow-sequence YAML (`[FEAT-{{FEAT_PREFIX}}-NNN]`), dấu `{{` mở 1
   flow-mapping lồng trong flow-sequence làm parser lỗi thật (`yaml.parser.ParserError`). Verify bằng
   `python3 -c "import yaml; yaml.safe_load(...)"` phát hiện, sửa bằng cách quote string:
   `["FEAT-{{FEAT_PREFIX}}-NNN"]`. Áp dụng cho 2 chỗ (`target.features`, gate `G1.refs`). File gốc
   `messaging-push-service` không dính bug này vì dùng literal `PUSH` không có `{{}}`.
2. **Business fact leak trong 2 test-kb template** — `docs/agent/java-kb/test-kb/templates/integration.md`
   và `unit-consumer.md` còn sót `BR-cross-module-dedupe-001` (Business Rule ID cụ thể của
   `messaging-push-service`) trong ví dụ `@DisplayName`. Phát hiện qua grep business-token, sửa thành
   `BR-{{slug}}-001` (placeholder generic).
3. **Comment ví dụ trong `scripts/java/check-test-coverage.sh`** — comment giải thích regex parsing dùng
   `TC-FEAT-PUSH-001-006` làm ví dụ cụ thể; đổi thành `TC-FEAT-EXAMPLE-001-006` cho nhất quán với quy tắc
   "giữ pattern, bỏ fact".
4. **`{{BASE_PACKAGE}}` khai trong plan nhưng chưa thực sự dùng ở đâu** — plan liệt kê 4 placeholder cốt lõi
   (`{{BOUNDARY_NAME}}`, `{{BASE_PACKAGE}}`, `{{FEAT_PREFIX}}`, `{{STACK}}`) nhưng `{{BASE_PACKAGE}}` chỉ
   xuất hiện trong prose mô tả ở README, không thực sự threaded vào harness content nào. Đã bổ sung 1 dòng
   trong `AGENTS.md` §Tech Stack giải thích ý nghĩa placeholder này theo từng stack.

## 7. Collisions và decisions

- Không có collision — repo mới hoàn toàn, không port đè lên project có sẵn.
- Môi trường có tooling auto-format/scaffold chạy song song (quan sát qua nhiều `<system-reminder>` báo
  file bị sửa "by user or linter") — đã verify từng file bị auto-touch (`scripts/agent-check`, `lint`,
  `format`, `test`, `sync-skills`, `workflow-run`, `check-doc-lifecycle`, `BUILD-PROGRESS.md`,
  `check_agent_dispatch.py`) đều hợp lệ và nhất quán với plan trước khi chấp nhận, không có nội dung sai
  lệch hay nguy hiểm.

## 8. Agents/skills/scripts/hooks coverage

- **Agents**: 9/9 role port đủ (`dev`, `fix`, `review`, `test`(-runner), `testauthor`, `testdesigner`,
  `checklist-author`, `checklist-critic`, `testplan-critic`) — bù đủ 3 role mà cả 3 lần port Java trước
  đều thiếu.
- **Skills**: 21/21 port đủ, parity `.claude/`↔`.agents/` xác nhận qua `diff` rỗng.
- **Scripts**: 10 generic dispatcher + hook + 3 script Java-specific (`lint-naming.py`,
  `check-test-coverage.sh`, `render-test-plan.sh`). Golang/Next.js lint-naming CHƯA tạo (chủ đích — xem
  §5 golang-kb/nextjs-kb README cảnh báo).
- **Hooks**: `check_agent_dispatch.py` v2 evidence-based (dirname resolution theo `known_boundary` từ tên
  thư mục TARGET, FEAT-prefix derive từ `feature_list.json`/`design/product/feats/*.md`, KHÔNG hardcode
  basename==prefix) — copy đúng bản đã tự sửa bug đa-dấu-gạch-ngang của `messaging-push-service`.
- **CR/knowledge registry**: `docs/knowledge.yaml` + `docs/change-requests/cr-registry.yaml` — schema-valid
  empty state, port từ SOURCE gốc `tuf-rating-service`, không node Lesson Rating nào.

## 9. Phần chưa verify / residual risks

1. **3 skeleton project chưa build thật** (§5) — cần permission user, và máy hiện tại thiếu `go` binary.
2. **Dispatch hook chưa test positive-allow/negative-block thật với agent filename đã resolve** — vì đây
   là template (`{{BOUNDARY_NAME}}` chưa thay), hook fail-open (`routes={}`) là hành vi ĐÚNG cho trạng thái
   template, nhưng nghĩa là 4 case allow/block mô tả trong `PORT-GUIDE.md` §5.3 chỉ thật sự test được SAU
   khi 1 lần port thật rename file agent. Đây không phải gap của `harness-boundaries` — đây là thiết kế
   đúng của 1 SOURCE template, PORT-GUIDE.md đã ghi rõ yêu cầu re-test ở TARGET.
3. **golang-kb/nextjs-kb hoàn toàn chưa qua port thật** — đã ghi rõ trong README.md từng thư mục + mục
   riêng cuối `PORT-GUIDE.md`. Naming-lint gate cho 2 stack này CHƯA tồn tại (chủ đích, tránh fabricate).
4. **`scripts/agent-check` chưa chạy full end-to-end** — vì `design/CHARTER.md`/`design/MANIFEST.md` không
   tồn tại trong sample này (đúng thiết kế — `design/` chỉ có `.gitkeep`), lệnh `require_file
   design/CHARTER.md` sẽ fail nếu chạy nguyên `agent-check` — đây là hành vi ĐÚNG cho 1 sample repo không
   có boundary spec thật, không phải bug (script được viết để validate 1 TARGET thật, không phải chính nó
   khi đứng làm sample).

## 10. Next action

1. **Xin phép user** trước khi build thật 3 skeleton (`./gradlew build`, `go build`/`go test` — cần cài Go
   trước, `pnpm install && pnpm build`).
2. Khi user sẵn sàng port sang 1 boundary thật, dùng `PORT-GUIDE.md` làm prompt tự chứa — điền
   `SOURCE`/`TARGET`/`STACK`, dán vào session mới.
3. Sau lần port Golang/Next.js đầu tiên thành công, quay lại cập nhật `golang-kb/README.md` hoặc
   `nextjs-kb/README.md` đánh dấu "đã kiểm chứng qua port thật" theo đúng tinh thần đã ghi trong
   `PORT-GUIDE.md` mục cuối.
4. Không commit/push cho tới khi user yêu cầu rõ (repo hiện `git status --short` toàn untracked).
