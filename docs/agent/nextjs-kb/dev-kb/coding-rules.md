# GLOBAL RULES — Next.js (App Router)

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.**

## Rule Index (Quick Reference)

| ID | Rule | Category |
|----|------|----------|
| N1 | Server Component mặc định — chỉ thêm `'use client'` khi thật sự cần interactivity (state/effect/event handler) | Architecture |
| N2 | MỌI mutation qua Server Action (`'use server'`), KHÔNG fetch POST/PUT/DELETE trực tiếp từ Client Component tới backend TARGET | Architecture |
| N3 | Validate input bằng Zod (hoặc validator tương đương) NGAY ĐẦU Server Action/Route Handler — KHÔNG tin dữ liệu client dù form đã validate UI | Security |
| N4 | COPY tên field từ data-contract/API contract, không tự đặt tên mới cho request/response type | Entity |
| N5 | Tenant/session context lấy từ session/cookie đã xác thực (middleware/`auth()` helper), KHÔNG tự suy đoán từ client input | Security |
| N6 | `revalidatePath`/`revalidateTag` sau MỌI mutation làm data hiển thị stale — không để UI hiển thị sai sau action thành công | Data |
| N7 | Error response Route Handler dùng structured JSON nhất quán (`{ error: { code, message } }`) | API |
| N8 | Component/hook/type có JSDoc/comment khi export public (từ `lib/`, `components/` dùng chung) | API |
| N12 | Tuân thủ Server/Client Component boundary (xem architecture-patterns.md) | Architecture |
| N13 | Props/state field dùng camelCase (TypeScript/React convention); API JSON field theo contract thật (có thể snake_case nếu backend quy định — map rõ ràng ở boundary, KHÔNG lẫn lộn 2 convention trong cùng 1 object) | Coding |
| N19 | KHÔNG gọi API trong vòng lặp render — batch fetch hoặc dùng data-loader pattern nếu cần N+1 data | Data |
| N20 | Tech stack: xem `library-ref.md` cho version cụ thể — verify `package.json` thật, KHÔNG suy đoán | Config |
| N23 | Không đoán khi thiếu source-of-truth (API contract/data-contract); ghi `missing_input_doc`/`doc_drift` và report blocker | Input |
| N24 | TypeScript strict mode BẮT BUỘC (`strict: true` trong `tsconfig.json`); KHÔNG dùng `any` trừ khi thật sự cần (comment giải thích tại sao) | Coding |
| N25 | Error boundary: dùng `error.tsx` (Next.js convention) cho segment-level error, KHÔNG để lỗi unhandled crash toàn app | Error |
| N26 | Security: KHÔNG log token/session/PII; secret (API key backend) CHỈ dùng ở Server Component/Server Action/Route Handler (server-only), KHÔNG BAO GIỜ expose sang Client Component (biến `NEXT_PUBLIC_*` là public — chỉ dùng cho giá trị an toàn để lộ) | Security |
| N27 | Type field export từ `features/{{feature}}/types.ts` theo đúng data-contract; ID type theo contract thật (string UUID hay number tuỳ backend, KHÔNG suy đoán) | Entity |
| N28 | Server Action KHÔNG trả object lớn không cần thiết — chỉ trả field UI thật sự cần (giảm serialization overhead) | Data |
| N29 | Idempotency: nếu Server Action có thể bị double-submit (double click), disable button khi pending (`useFormStatus`) hoặc dùng idempotency key nếu backend hỗ trợ | Event |
| N31 | External API call qua `lib/api-client/`, KHÔNG hardcode URL rải rác; timeout rõ ràng, retry có giới hạn cho lỗi tạm thời | Integration |
| N32 | Testing: Vitest/Jest cho unit + component test, Playwright cho E2E golden path | Testing |

---

## MUST DO (BẮT BUỘC)

| # | Rule |
|---|------|
| 1 | COPY tên field từ data-contract/API contract, không tự đặt tên mới |
| 2 | Server Component mặc định; `'use client'` chỉ ở component lá cần interactivity |
| 3 | Session/tenant context lấy từ auth helper đã xác thực, không tự suy đoán |
| 4 | Validate input Zod NGAY ĐẦU Server Action/Route Handler |
| 5 | `revalidatePath`/`revalidateTag` sau mutation |
| 6 | Error response Route Handler structured JSON nhất quán |
| 7 | JSDoc/comment cho export public từ `lib/`/`components/` shared |
| 8 | TypeScript strict mode, không `any` không giải thích |
| 9 | `error.tsx` cho segment-level error handling |
| 10 | Secret chỉ dùng server-side, KHÔNG bao giờ vào Client Component/bundle |
| 11 | Server Action idempotency-aware khi có rủi ro double-submit |
| 12 | External call qua `lib/api-client/`, timeout rõ ràng |
| 13 | Integration test cho Server Action/Route Handler khi feature liên quan mutation quan trọng |

---

## FORBIDDEN (CẤM)

