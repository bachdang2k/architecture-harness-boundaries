# Naming Dictionary (Determinism Rules) — Next.js

> **Thiết kế mới, chưa qua port thật — xem [../README.md](../README.md) trước khi dùng.** Naming lint gate
> mô tả dưới đây CHƯA được test trên code TypeScript/React thật — verify kỹ khi lần port Next.js đầu tiên
> chạy `scripts/nextjs/lint-naming.py`.

> **MỤC ĐÍCH**: Đảm bảo output nhất quán khi nhiều agent/session cùng generate code cho boundary này.

---

## Component Naming (BẮT BUỘC — React convention)

| Loại | Pattern | Ví dụ | KHÔNG dùng |
|------|---------|-------|------------|
| Component (Server, mặc định) | PascalCase | `OrderSummary.tsx` | camelCase filename |
| Component (Client, cần phân biệt) | PascalCase + `.client.tsx` suffix (khi cùng feature có cả 2 biến thể) | `OrderSummary.client.tsx` | không phân biệt gây nhầm khi cả 2 tồn tại |
| Custom hook | `use{{Name}}` (camelCase, BẮT BUỘC bắt đầu `use` — React lint rule enforce) | `useOrderStatus` | `getOrderStatus` (không phải hook nếu không dùng React hook API bên trong) |
| Next.js convention file | ĐÚNG TÊN Next.js quy định, KHÔNG đổi | `page.tsx`, `layout.tsx`, `loading.tsx`, `error.tsx`, `route.ts` | tên tự đặt khác — Next.js router không nhận diện |

---

## File-based routing convention (KHÔNG nằm trong banned-list — đặc thù Next.js)

`page.tsx`/`layout.tsx`/`route.ts`/`loading.tsx`/`error.tsx`/`not-found.tsx` là convention file BẮT BUỘC
của Next.js App Router — KHÔNG áp banned-term list cho các tên này dù nghe có vẻ generic (`route.ts` không
vi phạm dù nghe giống banned term kiểu kỹ thuật, vì đây là contract của framework, không phải tên tự đặt).

---

## Variable Names (BẮT BUỘC dùng đúng tên)

| Context | Variable Name | KHÔNG dùng |
|---------|--------------|------------|
| List of entities | `orders` (tên số nhiều cụ thể) | `items`, `data`, `list` |
| Single entity | `order` (tên cụ thể) | `item`, `record`, `obj` |
| Response từ fetch | `response` hoặc `res` | `result`, `ret`, `output` |
| Form state (react-hook-form) | `form` (từ `useForm()`) | `formState` (trùng tên field nội tại của react-hook-form, gây nhầm) |
| Loading state | `isLoading`/`isPending` (boolean, prefix `is`) | `loading`, `pending` (thiếu prefix rõ boolean) |
| Error state | `error` (nullable) | `err`, `errorMsg` (trừ khi rõ ràng là string riêng biệt với error object) |

---

## JSDoc/Comment Patterns (BẮT BUỘC cho export public)

```typescript
/**
 * {{Mô tả ngắn function/hook làm gì}}.
 * @param {{param}} - {{mô tả}}
 * @returns {{mô tả return value}}
 */
export async function createOrderAction(input: CreateOrderInput) { ... }
```

Component thường KHÔNG cần JSDoc đầy đủ (props type đã tự document qua TypeScript interface/type) — chỉ
cần khi component có behavior không hiển nhiên từ props signature.

---

## Server Action / Route Handler Naming (tương đương Command/Handler của Java)

| Artifact | Pattern | Ví dụ ĐÚNG | KHÔNG dùng |
|----------|---------|-----------|------------|
| Server Action (mutation) | `{{verb}}{{Noun}}Action` (camelCase function) | `createOrderAction`, `cancelOrderAction` | `processAction`, `handleSubmit` (không rõ business intent) |
| Route Handler (API endpoint) | Next.js convention `route.ts`, export `GET`/`POST`/... | `export async function POST(request: Request)` | tên tự đặt khác (Next.js router yêu cầu đúng tên method HTTP) |
| Zod schema | `{{noun}}Schema` | `createOrderSchema` | `schema`, `validationSchema` (không rõ đối tượng nào) |
| Query function (Server Component fetch) | `get{{Noun}}` hoặc `fetch{{Noun}}` | `getOrders`, `fetchOrderById` | `loadData`, `fetchData` (quá chung) |

