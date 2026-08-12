# Agent Guide

Level 1 rules luôn áp dụng. Level 2 load khi task hoặc action xuất hiện. Level 3 đọc thẳng từ code.

> **File này là SAMPLE stack-agnostic.** `harness-boundaries` không phải một boundary thật — đây là repo
> nguồn để port kiến trúc harness sang boundary Java/Golang/Next.js thật khác. Khi port, thay mọi
> `{{PLACEHOLDER}}` bằng giá trị thật của TARGET. Xem [PORT-GUIDE.md](PORT-GUIDE.md) cho quy trình port
> đầy đủ.

---

## Level 0 — Stack Resolver (BẮT BUỘC đọc trước Level 1)

Boundary này dùng stack: **`{{STACK}}`** (một trong `java` | `golang` | `nextjs` — khai tại
[design/MANIFEST.md](design/MANIFEST.md) field `stack`).

Mọi trigger ở Level 1 trỏ tới `docs/agent/dev-kb/**` hoặc `docs/agent/test-kb/**` PHẢI được đọc là
`docs/agent/{{STACK}}-kb/dev-kb/**` / `docs/agent/{{STACK}}-kb/test-kb/**`. 5 file `docs/agent/*.md` gốc
(`conventions.md`, `dod.md`, `ecosystem-sync.md`, `handoff.md`, `workflow.md`) là generic, dùng chung mọi
stack, KHÔNG có path stack-specific.

Nếu `stack` chưa khai hoặc không thuộc 3 giá trị trên → **STOP**, hỏi user trước khi làm bất cứ việc gì
chạm code.

---

## Level 1 — Strict Rules

Luôn áp dụng, bất kể task type hay ai đang prompt.

### Mandatory Read Triggers — Artifact-level (BẮT BUỘC)

**Trigger này = code action**: "Tôi sắp viết/sửa CODE chạm tới artifact X" → BẮT BUỘC Read source-of-truth
của X TRƯỚC.

So với Level 2 (Process Guides bên dưới): Level 2 trigger là "user yêu cầu PROCESS X" (commit, handoff,
multi-step workflow). Level 1 ở đây là code-touch trigger.

| Trigger (sắp touch code chạm tới…) | BẮT BUỘC Read TRƯỚC |
|---|---|
| Consume/produce message event | `design/contracts/event/*.md` (full event contract liên quan) |
| Service-layer flow / handler / use-case | `design/design/HLD.md` |
| State transition / domain state machine | `design/design/domain-model.md` |
| External call ra hệ thống ngoài | `design/design/integration/*.md` |
| DB schema / entity / model | `design/design/data/*.md` (entity liên quan) |
| Đặt tên entity / field / event / route | `docs/agent/{{STACK}}-kb/dev-kb/naming-rules.md` |
| **Mọi tác vụ code/review/fix** | `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md` (R-list + FORBIDDEN + HEX-*) |
| Viết test (test-author / maintain test code) | `docs/agent/{{STACK}}-kb/test-kb/test-rules.md` |
| Refactor cross-layer / dependency direction | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Implement outbox (event publish) | `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md` + event contract (routing key/topic) |
| Implement inbox (event consume + dedupe) | `docs/agent/{{STACK}}-kb/dev-kb/templates/messaging_kit.md` + event contract |
| Thiết kế / implement theo kiến trúc (layer boundary) | `docs/agent/{{STACK}}-kb/dev-kb/architecture-patterns.md` + `docs/agent/{{STACK}}-kb/dev-kb/templates/project_structure.md` |
| Review hoặc test code thuộc 1 feature | `docs/test-cases/FEAT-{{FEAT_PREFIX}}-*.yaml` (**canonical DoD contract**) + `docs/review/checklist-*.yaml` round hiện tại nếu có |
| Sinh test case | `feature_list.json[id].source_refs` + `design/product/feats/FEAT-{{FEAT_PREFIX}}-*.md` §4 + `docs/test-cases/_TEMPLATE-TC.yaml` |
| Tạo loop doc (review report / handoff / test report / bugfix note) | `docs/agent/{{STACK}}-kb/dev-kb/naming-rules.md` §Loop Document Versioning (nếu section tồn tại) — round-derivation + STOP rule chống overwrite |

