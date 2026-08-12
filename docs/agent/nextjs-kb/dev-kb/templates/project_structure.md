# Template — Project Structure (Next.js App Router)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

```text
{{project-name}}/
├── package.json
├── tsconfig.json
├── next.config.ts
├── app/
│   ├── layout.tsx                   # root layout
│   ├── page.tsx                     # root page
│   ├── {{feature}}/
│   │   ├── page.tsx
│   │   ├── layout.tsx
│   │   ├── loading.tsx
│   │   └── error.tsx
│   └── api/
│       └── {{resource}}/
│           └── route.ts             # Route Handler — CHỈ khi cần API endpoint thật ngoài Server Action
├── features/
│   └── {{feature}}/
│       ├── components/
│       │   ├── {{Component}}.tsx           # Server Component
│       │   └── {{Component}}.client.tsx    # Client Component
│       ├── hooks/
│       │   └── use{{Name}}.ts
│       ├── actions.ts                # Server Actions
│       ├── queries.ts                # data-fetching functions
│       ├── schema.ts                 # Zod schema + inferred types
│       └── types.ts
├── lib/
│   ├── domain/                       # business rule thuần TS — CHỈ khi cần (xem architecture-patterns.md)
│   ├── api-client/
│   └── utils/
├── components/                       # shared UI (design system layer)
└── tests/
    └── e2e/                          # Playwright, nếu có
```

**Khác Java rõ rệt**: test file thường nằm CẠNH source file (`Component.test.tsx` cạnh `Component.tsx`)
hoặc trong `__tests__/` cạnh feature — KHÔNG tách cây `src/test` riêng biệt như Java. Xem
[../../test-kb/test-rules.md](../../test-kb/test-rules.md).
