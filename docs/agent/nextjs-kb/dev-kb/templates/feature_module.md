# Template — Feature Module (Next.js)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

Ví dụ đầy đủ 1 feature module tối thiểu (`features/order/`):

```typescript
// features/order/schema.ts
import { z } from "zod";

export const createOrderSchema = z.object({
  customerId: z.string().min(1),
  amount: z.number().positive(),
});
export type CreateOrderInput = z.infer<typeof createOrderSchema>;

export const orderSchema = z.object({
  id: z.string(),
  customerId: z.string(),
  status: z.enum(["PENDING", "CONFIRMED", "CANCELLED"]),
  createdAt: z.string().datetime(),
});
export type Order = z.infer<typeof orderSchema>;
```

```typescript
// features/order/queries.ts
import { orderSchema, type Order } from "./schema";
import { backendFetch } from "@/lib/api-client/backend-client";

export async function getOrders(customerId: string): Promise<Order[]> {
  const data = await backendFetch<unknown[]>(`/orders?customerId=${customerId}`);
  return data.map((item) => orderSchema.parse(item)); // validate response shape thật khớp contract
}
```

```typescript
// features/order/actions.ts
"use server";
import { revalidatePath } from "next/cache";
import { createOrderSchema, type CreateOrderInput } from "./schema";
import { backendFetch } from "@/lib/api-client/backend-client";

export async function createOrderAction(input: CreateOrderInput) {
  const parsed = createOrderSchema.safeParse(input);
  if (!parsed.success) {
    return { error: parsed.error.flatten() };
  }
  const order = await backendFetch("/orders", {
    method: "POST",
    body: JSON.stringify(parsed.data),
  });
  revalidatePath("/orders");
  return { success: true, order };
}
```

```typescript
// features/order/components/OrderList.tsx — Server Component
import { getOrders } from "../queries";

export async function OrderList({ customerId }: { customerId: string }) {
  const orders = await getOrders(customerId);
  return (
    <ul>
      {orders.map((order) => (
        <li key={order.id}>{order.id} — {order.status}</li>
      ))}
    </ul>
  );
}
```

```typescript
// features/order/components/CreateOrderButton.client.tsx — Client Component
"use client";
import { useFormStatus } from "react-dom";
import { createOrderAction } from "../actions";

export function CreateOrderButton({ customerId }: { customerId: string }) {
  return (
    <form action={() => createOrderAction({ customerId, amount: 100 })}>
      <SubmitButton />
    </form>
  );
}

function SubmitButton() {
  const { pending } = useFormStatus(); // disable khi pending — tránh double-submit (coding-rules.md N29)
  return <button type="submit" disabled={pending}>{pending ? "Creating..." : "Create Order"}</button>;
}
```

**Nguyên tắc tổng hợp**: `schema.ts` là single source of truth cho type (client + server dùng chung qua
`z.infer`), `queries.ts` validate response shape bằng chính schema đó (bắt lỗi contract drift sớm),
`actions.ts` validate lại input (KHÔNG tin dữ liệu đã validate ở client), component Server/Client tách rõ
theo nhu cầu interactivity thật.
