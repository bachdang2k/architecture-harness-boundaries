# Template — Server Action (Next.js)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```typescript
// features/{{feature}}/actions.ts
"use server";

import { revalidatePath } from "next/cache";
import { {{noun}}Schema, type {{Noun}}Input } from "./schema";
import { backendFetch } from "@/lib/api-client/backend-client";
import { getSessionOrThrow } from "@/lib/auth";

export type {{ActionName}}Result =
  | { success: true; data: {{ResultType}} }
  | { success: false; error: Record<string, string[]> };

/**
 * {{Mô tả business intent — copy từ FEAT §4 AC}}.
 */
export async function {{actionName}}Action(input: unknown): Promise<{{ActionName}}Result> {
  const session = await getSessionOrThrow(); // tenant/user context từ nguồn đã xác thực (N5)

  const parsed = {{noun}}Schema.safeParse(input);
  if (!parsed.success) {
    return { success: false, error: parsed.error.flatten().fieldErrors };
  }

  try {
    const result = await backendFetch<{{ResultType}}>("/{{resource}}", {
      method: "POST",
      body: JSON.stringify({ ...parsed.data, tenantId: session.user.tenantId }),
    });
    revalidatePath("/{{resource}}"); // BẮT BUỘC sau mutation (N6)
    return { success: true, data: result };
  } catch (err) {
    // KHÔNG expose internal error message ra client — log server-side, trả message an toàn
    console.error("{{actionName}}Action failed", err);
    return { success: false, error: { _form: ["Something went wrong. Please try again."] } };
  }
}
```

**Nguyên tắc**:
- Return type discriminated union (`success: true | false`) — UI xử lý rõ ràng, KHÔNG throw exception ra
  Client Component (Next.js Server Action throw sẽ crash boundary error, mất khả năng hiển thị lỗi
  field-level).
- Session/tenant lấy TRƯỚC khi validate input — nếu unauthorized, fail sớm không cần parse input.
- `revalidatePath` gọi SAU KHI mutation thành công, TRƯỚC KHI return — đảm bảo UI re-render đúng data mới.