| # | Rule | Lý do |
|---|------|-------|
| 1 | Client Component fetch POST/PUT/DELETE trực tiếp tới backend TARGET (bypass Server Action) | Mất CSRF protection built-in, khó audit mutation flow |
| 2 | `'use client'` ở component cha bao trùm cả cây khi chỉ 1 phần nhỏ cần interactivity | Tăng bundle size, mất lợi ích Server Component không cần thiết |
| 3 | Secret/API key trong biến `NEXT_PUBLIC_*` hoặc bất kỳ đường nào lọt vào Client bundle | Secret lộ ra browser — ai cũng đọc được qua devtools |
| 4 | `dangerouslySetInnerHTML` với input chưa sanitize | XSS |
| 5 | `any` type không có comment giải thích | Mất type safety, dễ lỗi runtime |
| 6 | Business logic phức tạp viết thẳng trong JSX/Component render function | Khó test, khó đọc — tách ra `lib/domain/` hoặc hook riêng |
| 7 | Gọi API trong vòng lặp render (N+1 fetch) | Performance — dùng batch/data-loader |
| 8 | Generate code cho flow không nằm trong scope FEAT/HLD hiện tại | Chỉ implement yêu cầu |
| 9 | Log token, session ID, API key, PII nhạy cảm | Security/privacy |
| 10 | Retry lỗi 4xx hoặc business-error-in-200-body downstream | Chỉ retry lỗi tạm thời có giới hạn |
| 11 | Fallback UI im lặng khi fetch fail (không hiển thị gì, không log) | User không biết có lỗi; dùng `error.tsx`/error state rõ ràng |
| 12 | Import chéo giữa 2 `features/{{a}}` và `features/{{b}}` (feature A import trực tiếp component/action của feature B) | Vi phạm feature isolation — dùng `lib/domain/` hoặc `components/` (shared layer) nếu cần dùng chung |

---

## Server Component / Client Component & Server Action

### N1/N12 Chi tiết

- Mặc định MỌI file `.tsx` trong `app/` và `features/*/components/` là Server Component (không cần
  directive).
- `'use client'` PHẢI ở dòng đầu file (trước mọi import) — Next.js compiler yêu cầu.
- Đặt tên file rõ ràng khi có cả 2 biến thể: `OrderSummary.tsx` (Server) vs `OrderSummary.client.tsx`
  (Client) nếu cùng feature cần cả 2 cách render khác nhau cho cùng khái niệm UI.

### N2/N3 Chi tiết: Server Action validate

```typescript
"use server";
import { z } from "zod";

const schema = z.object({
  customerId: z.string().min(1),
  amount: z.number().positive(),
});

export async function createOrderAction(input: unknown) {
  const parsed = schema.safeParse(input);
  if (!parsed.success) {
    return { error: parsed.error.flatten() }; // KHÔNG throw — trả error object cho UI xử lý
  }
  // proceed với parsed.data đã validate
}
```

---

## Security

### N5/N26 Chi tiết

- Session/tenant context: dùng auth helper đã xác thực (NextAuth.js `auth()`, hoặc middleware tự viết
  set header/cookie đã verify) — KHÔNG đọc trực tiếp từ request body/query param không tin cậy.
- `NEXT_PUBLIC_*` env var BỊ INLINE vào client bundle tại build time — chỉ dùng cho giá trị thật sự an
  toàn để public (base URL, feature flag không nhạy cảm). Secret luôn KHÔNG có prefix `NEXT_PUBLIC_`.

---

## Data & Revalidation

### N6 Chi tiết

```typescript
"use server";
import { revalidatePath } from "next/cache";

export async function createOrderAction(input: CreateOrderInput) {
  const order = await createOrder(input);
  revalidatePath("/orders"); // BẮT BUỘC — nếu không, UI hiển thị data cũ (Next.js cache mặc định aggressive)
  return { success: true, orderId: order.id };
}
```

---

## Testing

### N32 Chi tiết

- Unit test cho `lib/domain/`: Vitest/Jest thuần, không cần render React.
- Component test: `@testing-library/react` — test behavior qua user interaction, KHÔNG test implementation
  detail (internal state, method call).
- Integration test cho Server Action/Route Handler: gọi trực tiếp function (Server Action là async
  function bình thường, gọi được trong test) hoặc test qua Route Handler HTTP request giả lập.
- E2E: Playwright cho golden path (nếu cần) — không thuộc DoD mặc định trừ khi FEAT yêu cầu rõ (cùng
  tinh thần DoD chung của harness).

---

## Rule Priority

Khi có xung đột giữa các rule:

1. **Architecture rules** (highest) — Server/Client Component boundary, feature isolation
2. **Security rules** (secret never in Client bundle, validate server-side luôn luôn)
3. **Data consistency rules** (revalidation, idempotency)
4. **Coding rules** (patterns, conventions, TypeScript strict)
5. **Style rules** (naming — với lint gate thật, xem `naming-rules.md`)
