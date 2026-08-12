# Architecture Patterns — App Router + Feature-based/DDD-lite

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

> Boundary Next.js dùng **App Router** (không Pages Router — trừ khi TARGET đã có codebase Pages Router
> cũ, thì đây là 1 trong các adaptation bắt buộc phải ghi rõ, không tự migrate trong task port harness).
> Pattern tổ chức: **feature-based**, với 1 lớp domain-lite CHỈ khi business logic đủ phức tạp để tách
> (không ép mọi component qua domain layer như backend hexagonal).

---

## Package/Folder Structure (BẮT BUỘC)

```text
app/                                  → route/page — CHỦ YẾU composition, KHÔNG chứa business logic
├── (marketing)/                      → route group (không ảnh hưởng URL) — tổ chức, KHÔNG bắt buộc
├── {{feature}}/
│   ├── page.tsx                      → Server Component mặc định — fetch data, compose feature components
│   ├── layout.tsx                    → shared layout cho segment
│   └── loading.tsx / error.tsx       → Next.js convention file — KHÔNG đổi tên
└── api/{{resource}}/route.ts         → Route Handler (khi cần API endpoint thật, không phải Server Action)

features/{{feature}}/                 → mỗi feature tự chứa, KHÔNG import chéo giữa 2 feature khác nhau
├── components/                       → Client/Server Component riêng của feature này
│   ├── {{Component}}.tsx             → Server Component mặc định (KHÔNG 'use client' trừ khi cần)
│   └── {{Component}}.client.tsx      → Client Component (interactive, có 'use client') — suffix rõ ràng
├── hooks/                            → custom hook (`use{{Name}}`), CHỈ dùng trong Client Component
├── actions.ts                        → Server Actions ('use server') — tương đương use-case handler backend
├── queries.ts                        → data-fetching function (Server Component fetch trực tiếp, hoặc
│                                        React Query hook cho Client Component)
├── schema.ts                         → Zod schema (validation + type inference) cho feature này
└── types.ts                          → TypeScript type riêng của feature (KHÔNG export ra feature khác
                                         trừ khi thật sự shared — xem lib/domain/ dưới)

lib/
├── domain/                           → business rule THUẦN TypeScript, KHÔNG phụ thuộc React/Next runtime
│                                        (CHỈ tạo khi có logic đủ phức tạp cần tách — xem Adaptation dưới)
├── api-client/                       → HTTP client wrapper gọi backend API (nếu Next.js là BFF/frontend
│                                        gọi backend riêng, không tự chứa toàn bộ business logic)
└── utils/                            → pure helper function KHÔNG chứa business logic (format date, ...)

components/                           → shared UI component DÙNG CHUNG nhiều feature (design system layer,
                                         KHÔNG business logic)
```

**Khác Java rõ rệt**: không có "layer" tách bạch interfaces/application/domain/infrastructure như backend
— ranh giới chính ở đây là **Server Component vs Client Component** (chạy ở đâu) và **feature module**
(thuộc domain nào), không phải "tầng kỹ thuật" như hexagonal.

---

## Server Component vs Client Component boundary (thay cho port/adapter của Java)

> Đây là ranh giới BẮT BUỘC quan trọng nhất của Next.js App Router — tương đương vai trò "port/adapter
> boundary" của Java hexagonal, nhưng bản chất khác hẳn: không phải business/infra, mà là runtime
> environment (server-only vs browser-capable).

- **Server Component (mặc định, KHÔNG cần directive)**: chạy trên server, có thể `await fetch()`/query DB
  trực tiếp, KHÔNG có state/effect/event handler (`useState`/`useEffect`/`onClick` KHÔNG hoạt động).
  Dùng cho: data-fetching, composition, static/mostly-static UI.
- **Client Component (`'use client'` ở đầu file)**: chạy trên browser (sau hydrate), CÓ state/effect/event
  handler, KHÔNG được `await` trực tiếp trong component body (dùng React Query/SWR hoặc Server Action cho
  data cần fetch động).