**Boundary-specific files**: xem subsection "Source-of-Truth Map → Ví dụ boundary này" bên dưới để biết các
file cụ thể cho boundary hiện tại.

| Layer package/import (interfaces/application/domain/infrastructure, stack java) | Lint gate `scripts/lint-architecture.py` (HEX-1/2/3/4 — layer direction, domain purity, JpaEntity confinement) — chạy như 1 phần `scripts/agent-check`. Chỉ implement cho stack `java`; golang/nextjs chưa có ruleset verify (xem docstring script) |

### Context Economy — đọc `design/**/*.md` hiệu quả

`design/**/*.md` (CHARTER/MANIFEST/HLD/domain-model/contracts/BR/feat) luôn kết thúc bằng section
`## N. Change log` — audit trail lịch sử từng lần sửa, có file chiếm tới ~30% dung lượng. Không cần
load phần này khi chỉ đọc kiến trúc hiện hành.

**Kỷ luật đọc** (ý tưởng port từ `learn-adlc-architect` qua `api-messaging-gen-service`):
1. **Grep trước** — tìm dòng liên quan theo keyword/section trước khi Read cả file.
2. **Read có `limit`** — bỏ qua Change Log khi chỉ cần nội dung kiến trúc hiện hành.
3. **Cần bản ghi thay đổi GẦN NHẤT** (không cần cả lịch sử) → tail cuối file (`offset` gần cuối,
   `limit: 10`) thay vì đọc nguyên section Change Log.
4. **Cần cả lịch sử có chủ đích** → Read hẹp đúng section Change Log (`offset`/`limit` quanh đó).

**Enforcement**: PreToolUse hook `scripts/hooks/pretooluse-design-changelog-skip.py` (matcher
`Read`, registered `.claude/settings.json`) block Read `design/**/*.md` không có `limit` — trả về
dòng Change Log thật + gợi ý `limit`/`offset` cụ thể theo cả 4 case trên. Có `limit` rõ ràng →
pass. File không có Change Log section → pass.

### Runtime Hooks (tự động, `.claude/settings.json`)

| Hook | Cung cấp |
|---|---|
| `PreToolUse Agent` | Chặn `subagent_type` sai boundary (`check_agent_dispatch.py`) |
| `PreToolUse Edit\|Write\|MultiEdit` | Chặn ghi ngoài `owned_paths` của sub-agent đang chạy (`pretooluse-boundary-block.py`) |
| `PreToolUse Read` | Chặn Read `design/**/*.md` không `limit` — ép bỏ qua/tail Change Log (`pretooluse-design-changelog-skip.py`) |
| `PostToolUse Edit\|Write\|MultiEdit` | Chạy naming-lint đúng stack ngay sau khi sửa file `.java`/`.go`/`.ts`/`.tsx` — fast-feedback banned-term (`posttooluse-naming-lint.py`) |
| `SessionStart` | In pipeline snapshot (`feature_list.json`) + `stack` đã resolve (nếu có) + entry mới nhất `process_agent.local.md` (`sessionstart.py`) |
| `PreCompact` | Pin pipeline snapshot + "Hướng dẫn session tiếp theo" + doc_drift note vào compaction summary (`precompact.py`) |

Tất cả hook trên **read-only advisory hoặc block-only** — không tự sửa file, không tự set
`pipeline_status`. Hook block sai → sửa root cause (frontmatter `owned_paths`, banned-term, v.v.),
không bypass.

### Source-of-Truth Hierarchy — CHARTER + HLD/contracts là canonical

Thứ tự ưu tiên khi xác định hành vi nghiệp vụ / contract:

1. `design/CHARTER.md` + `design/MANIFEST.md` — mission, owned data, NON-NEGOTIABLES, wave scope.
2. Ratified/signed `design/contracts/**` (xem `design/tracking/contract-signatures.json`).
3. `design/design/**` (HLD, domain-model, data, integration, decisions).
4. `design/product/**` (feats §4 AC, business-rules) theo authority/status.
5. Code là implemented state, KHÔNG override canonical docs.

