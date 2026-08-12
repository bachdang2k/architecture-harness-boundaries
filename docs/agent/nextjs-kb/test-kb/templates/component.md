# Template — Component Test (Next.js)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```typescript
// features/order/components/CreateOrderButton.test.tsx
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, test, expect, vi } from "vitest";
import { CreateOrderButton } from "./CreateOrderButton.client";
import * as actions from "../actions";

vi.mock("../actions");

describe("CreateOrderButton", () => {
  test("TC-FEAT-EXAMPLE-001-001: submits order on click", async () => {
    const createOrderAction = vi.spyOn(actions, "createOrderAction").mockResolvedValue({
      success: true,
      data: { id: "order-1" },
    });

    render(<CreateOrderButton customerId="cust-1" />);
    fireEvent.click(screen.getByRole("button", { name: /create order/i }));

    await waitFor(() => expect(createOrderAction).toHaveBeenCalledWith(
      expect.objectContaining({ customerId: "cust-1" })
    ));
  });

  test("TC-FEAT-EXAMPLE-001-102: disables button while pending", async () => {
    render(<CreateOrderButton customerId="cust-1" />);
    const button = screen.getByRole("button", { name: /create order/i });

    fireEvent.click(button);

    expect(button).toBeDisabled();
  });
});
```

**Đặc điểm layer `component`**: `@testing-library/react` render component thật (jsdom environment), query
DOM qua role/text (accessible query, KHÔNG query CSS class/test-id trừ khi không còn cách nào khác), mock
Server Action ở boundary (không gọi backend thật trong component test — đó là việc của integration test
cho action riêng, xem `test-rules.md` T4).
