# RÀNG BUỘC MODEL/STRUCT GENERATION (MANDATORY)

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

> **CRITICAL**: Section này PHẢI được tuân thủ khi generate domain struct / persistence struct cho
> boundary Go.

---

## Quy tắc 1: KHÔNG TỰ THÊM FIELDS

- ❌ KHÔNG được thêm field nào không có trong `design/design/data/*.md` (data model thật của TARGET)
- ❌ KHÔNG suy diễn từ FEAT/US để thêm fields
- ✅ Nếu FEAT yêu cầu field mới → Đánh dấu "⚠️ CẦN UPDATE data-contract" và report, KHÔNG tự thêm ngầm
- ✅ Exception: Chỉ được thêm audit fields chuẩn (`CreatedAt`, `UpdatedAt` — set thủ công trong repository
  adapter, xem `library-ref.md §1`, Go không có auditing tự động)

---

## Quy tắc 2: GIỮ NGUYÊN TÊN FIELDS TỪ DATA-CONTRACT

- Column name trong persistence struct (`db` tag) **PHẢI match 100%** với `design/design/data/*.md`
- Field name Go = PascalCase của column name trong data-contract (Go export convention)
- ❌ KHÔNG đổi tên cho "rõ nghĩa hơn"

**Ví dụ minh hoạ (generic, không dính business thật)**:

| Data-contract column | Go Field | `db` tag | ❌ SAI |
|------------|------------|----------|--------|
| `order_id` | `OrderID` (PK) | `db:"order_id"` | `Identifier` — đổi tên không đúng contract |
| `retry_count` | `RetryCount` | `db:"retry_count"` | `AttemptCount` — đổi tên không đúng contract |
| `next_check_at` | `NextCheckAt` | `db:"next_check_at"` | `NextCheck` — rút gọn không đúng contract |

---

## Quy tắc 3: GIỮ ĐÚNG VỊ TRÍ FIELDS

- Field PHẢI nằm trong struct đúng như data-contract định nghĩa (mỗi bảng/entity trong data-contract =
  1 persistence struct riêng biệt trong Go, KHÔNG gộp nhiều bảng vào 1 struct để "tiện")
- ❌ KHÔNG di chuyển fields giữa các struct

---

## Quy tắc 4: KHÔNG BỎ SÓT FIELDS

- Tất cả fields trong data-contract **PHẢI** có trong struct tương ứng
- Nếu thiếu field → Lỗi nghiêm trọng

---

## Quy tắc 5: CROSS-CHECK CHECKLIST

Trước khi hoàn thành mỗi struct, verify:
- [ ] Số fields trong struct = Số fields trong data-contract table
- [ ] Tất cả `db`/`json` tag match 100% với `design/design/data/*.md`
- [ ] Tất cả kiểu Go (string/int64/time.Time/...) match với data-contract type
- [ ] ID type đúng theo data-contract (string UUID/ULID hoặc int64 — KHÔNG mặc định đồng nhất 1 kiểu cho
      mọi entity)
- [ ] Không có fields thừa (không có trong data-contract)
- [ ] Không có fields sai vị trí (thuộc struct khác)
- [ ] Không có fields bị đổi tên
- [ ] Domain struct KHÔNG có `db` tag (persistence-specific struct tách riêng ở adapter layer — xem
      architecture-patterns.md §Persistence convention)

---

## Struct Validation Output Format

Sau khi generate mỗi struct, output:

```
### Struct Validation: {{StructName}}

| Check | Data-contract | Code | Status |
|-------|-----|-----|--------|
| Field count | X | X | ✅/❌ |
| Field names (Go PascalCase) | [list] | [list] | ✅/❌ |
| Go types | [list] | [list] | ✅/❌ |
| Extra fields | - | [if any] | ✅/❌ |
| Missing fields | [if any] | - | ✅/❌ |
```
