---
name: log-review
description: Audit source base cho logging quality (DDD-hexagon-aware) — báo cáo log thiếu / sai format / thiếu thông tin cần thiết để trace + vận hành. Generic, tái dùng đa project, read-only (report-only, KHÔNG sửa code, KHÔNG set pipeline status).
---

# Log Review (generic, project-agnostic)

## Mục đích

Quét source base và báo cáo các vấn đề **logging tại call-site**: chỗ thiếu log,
log sai format, log thiếu thông tin cần thiết — để khi vận hành/trace hệ
microservice, một người on-call chỉ nhìn log của một `traceId` cũng tái dựng được
toàn bộ câu chuyện nghiệp vụ (cái gì chạy, cái gì bị bỏ qua, và tại sao).

Skill này **generic**: không tham chiếu tên package/service/identity của bất kỳ
project nào. Copy `.../skills/log-review/SKILL.md` sang repo khác là chạy được.

> Thiết kế & rationale: xem ADR `docs/decisions/adr-0002-log-review-skill.md` (nếu
> có trong repo). Skill này là phần "Final design" của ADR đó.

## Phạm vi & nguyên tắc (đọc trước khi chạy)

- **Read-only tuyệt đối.** Chỉ tạo 1 report markdown. KHÔNG sửa code, KHÔNG chèn
  log, KHÔNG đổi `pipeline_status` / `feature_list.json`, KHÔNG tạo handoff.
- **Chuẩn đối chiếu = baseline generic (skill này mang sẵn) + convention auto-detect
  từ chính repo** (tên field, KV vs placeholder, ngôn ngữ message). Không cần config file.
- **Hạ tầng log coi như đã có.** KHÔNG kiểm tra logback/appender/MDC setup (hoặc
  tương đương theo stack: `log/slog` handler cho Go, logger config cho Next.js).
  Chỉ kiểm tra tại từng call-site.
- **Layer policy (DDD hexagon):**
  - **Application + Interface (inbound) = PRIMARY** → scan đầy đủ.
  - **Infrastructure outbound = CONDITIONAL** → chỉ scan **failure/boundary path**
    (catch/throw/retry/outbound call/produce fail). Chấp nhận **logger tập trung**
    (interceptor / error-decoder / producer-callback) thay cho log rải từng method.
  - **Domain + infra kỹ thuật thuần (config/mapper/serializer) = SKIP.**
- **No silent cap.** Nếu thu hẹp coverage (grep-narrowed, file `unknown` không phân
  loại được) → BẮT BUỘC ghi vào section "Coverage caveats" của report.

## Inputs (args, tất cả optional)

| Arg | Mặc định | Ý nghĩa |
|---|---|---|
| `--scope all\|changed` | `all` | `all` = whole project; `changed` = chỉ file trong `git diff` (uncommitted + vs base branch) |
| `--path <dir>` | (none) | Thu hẹp scan về 1 thư mục |
| `--src-root <dir>` | auto | Gốc source (auto-detect `src/main/java`, `internal/`, `app/`, `features/`, …) |
| `--layer-hint <token=layer>` | (none) | Override phân loại cho repo có convention lạ, vd `--layer-hint handlers=interface` |
| `--full` | off | Ép đọc full mọi file primary+infra-out (bỏ grep-narrow) |

## Workflow

### P0 — Detect convention (BẮT BUỘC, chạy trước)

1. Tìm 5–10 log-call "tốt" sẵn có để học convention thực tế của repo (adapt regex theo stack — ví dụ
   `log\.(trace|debug|info|warn|error)\(` cho Java, `slog\.(Debug|Info|Warn|Error)\(` cho Go,
   `console\.(log|warn|error)\(|logger\.` cho Next.js):
   ```bash
   grep -rREn "log\.(trace|debug|info|warn|error)\(" <src-root> | head -40
   ```
2. Suy ra:
   - **Format style**: structured key-value (vd `kv("userId", id)`, `StructuredArguments`,
     `Markers`) **hay** placeholder-style (`"... {}", id`) **hay** string concat (`"... " + id`).
     → Style "đúng" của repo = style chiếm đa số trong sample (string concat coi là sai bất kể).
   - **Tên field định danh** đang dùng (`traceId` vs `trace_id` vs `correlationId`) — để
     bắt `inconsistent-convention`.
   - **Ngôn ngữ message** (vi/en) chiếm đa số — lệch = `inconsistent-convention` (P3).
3. Ghi nhận vào report section "Convention detected". Nếu repo **chưa có log nào** →
   dùng baseline generic mặc định (structured KV ưu tiên; placeholder-style chấp nhận;
   string concat sai) và note rõ "no existing logs sampled".

### P1 — Classify layers

