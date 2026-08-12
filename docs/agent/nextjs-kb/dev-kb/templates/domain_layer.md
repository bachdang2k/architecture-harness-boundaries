# Template — Domain Layer (Next.js, `lib/domain/`)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

> Chỉ tạo file trong `lib/domain/` khi business logic đủ phức tạp cần tách (xem
> `architecture-patterns.md` §Adaptation). KHÔNG ép mọi component qua domain layer.

```typescript
// lib/domain/order-pricing.ts — THUẦN TypeScript, KHÔNG import 'react'/'next'/framework nào

export interface PricingInput {
  basePrice: number;
  discountPercent: number;
  quantity: number;
}

export class InvalidDiscountError extends Error {
  constructor(discountPercent: number) {
    super(`discountPercent must be between 0 and 100, got ${discountPercent}`);
    this.name = "InvalidDiscountError";
  }
}

/**
 * Tính tổng giá sau discount cho 1 order line.
 * Guard: discountPercent phải trong [0, 100].
 */
export function calculateLineTotal(input: PricingInput): number {
  if (input.discountPercent < 0 || input.discountPercent > 100) {
    throw new InvalidDiscountError(input.discountPercent);
  }
  const unitPrice = input.basePrice * (1 - input.discountPercent / 100);
  return unitPrice * input.quantity;
}
```

**Nguyên tắc**:
- Function/class ở đây PHẢI test được KHÔNG cần render React (`vitest`/`jest` thuần, xem
  `test-kb/templates/unit-domain.md`).
- KHÔNG import bất kỳ package `next`/`react`/`@tanstack/react-query` nào — nếu cần, đây là dấu hiệu logic
  chưa đủ "thuần" để ở domain layer, nên giữ trong feature module thay vì ép tách.
- Error type riêng (`InvalidDiscountError`) khi cần phân biệt case lỗi cụ thể cho caller xử lý khác nhau.