**Quy tắc khi doc mâu thuẫn (doc_drift):** doc có authority cao hơn thắng theo bảng trên. Ghi `doc_drift`
+ báo cáo, KHÔNG tự hòa giải bằng code.

### STOP Rules — vi phạm = task không hợp lệ

- **Artifact thiếu**: Nếu trigger yêu cầu file mà file chưa tồn tại → **STOP**. KHÔNG được implement code
  rồi viết doc sau. `design/**` là read-only trong code repo — báo blocker, không tự tạo.
- **Artifact conflict với code hiện tại**: source-of-truth thắng theo hierarchy trên.
- **Suy diễn (guess) tên / schema / behavior**: Nếu trigger ép Read mà bạn skip rồi tự đoán routing
  key/topic, event field, entity column, state value → **VIOLATION**.
- **Sub-agent skip**: Nếu workflow của agent có "Bước 0 / Bước 1 — Load …" mà bạn không Read → **VIOLATION**.
- **Overwrite loop doc**: Khi tạo review report / handoff / test report / bugfix note, ghi đè file đã tồn
  tại của cùng feature thay vì sinh file round mới → **VIOLATION** (mất lịch sử pipeline).
- **Stack sai**: Đọc `docs/agent/dev-kb/**` (không có prefix `{{STACK}}-kb/`) thay vì đúng thư mục stack
  → **VIOLATION** (không tồn tại đường dẫn generic này trong repo đa-stack).

### Agent Dispatch Rule (BẮT BUỘC — universal, all ecosystems)

Khi dispatch sub-agent qua `Agent` tool (Claude Code), `task` tool (Codex), hoặc `spawn_agent` (Gemini):
BẮT BUỘC chọn `subagent_type` khớp với **boundary** của task.

**Rule generic** (không hardcode boundary name):

1. Convention: file định nghĩa agent ở `.claude/agents/agent-<role>-<boundary>.md`. Segment cuối filename
   = boundary.
2. Khi task touch boundary `<boundary>` (signal: prompt chứa `FEAT-<PREFIX>-`, file path `/<boundary>/`,
   `TC-FEAT-<PREFIX>`, hoặc `.<boundary>.`):
   - subagent_type PHẢI là một trong các agent có cùng `<boundary>` suffix.
   - TUYỆT ĐỐI KHÔNG dùng `general-purpose` (Claude Code) hoặc unspecified type.
3. Exception: research/audit thuần (không touch code) → bypass marker `[BYPASS_AGENT_ROUTING]` trong prompt.

**Enforcement**:
- **Claude Code**: PreToolUse hook `scripts/hooks/check_agent_dispatch.py` auto-block (registered in
  `.claude/settings.json`). Hook tự discover boundaries từ `.claude/agents/` filenames — evidence-based
  dirname resolution (không giả định basename == prefix, không giả định filename chỉ có 1 dấu gạch ngang).
- **Codex / Gemini / other**: agent self-discipline đọc rule này.

**How to fork repo cho boundary mới**:
1. Tạo agent definitions `.claude/agents/agent-{role}-{new-boundary}.md`
2. Hook tự discover, KHÔNG sửa code
3. AGENTS.md rule này KHÔNG cần update — generic.

### Sub-Agent Context (BẮT BUỘC đọc nếu bạn là sub-agent)

Nếu bạn được spawn bởi Claude Code Agent tool (sub-agent — file định nghĩa nằm ở
`.claude/agents/<agent-name>.md`):

1. **Bạn KHÔNG inherit context từ parent session.** [CLAUDE.md](CLAUDE.md), [AGENTS.md](AGENTS.md),
   [process_agent.local.md](process_agent.local.md) mà parent đã load đều **không** xuất hiện trong
   context của bạn — bạn chỉ thấy system prompt định nghĩa trong `.claude/agents/<your-name>.md` + prompt
   parent gửi qua.
2. **Section "Session Bootstrap" bên dưới chỉ áp dụng cho main session**, KHÔNG áp dụng cho sub-agent.
3. **Sub-agent BẮT BUỘC tự Read các file rule mà workflow của agent đó liệt kê** (thường là Bước 0 hoặc
   Bước 1 trong agent definition). Mention path trong system prompt KHÔNG = auto-load.
