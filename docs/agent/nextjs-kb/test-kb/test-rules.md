# Test Rules — Next.js

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Rule Index

| ID | Rule |
|----|------|
| T1 | Unit test cho `lib/domain/`: Vitest/Jest thuần, KHÔNG cần render React |
| T2 | Component test dùng `@testing-library/react` — test qua USER INTERACTION (click, type, xem text hiển thị), KHÔNG test implementation detail (internal state, method call trực tiếp) |
| T3 | Test file đặt CẠNH source file: `{{Component}}.test.tsx` cạnh `{{Component}}.tsx`, hoặc trong `__tests__/` cùng cấp |
| T4 | Server Action test: gọi trực tiếp function (async function bình thường) truyền input giả lập, verify return value/side-effect (KHÔNG cần render form thật) |
| T5 | Route Handler test: gọi function `GET`/`POST` export trực tiếp với `Request` giả lập, hoặc dùng test helper Next.js nếu có |
| T6 | Mock `next/navigation`/`next/cache` khi test Component/Action cần các hook này (`useRouter`, `revalidatePath`) — KHÔNG để test thật sự gọi Next.js runtime |
| T7 | E2E (Playwright) CHỈ cho golden path quan trọng — không phải DoD mặc định, dùng khi FEAT yêu cầu rõ |
| T8 | Mọi AC (Acceptance Criteria) từ FEAT §4 PHẢI có ít nhất 1 test case trực tiếp |
| T9 | KHÔNG dùng `setTimeout`/sleep để chờ async trong test — dùng `waitFor` (Testing Library) hoặc await promise trực tiếp |
| T10 | Test tên mô tả rõ scenario + expected outcome (xem test-naming.md) |

---

## T2 Chi tiết: Component test qua interaction, không qua implementation

```typescript
// ĐÚNG — test qua behavior user thấy được
import { render, screen, fireEvent } from "@testing-library/react";
import { CreateOrderButton } from "./CreateOrderButton.client";

test("disables button while submitting", async () => {
  render(<CreateOrderButton customerId="cust-1" />);
  const button = screen.getByRole("button", { name: /create order/i });

  fireEvent.click(button);

  expect(button).toBeDisabled();
});

// SAI — test implementation detail (internal state không phải thứ user quan tâm)
// expect(component.state.isPending).toBe(true); // KHÔNG làm — không có state instance để check trong function component
```

## T4 Chi tiết: Server Action test trực tiếp

```typescript
import { createOrderAction } from "./actions";

vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));

test("TC-FEAT-EXAMPLE-001-001: creates order with valid input", async () => {
  const result = await createOrderAction({ customerId: "cust-1", amount: 100 });

  expect(result.success).toBe(true);
});

test("TC-FEAT-EXAMPLE-001-101: rejects invalid input", async () => {
  const result = await createOrderAction({ customerId: "", amount: -1 });

  expect(result.success).toBe(false);
});
```

Server Action là async function bình thường ở test-time (không cần form/browser thật) — gọi trực tiếp,
mock `next/cache`/`next/navigation` nếu action dùng các API đó.
