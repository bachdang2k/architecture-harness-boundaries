# RÀNG BUỘC TYPE/SCHEMA GENERATION (MANDATORY)

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

> **CRITICAL**: Section này PHẢI được tuân thủ khi generate TypeScript type / Zod schema cho boundary
> Next.js.

---

## Quy tắc 1: KHÔNG TỰ THÊM FIELDS

- ❌ KHÔNG được thêm field nào không có trong `design/contracts/api/*.md` (API contract thật) hoặc
  `design/design/data/*.md` (nếu Next.js sở hữu data model riêng)
- ❌ KHÔNG suy diễn từ FEAT/US để thêm fields
- ✅ Nếu FEAT yêu cầu field mới → Đánh dấu "⚠️ CẦN UPDATE contract" và report, KHÔNG tự thêm ngầm
- ✅ Exception: field UI-only thuần (không gửi lên backend, vd `isExpanded` cho accordion state) — KHÔNG
  đưa vào Zod schema request/response, chỉ là local component state

---

## Quy tắc 2: GIỮ NGUYÊN TÊN FIELDS TỪ CONTRACT

- Field name trong TypeScript type/Zod schema **PHẢI match 100%** với API contract (`design/contracts/api/*.md`)
- Nếu backend dùng snake_case, map RÕ RÀNG ở 1 điểm boundary (API client layer), KHÔNG lẫn lộn 2
  convention (snake_case và camelCase) trong cùng object xuyên suốt codebase
- ❌ KHÔNG đổi tên cho "rõ nghĩa hơn" ở tầng response type

**Ví dụ minh hoạ (generic, không dính business thật)**:

| API contract field | TypeScript field | ❌ SAI | Lý do |
|------------|------------|--------|-------|
| `customer_id` (nếu backend snake_case) | `customerId` (map ở API client layer) | field lẫn lộn `customer_id` VÀ `customerId` trong cùng type | Convention không nhất quán |
| `created_at` | `createdAt` | `dateCreated` | Đổi tên không đúng contract |
| `next_check_at` | `nextCheckAt` | `nextCheck` | Rút gọn không đúng contract |

---

## Quy tắc 3: GIỮ ĐÚNG VỊ TRÍ FIELDS

- Field PHẢI nằm trong type/schema đúng như contract định nghĩa (request type vs response type vs domain
  type là 3 khái niệm riêng biệt — KHÔNG dùng chung 1 type cho cả 3 nếu contract có sự khác biệt)
- ❌ KHÔNG di chuyển fields giữa các type

---

## Quy tắc 4: KHÔNG BỎ SÓT FIELDS

- Tất cả fields REQUIRED trong contract **PHẢI** có trong Zod schema với đúng optionality (`required` vs
  `.optional()`)
- Nếu thiếu field required → Lỗi nghiêm trọng (request sẽ fail validation ở backend hoặc mất data)

---

## Quy tắc 5: CROSS-CHECK CHECKLIST

Trước khi hoàn thành mỗi type/schema, verify:
- [ ] Số fields trong schema = Số fields trong API contract
- [ ] Tất cả field names match 100% với contract (sau khi map convention nếu cần)
- [ ] Tất cả Zod validator match đúng constraint contract (required/optional, min/max, format)
- [ ] Type ID field đúng (string UUID hay number — theo contract thật, KHÔNG suy đoán/áp dụng đồng nhất)
- [ ] Không có fields thừa (không có trong contract)
- [ ] Không có fields sai vị trí (thuộc request type nhưng lẫn vào response type)
- [ ] Request type và response type tách riêng nếu contract có sự khác biệt (KHÔNG dùng chung 1 type)

---

## Type/Schema Validation Output Format

Sau khi generate mỗi type/schema, output:

```
### Type/Schema Validation: {{TypeName}}

| Check | API contract | Code | Status |
|-------|-----|-----|--------|
| Field count | X | X | ✅/❌ |
| Field names | [list] | [list] | ✅/❌ |
| Zod constraints | [list] | [list] | ✅/❌ |
| Extra fields | - | [if any] | ✅/❌ |
| Missing fields | [if any] | - | ✅/❌ |
```
