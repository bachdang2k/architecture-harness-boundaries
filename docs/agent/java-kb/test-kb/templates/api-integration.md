# Template: API Integration (chỉ khi boundary có endpoint cần DB/cache thật)

> Verify CHARTER trước — nếu boundary event-driven only, layer này chỉ áp dụng nếu FEAT/HLD yêu cầu
> endpoint với DB/cache thật + MockMvc. Với flow chính (event consume → dispatch → outbox produce), dùng
> `layer: integration` (xem `integration.md`) thay vì layer này.

Nếu cần, base class `AbstractApiIntegrationTest` (nếu tồn tại) theo cùng pattern
`AbstractIntegrationTest` + `@AutoConfigureMockMvc(addFilters=false)`. Business field assertion BẮT BUỘC
qua deserialize + AssertJ trên typed DTO — KHÔNG multi-jsonPath cho business field (T21).

```java
package {{base.package}}.interfaces.rest;

// Chỉ tạo test class này khi thật sự có controller trong scope FEAT hiện tại.
// Pattern: extends AbstractApiIntegrationTest, seed qua JPA factory, performAndExtract + AssertJ.
```

## Checklist (khi áp dụng)
- [ ] Class `extends AbstractApiIntegrationTest` — KHÔNG tự thêm `@AutoConfigureMockMvc`/`@SpringBootTest`.
- [ ] Business field assertion qua deserialize + AssertJ — KHÔNG multi-jsonPath (T21).
- [ ] Happy path seed qua JPA factory (Object-Mother + autowired repository).
- [ ] TC-ID dạng `TC-FEAT-{{FEAT_PREFIX}}-XXX-API-NN`.