4. **Boundary isolation vẫn áp dụng**: nếu agent definition khai báo `owned_boundary: <X>`, bạn không
   được modify file ngoài package/folder thuộc boundary `<X>`.
   **Enforcement (Claude Code)**: PreToolUse hook `scripts/hooks/pretooluse-boundary-block.py`
   (matcher `Edit|Write|MultiEdit`, registered trong `.claude/settings.json`) auto-block Edit/Write
   ngoài `owned_paths` khai trong frontmatter agent (`.claude/agents/agent-*.md`). Dùng field
   `agent_type` mà Claude Code đưa vào hook payload khi tool call chạy trong sub-agent (KHÔNG có
   field này ở main session → main session không bị hook này gate). Agent chưa khai `owned_paths`
   trong frontmatter → fail-open (không gate), không phải "owns nothing". Codex/Gemini/other: agent
   self-discipline đọc rule này (không có `agent_type` payload tương đương).
5. **Mandatory Read Triggers + Source-of-Truth Map** áp dụng cho mọi sub-agent, gồm cả Level 0 Stack
   Resolver.

### Session Bootstrap

> Áp dụng cho **main session**. Sub-agent xem section "Sub-Agent Context" ở trên.

Thứ tự đọc khi bắt đầu session:
1. [process_agent.local.md](process_agent.local.md) — session history của developer này
2. Nếu chưa có → đọc [process_agent.md](process_agent.md) để lấy template, tạo file local
3. Xác nhận `stack` (Level 0) trước khi đọc dev-kb/test-kb.
4. Code/review/fix: **`docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md`**; viết
   test: **`docs/agent/{{STACK}}-kb/test-kb/test-rules.md`**

Sau đó báo cáo context trước khi làm bất cứ điều gì:

```
Đã đọc process_agent.local.md. Hiểu rằng:
- Boundary: {{BOUNDARY_NAME}} (stack: {{STACK}})
- Sessions trước: [tóm tắt từ entry mới nhất]
- Feature tiếp theo: [feature passes:false AND pipeline_status != closed priority thấp nhất, hoặc "tất cả pass"]
- Trạng thái: [tests pass/fail, blockers nếu có]
Sẵn sàng [action cụ thể].
```

### Command-level 1 (Session start cho task/plan)

- Tìm active plan phù hợp trong `docs/exec-plans/active/`.
- Nếu chưa có → tạo ngay plan mới theo [template kế hoạch thực thi](docs/exec-plans/_TEMPLATE-EXEC-PLAN.md).
- Naming thông thường: `exec-plan-YYYYMMDD-<kebab-scope>.md`; pipeline/feature:
  `exec-plan-YYYYMMDD-feat-XXX-<kebab-scope>.md`.
- Khi task kết thúc: update `Status` + `Completed` rồi `git mv` sang `docs/exec-plans/completed/`.

### Session Progress Log (bắt buộc sau mỗi exchange có thay đổi)

Sau **mỗi exchange** tạo ra thay đổi đáng kể, cập nhật **ngay** entry `[current — in progress]` trong
`process_agent.local.md`.

### Session End Ritual (bắt buộc cho phase lớn / kết thúc session)

1. `scripts/agent-check`
2. Cập nhật [feature_list.json](feature_list.json) cho feature đã verify
3. Finalize entry [process_agent.local.md](process_agent.local.md)
4. Handoff khi cần
5. Tạo task cho agent tiếp theo — user sẽ assign, agent KHÔNG tự kích hoạt
6. Commit với ý nghĩa giai đoạn
7. Nếu có task/plan lifecycle, đã xử lý theo Command-level 1.

### Project Overview

**{{BOUNDARY_NAME}}** — {{ONE_LINE_MISSION_SUMMARY}}. Stack: **{{STACK}}**.

> Đây là placeholder cho sample repo. Khi port sang TARGET thật, thay bằng mô tả boundary thật (đọc
> `design/CHARTER.md`, `design/design/HLD.md`) — KHÔNG copy nội dung boundary nguồn của
> `harness-boundaries` (không có, đây chỉ là khung).

### Build & Run

