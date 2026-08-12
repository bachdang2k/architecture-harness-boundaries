# Template — Unit Test, Domain Layer (Next.js)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```typescript
// lib/domain/order-pricing.test.ts
import { describe, test, expect } from "vitest";
import { calculateLineTotal, InvalidDiscountError } from "./order-pricing";

describe("calculateLineTotal", () => {
  test("TC-FEAT-EXAMPLE-001-001: applies discount correctly", () => {
    const total = calculateLineTotal({ basePrice: 100, discountPercent: 10, quantity: 2 });

    expect(total).toBe(180);
  });

  test("TC-FEAT-EXAMPLE-001-101: throws when discountPercent out of range", () => {
    expect(() =>
      calculateLineTotal({ basePrice: 100, discountPercent: 150, quantity: 1 })
    ).toThrow(InvalidDiscountError);
  });
});
```

**Đặc điểm layer `unit-domain`**: test trực tiếp function/class thuần TypeScript, KHÔNG import React/Next
runtime nào, chạy cực nhanh (không cần jsdom/render).
