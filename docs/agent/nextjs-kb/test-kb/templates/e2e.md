# Template — E2E Test (Playwright)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).** E2E KHÔNG thuộc DoD mặc
> định (cùng tinh thần chung của harness) — chỉ viết khi FEAT yêu cầu rõ golden path cần verify end-to-end
> qua browser thật.

```typescript
// tests/e2e/create-order.spec.ts
import { test, expect } from "@playwright/test";

test("TC-SCOPE-EXAMPLE-LIFECYCLE-001: user creates an order end-to-end", async ({ page }) => {
  await page.goto("/orders");

  await page.getByRole("button", { name: /create order/i }).click();

  await expect(page.getByText(/order created/i)).toBeVisible();
  await expect(page.getByRole("listitem").filter({ hasText: "PENDING" })).toBeVisible();
});
```

**Nguyên tắc**:
- Test qua browser thật (Chromium/Firefox/WebKit theo config Playwright) — verify toàn bộ chain UI →
  Server Action → backend → revalidate → UI update.
- Chỉ cover GOLDEN PATH (happy path quan trọng nhất), KHÔNG cover mọi edge case ở layer này — edge case
  thuộc unit/component/integration test (rẻ hơn, nhanh hơn).
- Cần backend/DB test environment thật chạy — setup/teardown ngoài scope file test, xem CI config hoặc
  `scripts/nextjs/` cho lệnh chạy thật.