- **Quy tắc đặt 'use client' đúng chỗ**: đặt ở component LÁ cần interactivity (button, form input), KHÔNG
  đặt ở component cha bao trùm cả cây — kéo theo toàn bộ subtree thành Client Component không cần thiết
  (tăng bundle size, mất lợi ích Server Component).

---

## Adaptation — domain layer CHỈ khi cần seam thật (giữ tinh thần Java Adaptation 3b)

> KHÔNG ép mọi component qua domain layer thuần — chỉ tách `lib/domain/` khi business logic đủ phức tạp
> (nhiều rule, cần unit test độc lập không phụ thuộc React, hoặc dùng lại ở nhiều nơi: Server Component +
> Server Action + Route Handler cùng cần).

**Khi CẦN tách `lib/domain/`**:
- Business rule tính toán phức tạp (pricing, eligibility, validation cross-field) dùng lại ở ≥2 nơi.
- Logic cần unit test nhanh, không muốn test qua React rendering.

**Khi KHÔNG CẦN** (giữ logic ngay trong Server Component/Server Action):
- CRUD đơn giản, chỉ 1 nơi dùng.
- Logic gắn chặt với 1 UI flow cụ thể, không có khả năng tái sử dụng thật.

```typescript
// lib/domain/pricing.ts — THUẦN TypeScript, KHÔNG import 'react'/'next'
export function calculateDiscountedPrice(basePrice: number, discountPercent: number): number {
  if (discountPercent < 0 || discountPercent > 100) {
    throw new Error("discountPercent must be between 0 and 100");
  }
  return basePrice * (1 - discountPercent / 100);
}
```

---

## Server Actions (thay cho use-case handler backend)

```typescript
// features/order/actions.ts
"use server";

import { z } from "zod";
import { createOrderSchema } from "./schema";
import { calculateDiscountedPrice } from "@/lib/domain/pricing";

export async function createOrderAction(formData: FormData) {
  const parsed = createOrderSchema.safeParse(Object.fromEntries(formData));
  if (!parsed.success) {
    return { error: parsed.error.flatten() };
  }
  // gọi backend API hoặc DB trực tiếp (tuỳ kiến trúc TARGET — Next.js full-stack hay BFF)
  const order = await createOrder(parsed.data);
  revalidatePath("/orders");
  return { success: true, orderId: order.id };
}
```

**Nguyên tắc**:
- Server Action là nơi DUY NHẤT mutate state từ Client Component (form submit, button click) — tương
  đương "Command Handler" của backend.
- Validate input BẰNG Zod schema NGAY ĐẦU action — không tin dữ liệu từ client dù đã validate ở form UI.
- KHÔNG mutate state ngoài Server Action (không fetch POST trực tiếp từ Client Component khi có thể dùng
  Server Action — Server Action có CSRF protection built-in của Next.js).

---

## Data-fetching rules

| Nơi | Cách fetch | Khi dùng |
|-----|-----------|----------|
| Server Component | `await fetch(...)` hoặc gọi domain/DB trực tiếp | Data cần khi render lần đầu, KHÔNG cần re-fetch động theo user interaction |
| Client Component | `@tanstack/react-query` hoặc SWR | Data cần re-fetch động (polling, invalidate sau mutation, optimistic update) |
| Mutation | Server Action | MỌI state-changing operation — không dùng client-side `fetch(POST)` trực tiếp trừ khi gọi API bên thứ 3 không qua backend TARGET |

---

## Persistence/API convention

Nếu Next.js là full-stack (Route Handler gọi DB trực tiếp) — tách data-access layer khỏi Route
Handler/Server Action, tương tự tinh thần "domain không rời infra" nhưng nhẹ hơn: đặt query function
trong `features/{{feature}}/queries.ts` hoặc `lib/db/`, KHÔNG viết SQL/ORM call rải rác trong Component.

Nếu Next.js là BFF (gọi backend API riêng) — MỌI call ra backend đi qua `lib/api-client/`, KHÔNG gọi
`fetch()` rải rác trong Component với URL hardcode.
