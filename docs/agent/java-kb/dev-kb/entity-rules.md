# RÀNG BUỘC ENTITY GENERATION (MANDATORY)

> Đúc kết từ 3 lần port harness Java thật — xem [README.md](../README.md).

> **CRITICAL**: Section này PHẢI được tuân thủ khi generate JPA Entities cho `{{BOUNDARY_NAME}}`.

---

## Quy tắc 1: KHÔNG TỰ THÊM FIELDS

- ❌ KHÔNG được thêm field nào không có trong `design/design/data/*.md` (data model thật của TARGET)
- ❌ KHÔNG suy diễn từ FEAT/US để thêm fields
- ✅ Nếu FEAT yêu cầu field mới → Đánh dấu "⚠️ CẦN UPDATE data-contract" và report, KHÔNG tự thêm ngầm
- ✅ Exception: Chỉ được thêm audit fields chuẩn (`createdAt`, `updatedAt` — Spring Data JPA Auditing,
  xem `library-ref.md §1`)

---

## Quy tắc 2: GIỮ NGUYÊN TÊN FIELDS TỪ DATA-CONTRACT

- Column name trong JPA Entity **PHẢI match 100%** với `design/design/data/*.md`
- Field name Java = camelCase của column name trong data-contract
- ❌ KHÔNG đổi tên cho "rõ nghĩa hơn"

**Ví dụ (minh hoạ pattern — thay bằng evidence thật của TARGET khi áp dụng):**

| Data-contract column | Java Field | ❌ SAI | Lý do |
|------------|------------|--------|-------|
| `order_ref` | `orderRef` (PK, per data-contract) | `orderIdentifier` | Đổi tên không đúng contract |
| `retry_count` | `retryCount` | `attemptCount` | Đổi tên không đúng contract |
| `next_check_time` | `nextCheckTime` | `nextRetryAt` | Rút gọn không đúng contract |

---

## Quy tắc 3: GIỮ ĐÚNG VỊ TRÍ FIELDS

- Field PHẢI nằm trong entity đúng như data-contract định nghĩa (mỗi entity của boundary sở hữu field
  riêng biệt — xem `design/CHARTER.md` §"Owned data" cho danh sách entity thật)
- ❌ KHÔNG di chuyển fields giữa các entities

---

## Quy tắc 4: KHÔNG BỎ SÓT FIELDS

- Tất cả fields trong data-contract **PHẢI** có trong JPA Entity
- Nếu thiếu field → Lỗi nghiêm trọng

---

## Quy tắc 5: CROSS-CHECK CHECKLIST

Trước khi hoàn thành mỗi Entity, verify:
- [ ] Số fields trong Entity = Số fields trong data-contract table
- [ ] Tất cả column names match 100% với `design/design/data/*.md`
- [ ] Tất cả data types match với data-contract
- [ ] PK type đúng theo data-contract (String/UUID/Long tuỳ entity — KHÔNG mặc định đồng nhất)
- [ ] Không có fields thừa (không có trong data-contract)
- [ ] Không có fields sai vị trí (thuộc entity khác)
- [ ] Không có fields bị đổi tên

---

## Entity Validation Output Format

Sau khi generate mỗi entity, output:

```
### Entity Validation: {{EntityName}}

| Check | Data-contract | Code | Status |
|-------|-----|-----|--------|
| Field count | X | X | ✅/❌ |
| Column names | [list] | [list] | ✅/❌ |
| Data types | [list] | [list] | ✅/❌ |
| Extra fields | - | [if any] | ✅/❌ |
| Missing fields | [if any] | - | ✅/❌ |
```
