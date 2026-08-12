# PORT-GUIDE.md — Port harness từ `harness-boundaries` sang TARGET boundary thật

> Dán toàn bộ phần trong khối dưới đây vào một session Claude Code/Codex mở tại project hoặc boundary
> đích. Điền `SOURCE` / `TARGET` / `STACK` trước khi chạy.
>
> **Điều kiện tiên quyết:** đây là prompt PORT, không phải spec xây harness từ đầu. Nó mô tả phải port và
> adapt như thế nào; implementation thật của agents, skills, scripts, hooks, rules và templates phải đọc
> từ `SOURCE`. Máy chạy prompt phải đọc được cả `SOURCE` và `TARGET`.
>
> **Khác biệt quan trọng nhất so với các lần port trước (Java từ `tuf-rating-service`)**: `SOURCE` lần
> này (`harness-boundaries`) là **sample đa-stack tự thân**, không phải 1 boundary thật có business
> content cần lọc bỏ. Không có "SOURCE business content" nào cần skip — toàn bộ nội dung generic +
> `{stack}-kb/` trong `harness-boundaries` ĐÃ được thiết kế để port. Việc BẮT BUỘC là: (1) xác định đúng
> `stack` của TARGET trước khi chọn `{stack}-kb/` nào làm nguồn, (2) nếu TARGET dùng Golang/Next.js, đọc
> kỹ mục "Nếu port target dùng Golang/Next.js" ở cuối file này TRƯỚC khi bắt đầu — 2 stack đó CHƯA có port
> thật nào kiểm chứng.

---