Liệt kê file source rồi gán layer bằng **2 tín hiệu, annotation/decorator ưu tiên hơn path-token**.

```bash
# ví dụ liệt kê (Java) — adapt extension theo stack (.go, .ts/.tsx)
find <src-root> -name "*.java" -not -path "*/test/*" -not -name "*Test.java" -not -name "*IT.java"
```

| Layer | Signal mạnh | Path/package token (phụ) | Scan? |
|---|---|---|---|
| **interface** (inbound) | Controller/handler annotation hoặc route file (`page.tsx`/`route.ts` cho Next.js, HTTP handler func cho Go) | `interfaces` `adapter/in` `web` `rest` `controller` `consumer` `listener` `api` | ✅ full |
| **application** | Use-case/service class hoặc function ngoài pkg infra | `application` `usecase` `app` `service` | ✅ full |
| **infra-out** (outbound) | Repository/client dùng HTTP/DB/queue client | `infrastructure` `adapter/out` `persistence` `client` `gateway` `external` | ⚠️ chỉ failure-path |
| **domain** | Entity/value-object thuần, không import framework | `domain` `core` `model` | ⛔ skip |
| **infra-tech** | Config/mapper/serializer/converter | `config` `mapper` `converter` `serdes` | ⛔ skip |

**Khử nhập nhằng (chống false-positive):**
1. Signal mạnh thắng path-token khi mâu thuẫn.
2. File dùng cả service pattern lẫn HTTP client trực tiếp → coi là **infra-out** (adapter outbound đội
   lốt service) → chỉ failure-path.
3. Không match tín hiệu nào → **`unknown`, KHÔNG scan**, nhưng **liệt kê ở Coverage caveats**.
4. Test sources → luôn skip.
5. `--layer-hint token=layer` override token mapping.

### P2 — Enumerate log-worthy sites

- **Primary (interface + application):** đọc **full method/function** của các file primary để
  bắt cả branch nghiệp vụ không có dấu hiệu cú pháp. Site cần soi:
  - Method boundary của controller/listener (received / completed / response status).
  - `catch` blocks, `throw`, early `return`/`continue` mang ý nghĩa nghiệp vụ.
  - `if/else`/`switch` rẽ nhánh nghiệp vụ, skip, fallback, idempotency-duplicate.

  > **ANTI-SHORTCUT (BẮT BUỘC) — "file có log" ≠ "mọi nhánh có log".**
  > KHÔNG được kết luận một file/handler "ổn" chỉ vì nó có ≥1 lời gọi log. Một
  > **guard-clause early-return lặng** (`if (...) return;` / `return null;` /
  > `return []`) giữa method vẫn là `missing-edge-log` dù method có log ở
  > chỗ khác. PHẢI enumerate **từng** điểm thoát sớm. Recipe bắt buộc cho mỗi file primary:
  > ```bash
  > grep -nE "return( |;|$)|continue;" <file>   # liệt kê mọi điểm thoát/nhảy
  > ```
  > Với **mỗi** điểm thoát sớm thuộc một nhánh quyết định nghiệp vụ: kiểm có log **liền kề trong
  > cùng nhánh** nêu **reason** không. Không có → finding `missing-edge-log`. Điều kiện gộp nhiều lý
  > do (vd `a || b || c`) mà chỉ một log chung chung → vẫn flag (không phân biệt được lý do nào trip).
  > Nâng **P2** (không phải P3) khi nhánh lặng là: state-machine/state-transition,
  > tiền/phân quyền, idempotency, hoặc là **path phổ biến** (đa số request đi qua) —
  > vì bug ở đó ẩn rất lâu và chỉ debug IDE mới ra.
- **infra-out:** CHỈ grep failure-path, không đọc full:
  ```bash
  grep -nE "catch|throw|retry|fallback|\.(get|post|put|delete|exchange|send|save|execute)\(" <file>
  ```
  Site cần soi: nhánh lỗi khi gọi downstream / produce / DB (timeout, 5xx, exception,
  retry exhausted → DLQ). Happy-path success **KHÔNG** flag. Nếu có **logger tập trung**
  (interceptor/error-decoder/producer-callback) cover lỗi outbound → coi như đã thoả,
  không báo thiếu cho từng adapter.
- **Fallback (Option B):** nếu tổng số file primary `< 40` **hoặc** có `--full` → đọc
  full cả primary lẫn infra-out (recall cao hơn, repo nhỏ chịu được).

### P3 — Judge mỗi site (8 category)

Áp baseline + convention học ở P0. Mỗi finding gồm: `severity`, `category`, `file:line`,
mô tả, gợi ý fix.

