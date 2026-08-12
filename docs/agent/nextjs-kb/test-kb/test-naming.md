# Test Naming — Next.js

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Test file naming (BẮT BUỘC)

| Loại | Pattern | Ví dụ |
|------|---------|-------|
| Unit test (domain) | `{{file}}.test.ts` cạnh source | `order-pricing.test.ts` |
| Component test | `{{Component}}.test.tsx` cạnh source | `CreateOrderButton.test.tsx` |
| Server Action test | `actions.test.ts` cạnh `actions.ts` | `features/order/actions.test.ts` |
| Route Handler test | `route.test.ts` cạnh `route.ts` | `app/api/orders/route.test.ts` |
| E2E (Playwright) | `{{flow}}.spec.ts` trong `tests/e2e/` | `tests/e2e/create-order.spec.ts` |

## Test case naming (BẮT BUỘC dùng `describe`/`test` lồng nhau rõ ràng)

```typescript
describe("createOrderAction", () => {
  test("TC-FEAT-EXAMPLE-001-001: creates order with valid input", async () => { ... });
  test("TC-FEAT-EXAMPLE-001-101: rejects invalid input with field errors", async () => { ... });
});
```

- `describe` block = tên function/component đang test.
- `test`/`it` description = scenario + expected outcome, BẮT ĐẦU bằng TC-ID khi bind với YAML test plan
  (tương đương `@DisplayName` ↔ TC-ID của Java).

## Layer annotation (comment, KHÔNG có decorator như JUnit `@Tag`)

| Layer | Convention |
|-------|-----------|
| unit-domain | File trong `lib/domain/*.test.ts`, không cần comment riêng — vị trí file đã rõ layer |
| component | File `*.test.tsx` dùng `@testing-library/react` |
| integration (Server Action/Route Handler) | File `actions.test.ts`/`route.test.ts`, comment đầu file nếu cần mock nhiều dependency |
| e2e | File `.spec.ts` trong `tests/e2e/`, chạy riêng qua `playwright test` (KHÔNG lẫn vào `vitest`/`jest` run mặc định) |