```text
SOURCE = /home/edu_admin/ACN/kiennt/agentic-development/learn-adlc/learn-adlc-boundaries/harness-boundaries
TARGET = <đường dẫn project hoặc boundary cần cập nhật — repo bạn đang mở>
STACK  = <java | golang | nextjs — xác định ở Bước 0.x TRƯỚC khi làm bất cứ việc gì khác>

Bạn đang làm việc tại TARGET. Nhiệm vụ: port hoàn chỉnh kiến trúc coding harness từ SOURCE sang
TARGET, KHÔNG mang theo business content của bất kỳ target Java nào đã dùng để đúc kết SOURCE
(api-messaging-gen-service/messaging-push-service/report-service — các tên này chỉ xuất hiện trong
SOURCE ở phần history/attribution, KHÔNG phải business của TARGET), KHÔNG rewrite tài liệu design của
TARGET, KHÔNG sửa application behavior.

## Bối cảnh — vì sao có việc này

SOURCE là 1 sample đa-stack (Java/Golang/Next.js) tổng hợp từ 3 lần port harness Java thật + thiết kế
mới cho Golang/Next.js, với các lớp enforcement:

- session bootstrap và resumable progress log;
- mandatory-read triggers theo artifact, gồm Level 0 Stack Resolver (`AGENTS.md` — xác định `stack`
  trước khi đọc dev-kb/test-kb);
- source-of-truth hierarchy và STOP rule chống đoán schema/behavior;
- feature pipeline test-plan-first → test-author → dev → review → test → fix → closeout;
- role/boundary-specific agents (9 role: dev/fix/review/test-runner/test-designer/test-author/
  checklist-author/checklist-critic/testplan-critic) và dispatch guard evidence-based;
- skills canonical trên `.claude/` và mirror sang `.agents/` (21 skill);
- coding rules theo stack (`docs/agent/{stack}-kb/`) + naming-lint gate thật (không chỉ doc);
- execution plans, handoffs, review/test/bugfix loop artifacts;
- feature/workflow validation, doc lifecycle, stable test/lint/format commands;
- CR/knowledge registry schema (`docs/knowledge.yaml`, `docs/change-requests/cr-registry.yaml`);
- runtime environment view-only policy.

TARGET có product/HLD/contracts theo topology ADLC riêng (thường khác SOURCE). Vì vậy không được copy
bất kỳ nội dung `design/**` nào của SOURCE (SOURCE có `design/**` rỗng — chỉ `.gitkeep` — nên rủi ro
này thấp hơn khi port từ SOURCE gốc `tuf-rating-service`, nhưng vẫn phải verify). Thay vào đó phải adapt
mọi resolver của harness để đọc trực tiếp:

  TARGET/design/CHARTER.md
  TARGET/design/MANIFEST.md
  TARGET/design/product/**
  TARGET/design/design/**
  TARGET/design/contracts/**
  TARGET/design/tracking/**

Mục tiêu là giữ nguyên năng lực enforcement của harness, thay context resolver; không tạo hai
source-of-truth và không làm TARGET mang danh tính của SOURCE hay của bất kỳ target Java nào đã đúc kết
nên SOURCE.

## Nguyên tắc bất biến

1. SOURCE là source của process/tooling/rules generic, KHÔNG phải source nghiệp vụ TARGET.
2. `TARGET/design/**` là read-only trong task port harness này.
3. Không copy production code, test code, migrations, runtime config hoặc feature data của SOURCE
   (SOURCE có `examples/{stack}-skeleton/` — đây là skeleton mẫu KHÔNG business code, có thể dùng làm
   điểm khởi đầu NẾU TARGET chưa có project code nào, nhưng đây là quyết định riêng cần user xác nhận,
   KHÔNG tự động copy).
4. Không overwrite file TARGET đang có. Collision phải diff, merge và giữ target-owned content.
5. Không đoán boundary code, package/module name, ngôn ngữ version, build tool, feature prefix, port,
   schema, topic hoặc command. Mọi giá trị phải có evidence `file:line` từ TARGET.
6. Không làm yếu security, validation, authorization, logging, hook, CI hoặc boundary isolation.
7. Không trực tiếp mutate DB/message broker/runtime; không deploy; không dùng destructive Git.
8. Không commit/push cho tới bước cuối và chỉ khi user cho phép rõ.
9. Không tuyên bố hoàn tất chỉ vì đủ file; enforcement phải chạy và negative test phải block thật.
10. Khi policy SOURCE xung đột policy TARGET/parent ADLC: STOP và báo cáo, không tự chọn im lặng.
11. **MỚI so với lần port Java trước**: nếu `STACK` = `golang` hoặc `nextjs`, KHÔNG copy mù nội dung
    `{stack}-kb/` như đã làm được với `java-kb/` (Java có 3 lần port thật làm bằng chứng — Golang/Next.js
    thì KHÔNG). Đối chiếu kỹ hơn, tự verify từng OSS lib mapping/pattern còn đúng thời điểm port, và ghi
    lại kết quả kiểm chứng đầu tiên (xem mục cuối file này).

## Bước 0 — Khảo sát trước khi đụng vào gì

KHÔNG copy mù. Phase này chỉ đọc.

### 0.1 Resolve input và repo state

Resolve `SOURCE`/`TARGET` thành canonical absolute path. STOP nếu:

- một biến chưa điền hoặc path không tồn tại;
- SOURCE và TARGET trùng nhau;
- TARGET không phải worktree/project root hợp lệ;
- symlink làm target cuối thoát khỏi phạm vi hai path đã khai.

Chạy:

    git -C "$SOURCE" status --short
    git -C "$TARGET" status --short
    git -C "$SOURCE" rev-parse --show-toplevel
    git -C "$TARGET" rev-parse --show-toplevel

Ghi dirty files của TARGET và tuyệt đối không đụng thay đổi user không liên quan.

### 0.2 So cây file dạng rút gọn

Chạy từ TARGET, thay placeholder bằng path thật:

    diff -rq "$SOURCE" "$TARGET" \
      -x .git -x .DS_Store -x __pycache__ -x .gradle -x build -x out -x node_modules -x .next \
      | sed "s|$SOURCE/||g; s|$TARGET/||g; s|Files ||; s| and .*differ|  [KHÁC]|; s|^Only in |CHỈ CÓ Ở |"

Phân loại từng khác biệt:

- `(a) HARNESS_PORT` — agents, skills, rules, scripts, hooks, state/templates cần port;
- `(b) SOURCE_SAMPLE_SKIP` — nội dung chỉ có ý nghĩa trong SOURCE tự thân (`PORT-GUIDE.md` này,
  `BUILD-PROGRESS.md`, `harness-boundaries-build-report.md`, `README.md` mô tả SOURCE là sample), không
  port nguyên văn — TARGET viết `README.md` riêng mô tả chính nó;
- `(c) TARGET_OWNED_KEEP` — design/code/config/policy riêng của TARGET, giữ nguyên;
- `(d) TARGET_ADAPT` — harness cần có nhưng phải adapt tên/path/convention của TARGET;
- `(e) NEEDS_CONFIRMATION` — collision hoặc authority chưa rõ.

### 0.3 Đọc policy và lifecycle thật

Đọc đầy đủ file tồn tại và các file chúng trỏ tới:

    SOURCE/AGENTS.md
    SOURCE/CLAUDE.md
    SOURCE/process_agent.md
    SOURCE/workflow.json
    TARGET/AGENTS.md
    TARGET/CLAUDE.md
    TARGET/ADLC.md
    TARGET/README.md
    TARGET/design/CHARTER.md
    TARGET/design/MANIFEST.md
    TARGET/design/design/HLD.md

Nếu TARGET đã có `process_agent.local.md`, `workflow.json`, `feature_list.json`, active execution plan,
handoff/review/test report hoặc pipeline đang dở: ghi state hiện tại và chuẩn bị migration, không reset
về template.

### 0.x — MỚI: Xác định `stack` của TARGET (BẮT BUỘC, làm TRƯỚC Bước 0.4)

Đây là bước mới so với prompt port Java gốc — SOURCE lần này đa-stack nên phải khoá đúng `{stack}-kb/`
nguồn trước khi làm bất cứ việc gì khác chạm tới coding rules.

1. Đọc `TARGET/design/MANIFEST.md` tìm field `stack` (nếu TARGET đã dùng convention này từ 1 lần port
   trước) — nếu có và hợp lệ (`java|golang|nextjs`), dùng giá trị đó, ghi evidence `file:line`.
2. Nếu chưa có field `stack` khai báo:
   - Detect từ build file thật: `build.gradle`/`build.gradle.kts`/`pom.xml` → `java`; `go.mod` → `golang`;
     `package.json` với dependency `next` → `nextjs`.
   - Nếu detect được, XÁC NHẬN LẠI với user trước khi tiến tiếp (không tự quyết âm thầm) — vì đây là
     quyết định định tuyến toàn bộ phần còn lại của port.
   - Nếu KHÔNG detect được (TARGET chưa có code, project mới hoàn toàn): **STOP, hỏi user chọn stack rõ
     ràng** trước khi làm bất cứ việc gì. KHÔNG đoán, KHÔNG mặc định `java` chỉ vì đó là stack có 3 lần
     port thật.
3. Sau khi xác định, ghi `stack: <value>` vào `TARGET/design/MANIFEST.md` (nếu TARGET cho phép sửa
   MANIFEST — nếu MANIFEST là canonical doc ngoài quyền code-repo, escalate thay vì tự sửa) hoặc
   `TARGET/workflow.json` field `stack` (nếu đây là điểm ghi hợp lệ theo policy TARGET).
4. Từ đây, mọi tham chiếu `docs/agent/dev-kb/**`/`docs/agent/test-kb/**` trong các bước sau PHẢI hiểu là
   `SOURCE/docs/agent/{stack}-kb/dev-kb/**` / `SOURCE/docs/agent/{stack}-kb/test-kb/**` — port sang
   `TARGET/docs/agent/dev-kb/**` / `TARGET/docs/agent/test-kb/**` (TARGET là 1 boundary single-stack thật,
   KHÔNG cần giữ cấu trúc đa-stack `{stack}-kb/` của SOURCE — đó là đặc thù riêng của SOURCE làm sample).

> **Nếu STACK = golang hoặc nextjs**: đọc `SOURCE/docs/agent/{stack}-kb/README.md` NGAY BÂY GIỜ — file đó
> cảnh báo rõ đây là thiết kế mới chưa qua port thật, và có checklist riêng phải làm khi port lần đầu.

### 0.4 Inventory design topology của TARGET

Chạy:

    rg --files "$TARGET/design/product" "$TARGET/design/design" \
      "$TARGET/design/contracts" "$TARGET/design/tracking" 2>/dev/null | sort

Lập resolver theo vai trò:

| Vai trò cần đọc | Candidate canonical tại TARGET |
|---|---|
| Boundary mission/ownership/non-negotiables | `design/CHARTER.md` |
| Wave/scope/owner/commands/allowlist/`stack` | `design/MANIFEST.md` |
| Epic, feature, acceptance context | `design/product/epics/*.md`, `design/product/feats/*.md` |
| Business rules | `design/product/business-rules/*.md` |
| HLD và service flow | `design/design/HLD.md` |
| Domain model/aggregate/state | `design/design/domain-model.md`, `design/design/workflows/*.md` |
| REST/API contract | `design/contracts/api/*.md`, sau đó `design/design/api/*.md` |
| Event/message contract | `design/contracts/event/*.md`, sau đó `design/design/integration/*.md` |
| External integration | `design/contracts/integration/*.md`, sau đó `design/design/integration/*.md` |
| Data contract/model | `design/contracts/data/*.md`, sau đó `design/design/data/*.md`, rồi migration TARGET |
| Decisions | `design/design/decisions/*.md` và decision tracking hiện hữu |
| Contract provenance/signatures | `design/tracking/*` nếu có |

Không bắt mọi optional folder phải tồn tại. Missing chỉ block khi feature/action đang làm cần đúng
artifact đó. Contract kind khác bảng phải được discover và giữ.

### 0.5 Convention ID và boundary thật

Từ file thật, ghi evidence cho:

- boundary name, boundary code/prefix;
- feature IDs và min/max độ dài prefix;
- business-rule IDs;
- test-case naming hiện có;
- agent boundary suffix/convention;
- owned paths/deny paths;
- parent/sibling policy paths.

Lệnh gợi ý:

    rg -n '^id:|^boundary:|FEAT-[A-Z0-9-]+|BR-[A-Z0-9-]+' \
      "$TARGET/design/CHARTER.md" "$TARGET/design/MANIFEST.md" \
      "$TARGET/design/product" 2>/dev/null

Không derive prefix chỉ từ tên folder nếu artifact đã khai prefix khác — bài học từ 1 lần port Java
trước: basename repo (`report-service`) KHÔNG khớp FEAT prefix thật (`FEAT-REPORT-EXTEND-`), và
`messaging-push-service` gặp bug dispatch hook vì regex giả định boundary luôn 1 từ không gạch ngang.
`scripts/hooks/check_agent_dispatch.py` trong SOURCE đã tự sửa bug này (evidence-based dirname resolution
dùng tên thư mục TARGET thật + derive FEAT-prefix từ `feature_list.json`/`design/product/feats/*.md`) —
verify lại hook này hoạt động đúng với boundary name thật của TARGET (đặc biệt nếu có dấu gạch ngang).

### 0.6 Build/toolchain facts (theo STACK đã xác định ở 0.x)

Detect từ TARGET theo đúng stack, KHÔNG mặc định:

**Nếu STACK=java:**

    find "$TARGET" -maxdepth 2 -type f \
      \( -name 'build.gradle' -o -name 'build.gradle.kts' -o -name 'settings.gradle' \
         -o -name 'settings.gradle.kts' -o -name 'pom.xml' \) -print
    find "$TARGET" -maxdepth 5 -type d \
      \( -path '*/src/main/java' -o -path '*/src/test/java' \) -print
    rg -n 'JavaVersion|sourceCompatibility|jvmToolchain|<maven.compiler.release>' \
      "$TARGET" -g 'build.gradle*' -g 'pom.xml' 2>/dev/null

