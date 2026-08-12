# Template — Integration Test, Server Action / Route Handler (Next.js)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

## Server Action integration test

```typescript
// features/order/actions.test.ts
import { describe, test, expect, vi, beforeEach } from "vitest";
import { createOrderAction } from "./actions";
import * as apiClient from "@/lib/api-client/backend-client";

vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));
vi.mock("@/lib/auth", () => ({
  getSessionOrThrow: vi.fn().mockResolvedValue({ user: { tenantId: "tenant-1" } }),
}));

describe("createOrderAction", () => {
  beforeEach(() => vi.clearAllMocks());

  test("TC-FEAT-EXAMPLE-001-001: creates order with valid input", async () => {
    vi.spyOn(apiClient, "backendFetch").mockResolvedValue({ id: "order-1", status: "PENDING" });

    const result = await createOrderAction({ customerId: "cust-1", amount: 100 });

    expect(result.success).toBe(true);
    expect(apiClient.backendFetch).toHaveBeenCalledWith(
      "/orders",
      expect.objectContaining({ method: "POST" })
    );
  });

  test("TC-FEAT-EXAMPLE-001-101: returns field errors for invalid input", async () => {
    const result = await createOrderAction({ customerId: "", amount: -1 });

    expect(result.success).toBe(false);
  });
});
```

## Route Handler integration test

```typescript
// app/api/orders/route.test.ts
import { describe, test, expect } from "vitest";
import { GET } from "./route";

describe("GET /api/orders", () => {
  test("TC-FEAT-EXAMPLE-001-001: returns 400 when customerId missing", async () => {
    const request = new Request("http://localhost/api/orders");

    const response = await GET(request);

    expect(response.status).toBe(400);
    const body = await response.json();
    expect(body.error.code).toBe("missing_param");
  });
});
```

**Đặc điểm layer `integration`**: test Server Action/Route Handler như function thuần (không cần server
Next.js thật chạy), mock external dependency (backend API, auth) ở boundary — verify orchestration logic
(validate → call backend → revalidate → return) đúng, KHÔNG verify backend thật hoạt động (đó là việc
của backend test riêng, ngoài scope Next.js boundary này).