**Package/folder determinism:**
- Server Action: `features/{{feature}}/actions.ts`
- Query function: `features/{{feature}}/queries.ts`
- Zod schema + type: `features/{{feature}}/schema.ts`
- Domain logic thuần: `lib/domain/{{concept}}.ts`

---

## Naming Lint Gate (BẮT BUỘC — enforcement thật, không chỉ doc)

> **Cùng tinh thần Adaptation 3c của Java** — rule cấm tên mơ hồ có gate lint thật. **CHƯA test trên code
> TypeScript/React thật** (xem cảnh báo đầu file) — verify kỹ khi port lần đầu.

**Banned terms** (khi là phần phân biệt DUY NHẤT trong tên component/function/variable, KHÔNG kèm domain
verb/noun rõ nghĩa):

```
Helper, Util, Utils, Manager, Common, Base, Process, Handle, Data
```

**Khác biệt QUAN TRỌNG so với banned-list Java — KHÔNG copy máy móc**:

- **File-based routing convention KHÔNG bị banned**: `page.tsx`, `layout.tsx`, `route.ts` — đây là contract
  bắt buộc của Next.js, không phải tên tự đặt mơ hồ.
- **`Impl` KHÔNG áp dụng** — TypeScript/React không có khái niệm "Impl" như Java (không implement
  interface theo kiểu OOP class-based phổ biến trong component code).
- **Hook prefix `use` KHÔNG bị banned** dù `use` nghe generic — đây là React convention bắt buộc (ESLint
  rule `react-hooks/rules-of-hooks` yêu cầu), không phải tên mơ hồ tự đặt.
- **`data` trong tên có thể chấp nhận được nhiều hơn Java** khi dùng đúng React Query convention
  (`useQuery` trả về field tên `data` theo API của thư viện) — KHÔNG banned khi đây là destructure từ
  return value của library, chỉ banned khi là TÊN TỰ ĐẶT không rõ nghĩa (`function processData()`).

**Ví dụ VI PHẠM** (banned term là phần định danh chính, không rõ domain):
- `orderHelper.ts` ❌ → tên theo domain action cụ thể (vd `orderPriceCalculator.ts`) ✅
- `CommonService` ❌ (nếu code có class-based service, hiếm trong Next.js nhưng có thể xảy ra) → tách theo
  business intent cụ thể ✅
- `processOrder()` ❌ → `createOrderAction()`/`submitOrder()` ✅ (rõ business intent)
- `dataUtils.ts` ❌ → tên theo domain action cụ thể ✅

**KHÔNG vi phạm**:
- `const { data, isLoading } = useQuery(...)` — `data` là field chuẩn của React Query API, không phải
  tên tự đặt.
- `page.tsx`, `route.ts` — Next.js convention file.
- `useOrderStatus` — hook prefix `use` là React convention bắt buộc.

**Cơ chế gate**: script `scripts/nextjs/lint-naming.py` scan `app/**/*.tsx`, `features/**/*.ts(x)`,
`lib/**/*.ts` (loại trừ Next.js convention filename như `page.tsx`/`layout.tsx`/`route.ts`) theo regex
banned-term list trên function/component/variable identifier, fail nếu match mà KHÔNG kèm domain
verb/noun rõ nghĩa. Chi tiết implementation:
[../../../../scripts/nextjs/lint-naming.py](../../../../scripts/nextjs/lint-naming.py) (khi đã tạo — xem
PORT-GUIDE.md cho hướng dẫn tạo lần port đầu tiên, KHÔNG copy máy móc `scripts/java/lint-naming.py` vì
token/syntax shape khác nhau giữa Java và TypeScript).