**Nếu STACK=golang:**

    find "$TARGET" -maxdepth 2 -type f -name 'go.mod' -print
    rg -n '^go \d' "$TARGET/go.mod" 2>/dev/null
    find "$TARGET" -maxdepth 3 -type d -name 'internal' -print

**Nếu STACK=nextjs:**

    find "$TARGET" -maxdepth 2 -type f -name 'package.json' -print
    rg -n '"next":|"react":|"typescript":' "$TARGET/package.json" 2>/dev/null
    find "$TARGET" -maxdepth 2 -type d -name 'app' -print

Ghi version, toolchain, wrapper, modules, base package/module name, build/test/lint/format commands và
evidence `file:line`. Nếu TARGET chưa phải project đúng stack hoặc không có build command:
`NEEDS_CONFIRMATION`; không scaffold hay convert application (trừ khi user xác nhận rõ dùng
`SOURCE/examples/{stack}-skeleton/` làm điểm khởi đầu — quyết định riêng, ghi rõ trong scope report).

### 0.7 Inventory enforcement SOURCE và TARGET

Inventory cả hidden files:

    rg --files -uu "$SOURCE/.claude" "$SOURCE/.agents" "$SOURCE/docs/agent" \
      "$SOURCE/scripts" 2>/dev/null | sort
    rg --files -uu "$TARGET/.claude" "$TARGET/.agents" "$TARGET/docs/agent" \
      "$TARGET/scripts" 2>/dev/null | sort

Với hooks/settings:

    find "$SOURCE/scripts/hooks" "$TARGET/scripts/hooks" -type f 2>/dev/null | sort
    rg -n 'exit\(|sys\.exit|return [0-9]|hooks|command' \
      "$SOURCE/.claude/settings.json" "$TARGET/.claude/settings.json" \
      "$SOURCE/scripts/hooks" "$TARGET/scripts/hooks" 2>/dev/null

Đừng chỉ tin docstring. Xác định contract allow/block thật của từng hook theo runtime đang dùng. Với
Claude PreToolUse, verify block path trả đúng exit code mà runtime công nhận là block; stderr-only
không được tính là enforcement.

### 0.8 Scope report bắt buộc

Tạo `TARGET/harness-port-scope-report.md`, `status: DISCOVERY`, gồm:

1. Source/target canonical paths + Git state + **`stack` đã xác định ở Bước 0.x + evidence**.
2. Target facts với evidence `file:line`.
3. Design role resolver.
4. File action matrix:

| Source | Target | Type | Action | Adaptation | Status | Evidence/reason |
|---|---|---|---|---|---|---|

Action chỉ nhận:

    COPY_GENERIC
    ADAPT_PATHS
    MERGE_SAFE
    GENERATE_TARGET_STATE
    KEEP_TARGET
    SKIP_SOURCE_SAMPLE
    SKIP_RUNTIME_SECRET
    NEEDS_CONFIRMATION

5. Collision/policy conflict matrix.
6. Source-specific token matrix (xem Bước 4g — token cần grep đã đổi so với lần port từ `tuf-rating-service`).
7. Planned verification commands cụ thể theo STACK.

**DỪNG LẠI báo cáo cho user nếu**:

- TARGET đã có harness/pipeline state cần migrate;
- active plan/wave/feature đang dở;
- target policy xung đột source harness;
- target có file cùng tên nhưng khác owner/semantics;
- toolchain/build facts hoặc boundary/ID convention chưa xác định;
- `stack` không xác định được và user chưa xác nhận;
- cần overwrite/delete/rename hoặc đổi CI;
- SOURCE/TARGET dirty changes overlap file sẽ touch.

Những trường hợp trên cần quyết định migration trước; không chỉ copy file.

## Bước 1 — Khóa source-of-truth resolver trước mọi port khác

Thiết lập mapping canonical trong policy/workflow/scripts TARGET:

    product_root      = design/product
    architecture_root = design/design
    contracts_root    = design/contracts
    boundary_charter  = design/CHARTER.md
    boundary_manifest = design/MANIFEST.md
    design_tracking   = design/tracking
    stack             = <giá trị đã khoá ở Bước 0.x>

Không tạo `docs/architecture` hoặc `docs/product-specs` để tương thích ngược (layout cũ của
`tuf-rating-service`, không áp dụng ADLC hiện tại). Thay mọi mandatory-read trigger của SOURCE bằng role
resolver:

- REST/API endpoint → API contract + API design TARGET;
- service/use case → HLD TARGET;
- state transition → domain model + workflow TARGET;
- event/message → event contract + integration design TARGET;
- DB/entity/migration → data contract/design + migration TARGET;
- business behavior/AC → target business rule + feature artifact;
- architecture decision → target decision artifacts/policy;
- code/test rules → harness KB được port dưới `docs/agent/dev-kb/`/`docs/agent/test-kb/` (từ
  `SOURCE/docs/agent/{stack}-kb/`).

Source priority mặc định:

1. target/parent `AGENTS.md`, `CLAUDE.md`, `ADLC.md`;
2. `design/CHARTER.md` + `design/MANIFEST.md`;
3. ratified/signed `design/contracts/**`;
4. `design/design/**`;
5. `design/product/**` theo authority/status ghi trong artifact;
6. code là implemented state, không override canonical docs;
7. SOURCE harness chỉ cung cấp process/tooling generic.

