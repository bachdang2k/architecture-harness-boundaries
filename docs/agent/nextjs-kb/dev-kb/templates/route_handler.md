# Template — Route Handler (Next.js API endpoint)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

> CHỈ dùng Route Handler khi thật sự cần API endpoint (webhook nhận từ hệ thống ngoài, endpoint public cho
> mobile app khác dùng chung backend Next.js, v.v). MỌI mutation từ chính UI Next.js nên qua Server Action
> thay vì Route Handler (xem coding-rules.md N2).

```typescript
// app/api/{{resource}}/route.ts
import { NextResponse } from "next/server";
import { {{noun}}Schema } from "@/features/{{feature}}/schema";
import { getSessionOrThrow } from "@/lib/auth";

export async function GET(request: Request) {
  try {
    const session = await getSessionOrThrow();
    const { searchParams } = new URL(request.url);
    const customerId = searchParams.get("customerId");
    if (!customerId) {
      return NextResponse.json(
        { error: { code: "missing_param", message: "customerId is required" } },
        { status: 400 }
      );
    }
    const data = await getOrdersFromBackend(customerId, session.user.tenantId);
    return NextResponse.json(data);
  } catch (err) {
    if (err instanceof UnauthorizedError) {
      return NextResponse.json({ error: { code: "unauthorized", message: "..." } }, { status: 401 });
    }
    console.error("GET /api/{{resource}} failed", err);
    return NextResponse.json(
      { error: { code: "internal_error", message: "Something went wrong" } },
      { status: 500 }
    );
  }
}

export async function POST(request: Request) {
  const body = await request.json();
  const parsed = {{noun}}Schema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json(
      { error: { code: "validation_failed", details: parsed.error.flatten() } },
      { status: 400 }
    );
  }
  // ... xử lý, trả response
  return NextResponse.json({ success: true }, { status: 201 });
}
```

**Nguyên tắc**:
- Error response structured JSON nhất quán `{ error: { code, message } }` (coding-rules.md N7) — KHÔNG
  trả plain text hoặc shape khác nhau giữa các endpoint.
- Validate request body/query param BẰNG Zod, cùng schema dùng cho Server Action nếu logic tương đương
  (tránh duplicate validation rule).
- HTTP status code đúng semantic (400 validation, 401 unauthorized, 404 not found, 500 internal) — KHÔNG
  trả 200 kèm `{ error: ... }` trong body (anti-pattern, khó debug qua HTTP-level monitoring).