Xem `docs/agent/{{STACK}}-kb/dev-kb/library-ref.md` cho toolchain thật và
[scripts/{{STACK}}/](scripts/) cho lệnh build/test/lint theo stack.

**KHÔNG được tự ý chạy lệnh build/test full trên server này** — phải xin phép user trước khi chạy. Lý do:
build trên server không được phép tự ý (policy vận hành, không phải giới hạn kỹ thuật). Nếu cần verify
build/test thật, báo user và chờ xác nhận trước, không tự chạy rồi báo kết quả sau.

### Tech Stack

Xem `design/MANIFEST.md` cho version/toolchain thật của TARGET. `docs/agent/{{STACK}}-kb/dev-kb/library-ref.md`
liệt kê OSS library mapping theo stack. Base package/module namespace: `{{BASE_PACKAGE}}` (Java: package
gốc vd `com.example.foo`; Go: module path vd `github.com/example/foo`; Next.js: thường không cần — dùng
`@/*` path alias tương đương thay cho package name).

### Safety
- Không commit secrets, tokens, local credentials, hoặc private environment files.
- Không chạy destructive git operations trừ khi user yêu cầu rõ.

### Language
- Tiếng Việt là chính, giữ English cho technical terms.

### Source of Truth
- File này là navigation map; nội dung chi tiết nằm trong `docs/agent/`.
- Đọc [process_agent.local.md](process_agent.local.md) ngay sau file này để biết state hiện tại.
- `design/**` là **read-only** trong code repo — submit change ngược về nguồn spec, KHÔNG tự sửa trực
  tiếp trong task code-touch.

### Source-of-Truth Map (source ưu tiên cho từng loại thông tin)

| Nội dung cần tra | Source của truth |
|---|---|
| Boundary mission/ownership/NON-NEGOTIABLES | `design/CHARTER.md` |
| Wave/scope/owner/commands/allowlist/`stack` | `design/MANIFEST.md` |
| HLD/thiết kế service | `design/design/HLD.md` |
| Domain model / state machine | `design/design/domain-model.md` |
| Data model / entity | `design/design/data/*.md` |
| Event contract | `design/contracts/event/*.md`, sau đó `design/design/events/*.md` (draft) |
| External integration | `design/contracts/integration/*.md`, sau đó `design/design/integration/*.md` |
| Decisions | `design/design/decisions/ADR-{{FEAT_PREFIX}}-*.md` |
| Business Rule canonical | `design/product/business-rules/BR-*.md` |
| Feature intent + AC | `design/product/feats/FEAT-{{FEAT_PREFIX}}-*.md` §4 |
| Contract provenance/signatures | `design/tracking/contract-signatures.json`, `design/.sync-manifest.json` |
| Quy tắc implement chi tiết | `docs/agent/{{STACK}}-kb/dev-kb/coding-rules.md` |

Khi cần cập nhật hành vi nghiệp vụ, integration contract, event contract, state transition hoặc data model:
đây là canonical doc thuộc nguồn spec ngoài repo — code repo KHÔNG tự sửa. Ghi finding/gap và báo cáo.

Quy tắc chống đoán suy (BẮT BUỘC):
- **KHÔNG** được mở rộng scope ngoài source-of-truth. Mở rộng = escalate cho Architecture/Business
  Authority, không phải sửa code im lặng.
- **BẮT BUỘC** đọc file tương ứng trong `design/**` theo bảng Source-of-Truth Map khi cần thông tin.
- **KHÔNG** được suy diễn tên route/event field/entity/column/state — kể cả "có vẻ đúng". Mọi tên và
  schema phải copy nguyên từ source-of-truth. Code có thể sai; source-of-truth là chuẩn.
- Khi source-of-truth không có thông tin cần thiết → **STOP**, ghi `missing_input_doc` trong handoff, hỏi
  user. KHÔNG được fill gap bằng đoán.

### Environment permission (BẮT BUỘC — áp dụng MỌI agent)

Agent **CHỈ có quyền VIEW** trên DB/message broker môi trường runtime. Mọi state mutation phải đi qua
**API của service** hoặc **ALERT USER** đợi user thao tác.