Verify ngay: mọi path resolver đều tồn tại hoặc được đánh dấu optional có điều kiện; không resolver nào
trỏ về `SOURCE` (kể cả sample content của SOURCE, không chỉ business content).

## Bước 2 — Port nguyên văn phần generic đã chứng minh không chứa context SOURCE

Không mặc định file nào generic chỉ vì tên có vẻ generic. Trước khi copy, scan nội dung và link. Chỉ
`COPY_GENERIC` khi file không chứa path, ID, module/package name, boundary name, port, feature state hoặc
sample-specific content của SOURCE.

Candidate thường có thể copy nguyên văn sau audit (đây là 5 file "generic, stack-agnostic" ở
`SOURCE/docs/agent/` gốc — KHÔNG nằm trong `{stack}-kb/`):

    docs/agent/conventions.md
    docs/agent/dod.md
    docs/agent/ecosystem-sync.md
    docs/agent/handoff.md
    docs/agent/workflow.md
    docs/exec-plans/_TEMPLATE-EXEC-PLAN.md
    docs/handoffs/_TEMPLATE-HANDOFF.md
    docs/review/_TEMPLATE-CHECKLIST.yaml
    docs/test-cases/_TEMPLATE-TC.yaml
    docs/test-cases/_TEMPLATE-SCOPE.yaml
    process_agent.md