| Category | Khi nào flag | Severity |
|---|---|---|
| `secret-pii` | log secret/token/password/PII không mask; log nguyên request/response body có khả năng chứa nhạy cảm | **P1** |
| `swallowed-exception` | `catch` nuốt lỗi: không log **và** không rethrow/handle | **P1** |
| `wrong-level` | ERROR cho luồng bình thường (lạm dụng → alert fatigue); lỗi thật chỉ log INFO/DEBUG | P1–P2 |
| `missing-boundary` | inbound không log received/processed; outbound failure không log (downstream fail/produce fail/retry/DLQ) | P2 |
| `missing-edge-log` | branch nghiệp vụ / skip / fallback / idempotency-duplicate không log, hoặc log nhưng **thiếu `reason`** | P2 |
| `missing-identifier` | log có nhưng thiếu identifier nghiệp vụ (id/messageId/offset/key) để trace | P2 |
| `format` | string concat / không structured (lệch style đa số của repo) | P3 |
| `inconsistent-convention` | tên field định danh lệch (`trace_id` vs `traceId`); ngôn ngữ message lệch đa số | P3 |

**Nguyên tắc judge:**
- Đừng flag log happy-path dư thừa ở infra (noise). Tập trung failure/boundary.
- Một site có thể có nhiều finding (vd vừa `missing-identifier` vừa `format`).
- Khi nghi ngờ secret/PII → flag P1 kèm note "cần người xác nhận field nhạy cảm".
- `wrong-level`: ERROR=việc cần người can thiệp/page; WARN=hệ tự xử lý (retry/fallback/reject);
  INFO=business milestone; DEBUG=chi tiết kỹ thuật. Lệch hợp đồng này → flag.

### P4 — Emit report

Tạo `docs/review/log-review-YYYYMMDD.md` (YYYYMMDD = ngày chạy). Nếu đã tồn tại trong
ngày → thêm suffix `-r<N>` (không overwrite). Format:

```markdown
# Log Review Report — YYYY-MM-DD

## Scope
- Mode: whole-project | changed | path:<dir>
- Src root: <path>
- Files scanned: <N> (interface <a>, application <b>, infra-out <c>; skipped domain/infra-tech <d>, unknown <u>)
- Convention detected: format=<KV|placeholder>, id-field=<name>, message-lang=<vi|en>  (hoặc "no existing logs sampled")

## Summary
| Severity | Count |
|---|---|
| P1 | n |
| P2 | n |
| P3 | n |

## Findings
| ID | Sev | Category | File:Line | Vấn đề | Gợi ý fix |
|---|---|---|---|---|---|
| L-001 | P1 | secret-pii | <file>:<line> | <mô tả> | <fix> |
| L-002 | P2 | missing-edge-log | <file>:<line> | catch nuốt lỗi, không reason | log.warn(reason, kv(...)) |
| ... | | | | | |

## Convention notes
- <vd: 3 nơi field "trace_id", 5 nơi "traceId" → không nhất quán>

## Coverage caveats
- <BẮT BUỘC nếu grep-narrowed / có file unknown: liệt kê layer/đường bị thu hẹp + danh sách unknown files>
- <vd: application 120 file > ngưỡng → primary đọc full, infra-out grep-narrowed; recall < 100% ở branch không dấu hiệu cú pháp>
```

`L-NNN` đánh số tăng dần, ổn định để track. Category dùng đúng 8 enum trên (để filter/dashboard).

## Báo cáo cuối (console)

Sau khi tạo report, in ngắn gọn: đường dẫn report + bảng summary (count P1/P2/P3) +
top 3–5 file nhiều finding nhất. KHÔNG làm gì thêm (read-only).

## ĐỪNG

- ĐỪNG sửa code / chèn log / đổi `printStackTrace`-style thành log. Chỉ report.
- ĐỪNG set `pipeline_status`, ĐỪNG đụng `feature_list.json`, ĐỪNG tạo handoff.
- ĐỪNG scan domain layer (giữ domain thuần).
- ĐỪNG flag happy-path log dư ở infra-out (noise) — chỉ failure/boundary.
- ĐỪNG drop file `unknown` âm thầm — luôn liệt kê ở Coverage caveats.
- ĐỪNG hardcode tên package/service của project vào finding — diễn đạt generic.

## Exit criteria

- Report `docs/review/log-review-YYYYMMDD[-r<N>].md` tồn tại với đủ section: Scope,
  Summary, Findings, Convention notes, Coverage caveats.
- Mọi finding có `severity` + `category` (∈ 8 enum) + `file:line` + fix-hint.
- Coverage caveats phản ánh đúng phần bị thu hẹp / unknown (no silent cap).
- KHÔNG có thay đổi nào ngoài file report (read-only verified).