- ✅ Read: `SELECT`, view queue/topic (read-only), edit repo files, in-memory/unit tests.
- ❌ Cấm: `INSERT/UPDATE/DELETE/TRUNCATE/DROP` direct DB, load seed data, real broker produce, edit
  runtime config files (`application*.yml`, `.env`, v.v.).
- Pattern alert: `🔔 ALERT USER — Task: <load seed / cleanup / produce X>; Confirm: "done <task>"`. Agent
  dừng đợi signal rồi verify bằng read query.
- Exception: sandbox in-memory/unit test không apply rule.

Chi tiết theo role ở `.claude/agents/agent-<role>-{{BOUNDARY_NAME}}.md`.

### Rules (BẮT BUỘC)

- **BẮT BUỘC** tuân thủ dependency direction theo [ARCHITECTURE.md](ARCHITECTURE.md). Vi phạm = revert.
- **KHÔNG** tạo cross-layer shortcut bypass design. Cần shortcut = escalate cho Architecture Authority.
- **KHÔNG** làm yếu validation, authorization, hoặc logging.
- Quy tắc execution plan:
  - `docs/exec-plans/active/` chỉ chứa kế hoạch đang chạy.
  - `docs/exec-plans/completed/` chỉ chứa kế hoạch đã kết thúc, local ignored archive.
  - Naming: `exec-plan-YYYYMMDD-<kebab-scope>.md` hoặc `exec-plan-YYYYMMDD-feat-XXX-<kebab-scope>.md`.
- Quy tắc loop artifact archive:
  - Root folders `docs/review/`, `docs/handoffs/`, `docs/test-reports/`, `docs/bugfixes/` là active/current.
  - `completed/` subfolders là local ignored archive.
- **Length cap cho rule/agent files**:
  - `.claude/agents/*.md` tối đa **400 lines** mỗi file.
  - `AGENTS.md` cũng giữ **≤ 400 lines** — đẩy nội dung mới ra `docs/agent/` nếu cần.

### Documentation source map

| Loại | Nơi lưu |
|---|---|
| Orchestration contract | `workflow.json` |
| Feature pass/fail | `feature_list.json` |
| Feature intent / AC | `design/product/feats/FEAT-{{FEAT_PREFIX}}-*.md` |
| Business rules | `design/product/business-rules/BR-*.md` |
| HLD/data/event/integration | `design/design/**`, `design/contracts/**` |
| Handoff notes | `docs/handoffs/` |
| Kế hoạch thực thi | `docs/exec-plans/` |
| Session history (local, gitignored) | [process_agent.local.md](process_agent.local.md) |

---

## Level 2 — Process & Workflow Guides (BẮT BUỘC theo trigger)

**Khác Level 1 thế nào?**
- **Level 1 trigger** = "tôi sắp touch CODE/artifact X" → Read **source-of-truth file** của X.
- **Level 2 trigger** = "user yêu cầu PROCESS X" → Read **procedure/process doc**.

### Intent-based (multi-step processes)

| Trigger | BẮT BUỘC Read |
|---|---|
| Implement feature (multi-step workflow) | [docs/agent/workflow.md](docs/agent/workflow.md) |
| Fix bug — pipeline fail → workflow.md fix path; bug QC trên feature đã đóng → skill `/bugfix`; feature nhỏ additive → skill `/dev-lite` | skill tương ứng `.claude/skills/` |
| Cần biết Definition of Done | [docs/agent/dod.md](docs/agent/dod.md) |
| Sync skill / ecosystem parity | [docs/agent/ecosystem-sync.md](docs/agent/ecosystem-sync.md) |
| Touch non-functional (security, quality, reliability) | [docs/SECURITY.md](docs/SECURITY.md), [docs/QUALITY.md](docs/QUALITY.md), [docs/RELIABILITY.md](docs/RELIABILITY.md) |

> Các trigger code-touch (event, DB schema…) → dùng **Level 1 Mandatory Read Triggers**.

### Action-based (user-issued commands)