Java knowledge/template files dưới `SOURCE/docs/agent/{stack}-kb/` (thay `{stack}` bằng giá trị đã khoá)
thường generic nhưng vẫn phải scan, port sang `TARGET/docs/agent/dev-kb/`, `TARGET/docs/agent/test-kb/`
(bỏ prefix `{stack}-kb/` — TARGET single-stack không cần):

    docs/agent/{stack}-kb/dev-kb/architecture-patterns.md
    docs/agent/{stack}-kb/dev-kb/entity-rules.md
    docs/agent/{stack}-kb/dev-kb/coding-rules.md
    docs/agent/{stack}-kb/dev-kb/naming-rules.md
    docs/agent/{stack}-kb/dev-kb/library-ref.md
    docs/agent/{stack}-kb/dev-kb/templates/**
    docs/agent/{stack}-kb/test-kb/**

Scaffold loop directories và `.gitkeep` nếu thiếu:

    docs/exec-plans/active/
    docs/exec-plans/completed/
    docs/handoffs/completed/
    docs/review/completed/
    docs/test-reports/completed/
    docs/bugfixes/completed/
    docs/test-cases/completed/
    docs/change-requests/
    docs/decisions/

Không copy nội dung active/current/completed loop docs của SOURCE (SOURCE không có history thật —
`.gitkeep` only — nên rủi ro này thấp, nhưng vẫn verify).

Sau mỗi batch copy:

- grep token SOURCE trên file vừa copy → phải rỗng (xem danh sách token Bước 4g);
- kiểm tra Markdown links relative đều resolve;
- giữ executable bit với script nếu batch có executable;
- ghi hash/source revision trong scope report, không chèn absolute SOURCE path vào harness TARGET.

## Bước 3 — Port có sửa, giữ nguyên phần thuộc TARGET

Với mỗi nhóm dưới đây: diff SOURCE vs TARGET, áp logic/enforcement của SOURCE, giữ target-owned facts,
target policy và target design topology.

### 3.1 Root/navigation/session

    AGENTS.md
    CLAUDE.md
    ARCHITECTURE.md
    README.md
    process_agent.md
    .gitignore

Yêu cầu:

- `AGENTS.md` giữ nguyên Level 0 (Stack Resolver — nhưng vì TARGET single-stack, có thể đơn giản hoá:
  ghi thẳng `stack: <value>` cố định thay vì `{{STACK}}` placeholder, hoặc giữ nguyên cấu trúc placeholder
  nếu muốn TARGET tự vẫn linh hoạt — quyết định tuỳ policy TARGET, ghi rõ trong scope report) + Level 1/2/3,
  mandatory reads, STOP rules, source hierarchy, boundary dispatch, environment safety và lifecycle.
- Không copy Project Overview của SOURCE (SOURCE không có overview thật — chỉ placeholder — nên rủi ro
  thấp, nhưng verify không sót placeholder `{{...}}` chưa điền).
- `CLAUDE.md` forward về canonical policy và commands; không tạo policy thứ hai lệch.
- `ARCHITECTURE.md` chỉ trỏ sang target design; không rewrite HLD.
- `process_agent.local.md` là local/gitignored; không copy session history SOURCE.
- Merge `.gitignore`; không overwrite target ignores. SOURCE `.gitignore` có pattern cho cả 3 stack
  (Java/Go/Next.js) — chỉ giữ pattern liên quan `STACK` thật của TARGET nếu muốn gọn, hoặc giữ cả 3 nếu
  không gây hại (an toàn hơn, không cần xoá).

### 3.2 Workflow và feature state

    workflow.json
    feature_list.json
    docs/agent/workflow.md
    docs/agent/dod.md
    docs/agent/handoff.md
    docs/agent/conventions.md
    docs/agent/ecosystem-sync.md

Yêu cầu:

- Giữ pipeline status semantics đang được source agents thực thi.
- Rewrite canonical paths theo Bước 1. `workflow.json` field `stack` set giá trị thật (không giữ
  `{{STACK}}` placeholder trong file production).
- Rewrite agent names theo boundary suffix TARGET.
- Nếu TARGET có feature files đủ evidence: generate feature state từ `design/product/feats/*.md`; nếu
  chưa đủ, tạo schema-valid empty/pending state có `generated_from` target thật.
- Nếu TARGET đã có feature/workflow state: migrate tại chỗ, không reset pass/status.

### 3.3 Agents

    .claude/agents/agent-*.md
    .agents/agents/agent-*.md

Port đầy đủ 9 role tương ứng SOURCE (SOURCE đã bù đủ 3 role mà các lần port Java trước thiếu — không lặp
lại gap đó):

    dev
    fix
    review
    test runner
    test designer
    test author
    checklist author
    checklist critic
    testplan critic

Adapt:

- agent filename/suffix theo boundary TARGET;
- owned boundary và owned paths;
- production/test path ownership (theo STACK — `src/main/java` cho Java, `internal/` cho Go, `app/`+
  `features/`+`lib/` cho Next.js);
- target artifact resolver;
- feature/TC/BR prefixes;
- build/test/lint commands theo STACK (xem `scripts/{stack}/` của SOURCE làm reference — nhưng port
  sang `TARGET/scripts/` KHÔNG giữ prefix `{stack}/` vì TARGET single-stack);
- runtime view-only restrictions;
- sub-agent mandatory self-load.

Không dùng `general-purpose` cho code-touch boundary task. Dispatch hook phải discover được đúng agent
files sau rename. Mirror frontmatter phải giữ ecosystem-specific tools/model; không copy mù Claude
frontmatter sang Codex.

### 3.4 Skills

    .claude/skills/**
    .agents/skills/**

Port toàn bộ 21 skill có trong SOURCE.

Với từng skill:

- thay source doc paths bằng target design resolver;
- rewrite agent/boundary names;
- giữ STOP gates và ownership boundaries;
- cập nhật relative links sau khi mirror;
- **`api-spec-generator`**: giữ tinh thần đã re-scope (detect-missing-contract + escalate, KHÔNG tự
  generate API-SPEC — contract phải ratified từ architect, không phải code-repo-generated) TRỪ KHI
  TARGET không có API công khai nào (event-driven only) → SKIP với lý do ghi rõ trong SKILL.md;
- **`change-request-creator`/`change-request-implementer`**: SOURCE đã port sẵn CR/knowledge registry
  schema (`docs/knowledge.yaml`, `docs/change-requests/cr-registry.yaml`) — khác các lần port Java trước
  (registry chưa bootstrap, phải SKIP). Nếu TARGET dùng registry này, 2 skill áp dụng bình thường; nếu
  TARGET có registry riêng khác, adapt theo TARGET; nếu TARGET không muốn dùng registry, ghi rõ
  `SKIP_SOURCE_SAMPLE` với lý do;
- **`init-harness-base`**: N/A cho chính TARGET sau khi port xong (đã init) — giữ làm reference, không
  chạy lại trừ khi TARGET fork tiếp 1 boundary mới khác;
- không port skill không áp dụng nếu source file tự khai hard dependency mà TARGET không có; phải ghi
  `SKIP_SOURCE_SAMPLE`, không bỏ im lặng.

### 3.5 Coding/test KB và NFR

    docs/agent/dev-kb/**        (từ SOURCE/docs/agent/{stack}-kb/dev-kb/**)
    docs/agent/test-kb/**       (từ SOURCE/docs/agent/{stack}-kb/test-kb/**)
    docs/QUALITY.md
    docs/SECURITY.md
    docs/RELIABILITY.md

Giữ nguyên tinh thần architecture/coding/testing rules generic theo STACK. Adapt:

- module/package names;
- build/test commands;
- source-of-truth links;
- rule examples (SOURCE đã dùng ví dụ trung lập, không dính business thật — nhưng vẫn nên thay bằng ví
  dụ gần với domain TARGET nếu muốn dễ đọc hơn cho team, không bắt buộc);
- framework/library assumptions không tồn tại tại TARGET — verify lại version thật, đặc biệt nếu
  STACK=golang/nextjs (chưa qua port thật, xem cảnh báo cuối file).

Không làm yếu rule chỉ để code TARGET hiện tại pass. Conflict giữa code hiện tại và canonical rule phải
report; không refactor code trong task harness.

### 3.6 Scripts, hooks và settings

Inventory truth là `SOURCE/scripts/**` + `SOURCE/.claude/settings.json`, không chỉ danh sách tay.
Candidate cần port/adapt gồm:

    scripts/agent-check
    scripts/test
    scripts/lint
    scripts/format
    scripts/sync-skills
    scripts/check-doc-lifecycle
    scripts/generate-feature-list
    scripts/render-test-plan.sh
    scripts/validate-feature-list
    scripts/verify-workflow-readiness
    scripts/workflow-run
    scripts/hooks/check_agent_dispatch.py
    scripts/{stack}/lint-naming.py        (theo STACK đã khoá — port sang scripts/lint-naming.py hoặc giữ
                                            sub-folder nếu TARGET dự tính đa-stack tương lai)
    scripts/{stack}/check-test-coverage.sh  (nếu STACK=java — SOURCE có sẵn, verified positive+negative)
    .claude/settings.json

Yêu cầu:

- không require `docs/architecture/**`/`docs/product-specs/**` tại TARGET;
- validate target `design/**` resolver;
- dùng wrapper/build commands TARGET thật theo STACK;
- không hardcode boundary name/prefix của bất kỳ target Java nào đã đúc kết nên SOURCE;
- fail-fast với error actionable;
- quote paths an toàn;
- không ghi ngoài TARGET;
- không require undeclared CLI như `jq`/`yq`; nếu cần tool phải preflight rõ;
- settings đăng ký đúng hook, mọi command trỏ file có thật;
- block branch của hook phải trả đúng exit semantics runtime;
- positive path allow và negative path block phải được test thật (không chỉ dựa vào SOURCE đã test —
  TARGET có agent filenames khác, phải re-test).

### 3.7 Loop lifecycle, CR/decision và templates

Port schema/template/process, không copy lịch sử SOURCE:

    docs/change-requests/**
    docs/decisions/**
    docs/exec-plans/**
    docs/handoffs/**
    docs/review/**
    docs/test-cases/**
    docs/test-reports/**
    docs/bugfixes/**
    docs/knowledge.yaml            (schema-valid empty state đã có sẵn ở SOURCE)

Giữ active/current vs completed archive và round-versioning. Không overwrite loop artifact TARGET đang
có. Knowledge/CR registry: SOURCE đã cung cấp schema-valid empty state (không node nào) — port thẳng,
KHÔNG cần strip content như khi port từ `tuf-rating-service` gốc (SOURCE đã làm sẵn việc đó).

### 3.8 CI

Chỉ port/merge CI job phục vụ harness validation khi user đã approve CI change. Giữ pipeline TARGET.
Không đổi dependency version, runtime deployment hoặc build behavior chỉ để `agent-check` xanh.

## Bước 4 — Adapt cho TARGET (BẮT BUỘC, đừng bỏ qua)

Đây là chỗ port máy móc sẽ hỏng.

### 4a. Design resolver

Grep toàn harness TARGET cho:

    docs/architecture
    docs/product-spec
    harness-boundaries
    api-messaging-gen-service
    messaging-push-service
    report-service
    tuf-rating-service

Mọi runtime/process reference phải chuyển sang role mapping Bước 1. Không global replace một path thành
một file duy nhất vì API/event/data/workflow có nguồn khác nhau.

Verify bằng một artifact thật cho từng role có trong TARGET. Missing optional role phải cho message
`missing_input_doc` khi action tương ứng được trigger, không làm toàn harness fail lúc idle.

### 4b. Boundary, ID và agent routing

Dùng facts Bước 0.5 để adapt đồng bộ:

- `FEAT-<PREFIX>-...`, `BR-<PREFIX>-...`, `TC-FEAT-<PREFIX>-...`;
- agent filenames, workflow agent values và dispatch hook;
- boundary signal trong path/module/package;
- feature-list/test-case validators;
- examples trong agents, skills và templates.

Regex không được cố định độ dài prefix. Nếu TARGET có wave-scoped ID, support chính convention thật.
Verify bằng IDs thật của TARGET, gồm shortest/longest; không dùng example tự bịa.

### 4c. Build/toolchain commands (theo STACK)

Adapt `scripts/test`, `lint`, `format`, `agent-check`, agent commands và docs theo build facts Bước 0.6:

- **Java**: Gradle wrapper hay Maven wrapper; single/multi-module; Java version/toolchain.
- **Golang**: `go.mod` version; module layout single hay multi-module; `golangci-lint` có sẵn hay không.
- **Next.js**: package manager (`pnpm`/`yarn`/`npm`); Next.js version (App Router support từ 13+); test
  runner đã chọn (`vitest`/`jest`).

Không tự thêm plugin/dependency. Command không tồn tại phải `BLOCKED` hoặc `NEEDS_CONFIRMATION`, không
thay bằng lệnh luôn trả 0.

### 4d. Existing target harness/ADLC

Với `AGENTS.md`, `CLAUDE.md`, `ADLC.md`, `.claude/**`, `.agents/**`, scripts và CI:

- giữ target parent-policy pointers và owned-path model;
- merge role trùng semantics, không tạo hai agent cùng ownership;
- giữ settings/hooks target không có ở SOURCE nếu không conflict;
- không đổi target source-of-truth authority;
- ghi decision cho mọi conflict đã được user resolve.

### 4e. Generated/local state

Không copy từ SOURCE:

    process_agent.local.md
    feature entries và pass/status của SOURCE (SOURCE không có — nhưng verify)
    active/completed execution plans/handoffs/reviews/test reports/bugfix notes
    build/cache/runtime outputs
    node_modules/, .next/, target/, build/, bin/ (theo STACK)

Sinh target-local state bằng generator/script đã adapt. Generator phải chạy được với 0 feature hoặc
missing optional contract mà không fabricate business data.

### 4f. Ecosystem parity

Chọn canonical ecosystem theo policy TARGET. Nếu không có policy khác, dùng:

    .claude/ = canonical
    .agents/ = generated mirror

Chạy sync, rồi `--check`. Agent body phải đồng nhất sau path rewrite; frontmatter tools/model được phép
khác theo ecosystem. Không chỉnh mirror rồi bỏ canonical drift.

### 4g. Source identity cleanup

Grep case-insensitive toàn phần harness TARGET, loại trừ `design/**`, app code, `.git/**`, build/cache
và audit report:

    harness-boundaries|harness-template
    api-messaging-gen-service|messaging-push-service|report-service
    tuf-rating-service|tuf[-_]?rating
    PUSH_OUTBOX_EVENT|PUSH_INBOX_EVENT|PUSH_MESSAGE_LOG
    VNPT|Brandname
    lrt|lesson[ -]?rating|com\.aeh\.lessonrating

Phân loại từng match:

- `ERROR_SOURCE_LEAK` → sửa trước verify;
- `VALID_GENERIC_EXAMPLE` → chỉ giữ khi không định tuyến runtime, có lý do;
- `AUDIT_HISTORY` → giữ nếu đúng là historical record có chủ đích (vd chính file PORT-GUIDE.md này khi
  TARGET giữ lại làm tài liệu tham khảo, hoặc report tự thân của TARGET mô tả nguồn gốc port).

Nghiệm thu: không còn absolute path SOURCE trong harness TARGET và không còn `ERROR_SOURCE_LEAK`.

## Bước 5 — Verify

Bài học quan trọng: test enforcement dưới đúng role/state. Chạy command từ TARGET. Không dùng role
meta/admin để chứng minh hook của dev/test/review đang block.

### 5.1 Syntax và referential integrity

- Parse mọi JSON/YAML đã touch.
- `sh -n`/`bash -n` cho shell phù hợp.
- compile/import check Python scripts/hooks (`python3 -c "import ast; ast.parse(open(f).read())"`).
- mọi Markdown link nội bộ được touch phải resolve.
- mọi command trong `.claude/settings.json` trỏ tới file executable có thật.
- mọi agent trong `workflow.json` có definition tương ứng.
- mọi skill/agent source read trỏ đúng target design resolver.

### 5.2 Source resolver matrix

Với từng role artifact TARGET đang có, chạy một positive lookup: product feature, business rule, HLD,
workflow/state, API contract/design, event/integration contract/design, data contract/design, decision.

Với một role optional cố ý thiếu, chạy negative lookup: phải STOP với `missing_input_doc`, không guess và
không fallback về SOURCE/code-as-spec.

### 5.3 Dispatch/ownership hooks

Dựng harness gọi hook bằng JSON payload chuẩn; shell quoting thủ công dễ tạo pass giả. Test tối thiểu (áp
dụng đủ 9 câu hỏi challenge QA — xem mục riêng bên dưới, đặc biệt câu 7):

    research/audit read-only + bypass marker hợp lệ                  → allow
    dev agent đúng boundary sửa production path thuộc ownership      → allow
    dev agent sai boundary                                           → block
    general-purpose/unspecified agent cho code-touch boundary         → block
    test-author sửa test path thuộc ownership                         → allow
    test-author sửa production path                                   → block
    dev agent sửa test path khi contract cấm                          → block
    runtime DB SELECT/read-only                                       → allow
    direct DB mutation / broker produce / runtime config edit         → block/alert

Khẳng định block bằng exit code/structured output runtime công nhận, không chỉ stderr.

### 5.4 Pipeline state machine

Validate các transition thật được port:

    pending → test_plan_pending → test_plan_pass
    test_plan_pass → test_authored → test_code_pass
    test_code_pass → dev_done → review_pass → test_pass
    test_plan_fail / test_code_fail / review_fail / test_fail → đúng fix/retry owner
    closed → terminal, mọi agent skip

Negative tests:

- không set `passes: true` khi thiếu verification evidence;
- không nhảy qua test-plan/test-code review gate;
- không overwrite loop doc cùng round;
- không chọn feature `closed` làm next work;
- không fabricate `status: pass` ngoài enum/schema;
- feature/test-case source refs không được resolve về SOURCE.

Nếu TARGET policy dùng state machine khác, test state machine đã được user approve, không ép bảng SOURCE.

### 5.5 Skills và mirror

- Chạy `scripts/sync-skills` rồi `scripts/sync-skills --check` hoặc equivalent.
- Trigger smoke từng pipeline skill ở chế độ discovery/read-only.
- Confirm mỗi agent/skill self-report mandatory reads trước action.
- Confirm code-touch task dùng đúng boundary agent.

### 5.6 Naming lint gate — verify THẬT, không chỉ file tồn tại

- Chạy trên code hiện có (nếu TARGET đã có code, kể cả brownfield) — dùng mode `--report-only` nếu code
  cũ chưa muốn block, mode default nếu muốn enforce ngay.
- **BẮT BUỘC test positive path**: tạo/tìm 1 case vi phạm thật (banned term làm phần phân biệt duy nhất)
  → xác nhận gate BẮT được, không chỉ chạy trên code sạch rồi kết luận "PASS" (bài học từ 2/3 lần port
  Java trước: chỉ test negative path vì chưa có code business để vi phạm — nếu TARGET đã có code, PHẢI
  tận dụng để test positive path thật).
- Nếu STACK=golang/nextjs: đây là LẦN ĐẦU TIÊN gate này chạy trên code thật của stack đó — ghi lại kết
  quả (kể cả false positive/negative phát hiện được) làm bằng chứng kiểm chứng đầu tiên.

### 5.7 Stable commands

Chạy theo thứ tự:

1. target feature/workflow validators;
2. target doc-lifecycle checks;
3. target lint/format check;
4. target compile/build command đã discovery (theo STACK);
5. target unit test command;
6. `scripts/agent-check` cuối.

Không chạy full integration/E2E, Docker, deploy, DB/broker mutation trừ khi user yêu cầu. Nếu external
dependency thiếu, ghi `BLOCKED` với command và output thật; không fake PASS và không sửa application
config để né.

### 5.8 Dirty-tree containment

Sau verify:

- `git status --short` chỉ chứa harness files đã duyệt;
- `design/**`, application code, tests, migrations và runtime config không bị touch;
- parent/sibling repos không bị touch;
- không có secret/token/credential mới;
- executable bits chỉ đổi ở scripts cần executable.

## Bước 6 — Tự kiểm coverage, đừng tin danh sách ở Bước 2/3

Danh sách file trong prompt này do người viết liệt kê tay nên có thể thiếu. Nguồn sự thật cuối cùng là
diff và dependency graph của chính SOURCE.

Chạy lại:

    diff -rq "$SOURCE" "$TARGET" \
      -x .git -x .DS_Store -x __pycache__ -x .gradle -x build -x out -x node_modules -x .next

Mọi khác biệt còn lại phải thuộc đúng một nhóm và report tên từng file:

- `(a) SOURCE_SAMPLE_SKIP` — nội dung chỉ có ý nghĩa trong SOURCE tự thân (PORT-GUIDE.md, build report),
  đúng là không port nguyên văn;
- `(b) TARGET_OWNED_KEEP` — target design/code/config/policy, đúng là giữ nguyên;
- `(c) TARGET_ADAPT` — khác có chủ đích do design resolver, ID, module/package, build, policy;
- `(d) RUNTIME_GENERATED_SKIP` — cache/build/local state/secrets;
- `(e) MISSING_HARNESS` — không thuộc bốn nhóm trên, nghĩa là còn bỏ sót; port tiếp.

Đối chiếu chéo bắt buộc:

1. Tập agents/skills SOURCE vs TARGET: 9 agent role + 21 skill phải được port, adapt hoặc có lý do skip
   rõ; không mất role im lặng.
2. Hook commands SOURCE vs TARGET: logic enforcement tương đương; mọi target hook command trỏ file thật.
3. Error/rule IDs code vs docs: trích identifiers từ scripts/hooks và từ policy/agent/skill docs; docs
   không được hứa gate code không làm, code không được phát failure mode không được document.
4. Stable commands docs vs executable scripts vs CI: cùng command và semantics.
5. Canonical/mirror parity: không drift ngoài frontmatter ecosystem-specific.
6. Source-of-truth paths: không còn runtime reference tới SOURCE.

Còn `MISSING_HARNESS` hoặc mismatch enforcement/docs ⇒ chưa hoàn tất.

## Checklist QA bắt buộc — 9 câu hỏi challenge

> Nguồn: `SOURCE`/`temp/harness-port-challenge-round1.md` (đã dùng để challenge 3 lần port Java trước,
> phát hiện gap thật ở cả 3 target). Tự trả lời đủ 9 câu này TRƯỚC khi báo `COMPLETED` — không chờ ai
> challenge mới làm.

1. **Scope report status có phản ánh đúng tiến độ thật không?** — `status:` field trong
   `harness-port-scope-report.md` phải khớp tiến độ file thật, tự sửa nếu lệch (đừng để mãi `DISCOVERY`
   khi đã qua Bước 3).
2. **Coding rule dev-kb có thực sự adapt cho TARGET chưa (không chỉ đổi tên)?** — trích dẫn cụ thể: OSS
   lib mapping đúng version/API TARGET thật dùng, relax interface-per-collaborator đúng phạm vi hẹp (giữ
   nguyên domain purity), outbox/inbox anchor vào HLD TARGET thật (không copy sample SOURCE).
3. **Naming lint gate đã tồn tại thật và CHẠY ĐƯỢC chưa — đặc biệt positive-detection path?** — path cụ
   thể, banned-term list thật, logic phân biệt domain-context, đăng ký thật trong `agent-check`, VÀ chạy
   thử bắt được ít nhất 1 violation thật (không chỉ chứng minh negative/clean path).
4. **Agent files đã ghi đè hoàn toàn nội dung cũ chưa, hay còn sót file trùng ownership?** — nếu TARGET
   đã có agent file cũ (không phải từ port này), liệt kê rõ file nào rewrite, file nào giữ, không có 2
   agent claim cùng ownership dưới tên khác nhau. `owned_boundary` field ghi đúng tên boundary thật.
5. **Skills — đủ 21/21 chưa, và nếu thiếu, có SKIP_SOURCE_SAMPLE ghi lý do rõ không?**
6. **Source-of-truth resolver đã khóa đúng chưa — verify bằng lệnh grep thật, không chỉ khai trong
   report?** — dán output thật của Bước 4a, xác nhận mapping location cụ thể (file:line).
7. **Dispatch/ownership hook test đã thực sự CHẠY chưa, hay chỉ liệt kê "planned"?** — dán output thật
   của tối thiểu 4 case ở Bước 5.3 (allow đúng boundary, block sai boundary, block general-purpose, và ít
   nhất 1 case path-level nếu hook hỗ trợ). Đặc biệt verify KHÔNG dính bug regex đa-dấu-gạch-ngang nếu
   boundary name TARGET có nhiều hơn 1 dấu gạch ngang.
8. **`feature_list.json` (khi tạo) có generate từ `design/product/feats/*.md` THẬT không, hay fabricate?**
   — dán map feature ID → file nguồn tương ứng cho MỌI entry, không có entry nào thiếu nguồn. Nếu TARGET
   đã có code sẵn (brownfield), KHÔNG tự đặt `passes: true` chỉ vì "thấy code có vẻ match" — phải qua
   pipeline thật.
9. **Source identity cleanup cuối cùng — grep case-insensitive TOÀN BỘ harness đã touch, dán output rỗng
   thật?** — dùng đúng token list ở Bước 4g (đã đổi so với lần port từ `tuf-rating-service` gốc — token
   lần này gồm cả tên SOURCE `harness-boundaries` và tên 3 target Java đã đúc kết nên nó).

## Việc KHÔNG port

Tuyệt đối không port từ SOURCE:

    SOURCE/design/**                          (rỗng, chỉ .gitkeep — nhưng verify không copy nhầm)
    SOURCE/examples/**                         (skeleton mẫu — CHỈ dùng nếu user xác nhận rõ muốn dùng
                                                 làm điểm khởi đầu, không tự động copy)
    SOURCE/PORT-GUIDE.md                       (file này — TARGET không cần giữ trừ khi muốn tự port tiếp
                                                 sang 1 boundary khác từ TARGET, hiếm)
    SOURCE/BUILD-PROGRESS.md
    SOURCE/harness-boundaries-build-report.md
    process_agent.local.md
    active/completed execution plans, handoffs, reviews, reports, bugfix notes (SOURCE không có history
      thật nhưng verify)
    .git/**, .gradle/**, build/**, out/**, node_modules/**, .next/**, logs/**, cache/temp
    .env*, secrets, tokens, credentials, application-local.yml

Schema/template/process generic chỉ được port qua audit; content/history phải sinh từ TARGET hoặc giữ
target hiện hữu.

## Source priority sau khi port

Nếu TARGET không có policy canonical khác đã được user giữ lại, harness phải document:

1. target/parent agent and ADLC policy;
2. `design/CHARTER.md` + `design/MANIFEST.md`;
3. ratified/signed `design/contracts/**`;
4. `design/design/**`;
5. `design/product/**` theo authority/status;
6. code là current implemented state;
7. loop artifacts là evidence, không override source-of-truth.

Conflict phải STOP hoặc theo conflict procedure TARGET. Không lấy US/feature mô tả thấp authority để
override contract/HLD có authority cao hơn.

## Cách báo cáo

Sau mỗi bước in status ngắn:

    Step: <N - name>
    Status: PASS | NEEDS_CONFIRMATION | BLOCKED | COMPLETED
    Changed: <count hoặc none>
    Evidence: <report path / commands>
    Next: <một action chính xác>

Khi hoàn tất, cập nhật `TARGET/harness-port-scope-report.md` thành `COMPLETED`, `PARTIAL` hoặc `BLOCKED`,
rồi tạo `TARGET/harness-port-report.md` gồm:

1. canonical SOURCE/TARGET paths và revisions + `stack` đã khoá;
2. target facts + evidence;
3. design resolver cuối;
4. files copied/merged/generated/kept/skipped;
5. collisions và decisions;
6. agents (9 role)/skills (21)/scripts/hooks coverage;
7. source identity tokens đã loại bỏ;
8. commands và kết quả verify thật;
9. phần chưa verify/blockers;
10. residual risks và exact next action;
11. **trả lời đủ 9 câu hỏi challenge QA ở trên, với evidence cụ thể cho từng câu**.

Chỉ báo `COMPLETED` khi:

- không còn `NEEDS_CONFIRMATION` chưa quyết định;
- không còn `ERROR_SOURCE_LEAK` hoặc `MISSING_HARNESS`;
- không copy business/design/code/runtime state SOURCE;
- target design resolver hoạt động positive và fail-safe ở negative case;
- agent/skill/hook/workflow consistency tests pass;
- compile/build và required tests/checks pass, hoặc external blocker đã được user chấp nhận rõ và status
  không bị mô tả sai;
- Git diff chỉ chứa harness scope đã duyệt;
- đủ 9 câu hỏi challenge QA đã tự trả lời có evidence, không câu nào bỏ trống.

Nói thẳng cái gì đã verify và cái gì chưa. Nếu thiếu permission, dependency, sibling repo, target cần
migrate state, hoặc hook architecture khác: báo rõ, làm trọn phần không bị block, không im lặng bỏ qua
rồi tuyên bố xong.

## Hai giới hạn không được mô tả sai

1. Harness enforcement giảm accidental drift/fabrication nhưng không biến agent thành security boundary
   tuyệt đối; người có quyền sửa hooks/scripts vẫn có thể thay đổi enforcement. CI/review độc lập vẫn cần
   thiết.
2. Hook/validator kiểm được artifact, state, ownership, evidence binding và naming; nó không tự chứng
   minh business logic hoặc test case đúng về mặt nghiệp vụ. Chất lượng spec/test/review vẫn phụ thuộc
   canonical design và reviewer.

## Commit cuối

Chỉ khi user yêu cầu commit:

- tạo/đứng trên feature branch, không commit thẳng main khi repo có remote;
- đọc convention commit TARGET;
- không include dirty changes ngoài scope;
- commit message ghi rõ đã port capability nào, adapt design resolver/build/ID gì, và phần nào chưa
  verify;
- không push nếu user chưa yêu cầu riêng.

---

## Nếu port target dùng Golang/Next.js

**Đọc kỹ mục này TRƯỚC KHI bắt đầu nếu `STACK` = `golang` hoặc `nextjs`.**

`docs/agent/golang-kb/` và `docs/agent/nextjs-kb/` trong SOURCE là **thiết kế mới, chưa qua port thật
nào** — khác hẳn `docs/agent/java-kb/` (đúc kết từ 3 lần port thật, mỗi rule có bằng chứng verify). Điều
này có nghĩa:

1. **KHÔNG copy mù** như có thể làm với Java. Đọc kỹ từng file, tự đánh giá lại: OSS lib version còn đúng
   thời điểm port không (ecosystem Go/Next.js thay đổi nhanh), pattern có thật sự phù hợp với HLD/kiến
   trúc TARGET không.
2. **Naming lint gate CHƯA verify bắt lỗi thật trên code thật của stack đó.** Khi port, đây là LẦN ĐẦU
   TIÊN gate này chạy trên code Go/TypeScript thật — dành thời gian test kỹ cả positive path (tạo case vi
   phạm cố tình) VÀ negative path (code sạch), sửa false positive/negative NGAY nếu phát hiện, và GHI LẠI
   kết quả — đây sẽ là bằng chứng kiểm chứng đầu tiên cho stack đó.
3. **`examples/{stack}-skeleton/` trong SOURCE CHƯA build thật** (xem
   `SOURCE/harness-boundaries-build-report.md` cho trạng thái build tại thời điểm dựng SOURCE — có thể đã
   build từ đó, kiểm tra lại report mới nhất). Nếu dùng skeleton này làm điểm khởi đầu cho TARGET, PHẢI tự
   verify build pass trước khi coi đây là baseline đáng tin.
4. **Dispatch hook (`check_agent_dispatch.py`) đã được viết generic** (không hardcode Java-specific gì) —
   về lý thuyết hoạt động đúng cho boundary Go/Next.js, nhưng CHƯA có port thật nào xác nhận. Test kỹ ở
   Bước 5.3, đặc biệt nếu boundary name TARGET có dấu gạch ngang.
5. **Sau khi port xong lần đầu cho 1 boundary Go hoặc Next.js**: cân nhắc quay lại cập nhật
   `SOURCE/docs/agent/{stack}-kb/README.md` (hoặc tạo ghi chú riêng, tuỳ quyền truy cập SOURCE) đánh dấu
   "đã kiểm chứng qua port thật lần 1 — ngày X, boundary Y, findings Z" — để lần port tiếp theo cho cùng
   stack có bằng chứng thật giống như Java hiện có, thay vì mãi ở trạng thái "thiết kế mới chưa kiểm
   chứng".
6. Khi báo cáo `harness-port-report.md`, ghi RÕ RÀNG trạng thái "đây là lần port Go/Next.js đầu tiên từ
   SOURCE này — phần rule/pattern chưa có tiền lệ kiểm chứng, residual risk cao hơn so với port Java" —
   KHÔNG mô tả như thể đã có 3 lần port thật làm bằng chứng giống Java.
```
