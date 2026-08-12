# Library Reference — Next.js

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.** Version cụ thể
> dưới đây là ví dụ tại thời điểm viết (2026), verify lại trước khi dùng — ecosystem React/Next.js thay
> đổi nhanh và `package.json` thật của TARGET là nguồn sự thật cuối cùng.

Đọc `design/design/HLD.md` + `design/contracts/api/*.md` TRƯỚC khi implement — dùng đúng contract đã
ratify, KHÔNG tự generate API schema (xem naming-rules.md và ghi chú api-spec-generator trong skill).

---

## Quick Import Reference

| What | Package | Ghi chú |
|------|---------|---------|
| Framework | `next` (App Router, Next.js 14+) | Server Component mặc định |
| Form | `react-hook-form` | Quản lý form state phía client, kết hợp Zod resolver |
| Validation | `zod` | Schema-first validation + type inference (`z.infer<typeof schema>`) |
| Form + Zod integration | `@hookform/resolvers/zod` | Kết nối react-hook-form với Zod schema |
| Data-fetching (client-state) | `@tanstack/react-query` | CHỈ dùng ở Client Component cần re-fetch động; Server Component fetch trực tiếp không cần lib này |
| Styling | (để mở — theo quyết định TARGET) | KHÔNG hardcode Tailwind/CSS Modules ở đây trừ khi TARGET đã quyết — xem MANIFEST.md |
| Testing (unit/component) | `vitest` hoặc `jest` + `@testing-library/react` | `vitest` nhanh hơn, tích hợp tốt với Vite-based tooling; `jest` phổ biến hơn trong codebase cũ |
| Testing (E2E) | `playwright` | Nếu cần E2E — không bắt buộc theo DoD mặc định |
| Auth | `next-auth` (Auth.js) hoặc middleware tự viết | Tuỳ TARGET đã có identity provider nào |
| Date/time | `date-fns` hoặc `Intl` API built-in | Ưu tiên `Intl` built-in nếu nhu cầu đơn giản, tránh thêm dependency |
| Icon | (để mở — theo design system TARGET) | — |

---

## 1. Form + Validation

```typescript
// features/order/schema.ts
import { z } from "zod";

export const createOrderSchema = z.object({
  customerId: z.string().min(1, "Customer ID is required"),
  amount: z.number().positive("Amount must be positive"),
});

export type CreateOrderInput = z.infer<typeof createOrderSchema>;
```

```typescript
// features/order/components/CreateOrderForm.client.tsx
"use client";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { createOrderSchema, type CreateOrderInput } from "../schema";
import { createOrderAction } from "../actions";

export function CreateOrderForm() {
  const { register, handleSubmit, formState: { errors } } = useForm<CreateOrderInput>({
    resolver: zodResolver(createOrderSchema),
  });

  return (
    <form action={createOrderAction}>
      <input {...register("customerId")} />
      {errors.customerId && <span>{errors.customerId.message}</span>}
      <button type="submit">Create</button>
    </form>
  );
}
```

> Zod schema DÙNG CHUNG cả client-side validation (UX nhanh) VÀ server-side validation (Server Action,
> bảo mật thật) — KHÔNG viết 2 schema riêng dễ drift.

---

## 2. Data-fetching

**Server Component (mặc định, ưu tiên)**:

```typescript
// features/order/queries.ts
export async function getOrders(customerId: string) {
  const res = await fetch(`${process.env.BACKEND_URL}/orders?customerId=${customerId}`, {
    next: { revalidate: 60 }, // Next.js cache config — verify chiến lược cache thật theo yêu cầu
  });
  if (!res.ok) throw new Error(`fetch orders failed: ${res.status}`);
  return res.json();
}
```

**Client Component (khi cần re-fetch động)**:

```typescript
"use client";
import { useQuery } from "@tanstack/react-query";

export function useOrders(customerId: string) {
  return useQuery({
    queryKey: ["orders", customerId],
    queryFn: () => fetch(`/api/orders?customerId=${customerId}`).then((r) => r.json()),
  });
}
```

---

## 3. Error handling / Route Handler response

```typescript
// app/api/orders/route.ts
import { NextResponse } from "next/server";

export async function GET(request: Request) {
  try {
    const orders = await getOrdersFromBackend();
    return NextResponse.json(orders);
  } catch (err) {
    return NextResponse.json(
      { error: { code: "internal_error", message: "Failed to fetch orders" } },
      { status: 500 }
    );
  }
}
```

---

## 4. External API client

```typescript
// lib/api-client/backend-client.ts
const BASE_URL = process.env.BACKEND_URL; // server-only env var, KHÔNG NEXT_PUBLIC_

export async function backendFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000); // timeout rõ ràng — BẮT BUỘC
  try {
    const res = await fetch(`${BASE_URL}${path}`, { ...init, signal: controller.signal });
    if (!res.ok) {
      throw new Error(`backend call failed: ${res.status} ${path}`);
    }
    return res.json();
  } finally {
    clearTimeout(timeout);
  }
}
```

> Ví dụ trên minh hoạ 1 lựa chọn hợp lý cho service backend đơn giản — KHÔNG phải luật cứng toàn cục.
> TARGET tự quyết theo HLD/library-ref của mình (có thể cần retry, circuit breaker theo yêu cầu thật) —
> KHÔNG copy máy móc.

---

## 5. Auth / session context

```typescript
// lib/auth.ts (ví dụ dùng next-auth/Auth.js — điều chỉnh theo provider thật của TARGET)
import { auth } from "@/auth";

export async function getSessionOrThrow() {
  const session = await auth();
  if (!session?.user) {
    throw new Error("unauthorized");
  }
  return session;
}
```

Dùng trong Server Component/Server Action/Route Handler — KHÔNG tự suy đoán user identity từ request
body/query param không tin cậy (tương đương R9 của Java: context lấy từ nguồn đã xác thực).

---

## 6. TypeScript config baseline

```jsonc
// tsconfig.json (baseline — điều chỉnh theo TARGET)
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "target": "ES2022"
  }
}
```