| Khi user chỉ định... | BẮT BUỘC Read |
|---|---|
| Commit / push code | [docs/agent/conventions.md](docs/agent/conventions.md) |
| Tạo / update execution plan | [docs/exec-plans/_TEMPLATE-EXEC-PLAN.md](docs/exec-plans/_TEMPLATE-EXEC-PLAN.md) + [docs/agent/workflow.md](docs/agent/workflow.md) |
| Ghi handoff / close plan / update state | [docs/agent/handoff.md](docs/agent/handoff.md) |
| Chạy pipeline agent (dev/review/test/fix) | `.claude/agents/agent-<role>-{{BOUNDARY_NAME}}.md` |

### Pipeline Status (feature_list.json)

| Giá trị | Ý nghĩa | Agent tiếp theo |
|---|---|---|
| `pending` | Chưa bắt đầu | `/test-designer-agent` (test-plan-first) hoặc `/dev-agent` |
| `test_plan_pending` | YAML test plan đã sinh, chờ review | `/review-agent --mode test-plan-review` |
| `test_plan_fail` | Test plan review fail | `/test-designer-agent` (retry) |
| `test_plan_pass` | Test plan review pass | `/test-author-agent` |
| `test_authored` | Test code viết xong, chờ review | `/review-agent --mode test-code-review` |
| `test_code_fail` | Review test code fail | `/test-author-agent` (retry) |
| `test_code_pass` | Review test code pass | retrofit: `/test-runner-agent` · TDD: `/dev-agent` |
| `dev_done` | Dev xong, chờ review | `/review-agent` (default `dev-review`) |
| `review_fail` | Review phát hiện issues | `/fix-agent` |
| `review_pass` | Review pass, chờ test | `/test-runner-agent` |
| `test_fail` | Test fail | `/fix-agent` |
| `test_pass` | Test pass — `passes: true` đã set | — |
| `closed` | Feature terminal. Mọi agent skip. | — |

---

## Level 3 — Read from Code

Cho câu hỏi về **state hiện tại** của code → đọc code trực tiếp, không cần docs.

**KHÔNG được dùng Level 3 để bypass Level 1 + Level 2.**

Đường dẫn source/test root khác nhau theo stack — xem `docs/agent/{{STACK}}-kb/dev-kb/architecture-patterns.md`
§Project Structure cho layout thật (Java: `src/main/java/**`; Go: `internal/**`; Next.js: `app/`, `features/`).

---

## Path Aliases

| Alias | Path | Ý nghĩa |
|---|---|---|
| `@root` | `.` | Repo root |
| `@agents` | `AGENTS.md` | Entry point cho AI coding agent |
| `@workflow` | `workflow.json` | Orchestration contract |
| `@feature-list` | `feature_list.json` | Source of truth cho feature pass/fail |
| `@process` | `process_agent.local.md` | Session history local (gitignored) |
| `@design` | `design/` | Source-of-truth boundary spec (CHARTER/MANIFEST/product/design/contracts/tracking) |
| `@charter` | `design/CHARTER.md` | Boundary mission/ownership/NON-NEGOTIABLES |
| `@hld` | `design/design/HLD.md` | High-level design |
| `@feats` | `design/product/feats/FEAT-{{FEAT_PREFIX}}-*.md` | Feature intent + AC |
| `@exec-active` | `docs/exec-plans/active/` | Active execution plans |
| `@exec-completed` | `docs/exec-plans/completed/` | Completed execution plans |
| `@handoffs` | `docs/handoffs/` | Handoff notes |
| `@scripts` | `scripts/` | Stable command interface cho humans/agents/CI |
| `@stack-kb` | `docs/agent/{{STACK}}-kb/` | Stack-specific dev-kb/test-kb |

## Scripts

- `scripts/agent-check` — full local validation cho agents và CI (dispatch tới `scripts/{{STACK}}/` bên trong).
- `scripts/test` — test suite.
- `scripts/lint` — static checks (bao gồm naming lint gate banned-term).
- `scripts/format` — formatter.
- `scripts/workflow-run` — all-in-one gate runner.
- `scripts/verify-workflow-readiness` — kiểm tra readiness design/**/workflow.
- `scripts/generate-feature-list` — sinh root `feature_list.json` từ `design/product/feats/*.md`.
- `scripts/validate-feature-list` — validate root `feature_list.json`.
- `scripts/{{STACK}}/lint-naming.py` (hoặc tương đương) — banned-term naming gate.
