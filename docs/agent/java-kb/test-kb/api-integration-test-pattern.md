# API Integration Test Pattern — {{BOUNDARY_NAME}} (Java)

> **Adaptation note**: đúc kết từ 3 lần port harness Java thật. SOURCE gốc có REST API công khai nên
> `api-integration` là DoD chính cho phần lớn feature. Nếu boundary hiện tại **KHÔNG có REST API công
> khai** (verify CHARTER §NON-NEGOTIABLES trước khi giả định — event-driven only: consume event, dispatch
> external HTTP, produce event), layer `api-integration` hiếm dùng; DoD chính cho flow end-to-end là
> **`layer: integration`** (xem `templates/integration.md`) — verify consume event → dispatch → outbox
> produce, KHÔNG qua MockMvc/HTTP.

## Khi nào thật sự cần api-integration

Chỉ khi FEAT/HLD yêu cầu rõ 1 endpoint (public hoặc internal/admin/actuator) cần test qua MockMvc +
DB/cache thật (hiếm nếu boundary event-driven — ví dụ debug endpoint để query trạng thái theo ID cho
Ops). Nếu không có endpoint như vậy trong scope, **bỏ qua layer này hoàn toàn** — không fabricate
coverage giả.

## Gotchas khi áp dụng (nếu có endpoint)

- **G1**: Đọc response DTO thật TRƯỚC khi viết assertion — confirm field name đúng, KHÔNG suy đoán.
- **G2**: `flushJpa` (hoặc tương đương) BẮT BUỘC GIỮA MockMvc dispatch (write) và mọi raw SQL query sau đó.
- **G3**: Nếu boundary có context propagation tương tự AuditContext (business_id từ envelope/token), push
  context trong `@BeforeEach`.
- **G4**: KHÔNG seed aggregate qua MockMvc POST API (không có, và dù có cũng nên seed trực tiếp qua JPA
  factory cho tốc độ).
- **G5**: KHÔNG `@WithMockUser`/fake JWT trừ khi boundary thật sự dùng JWT-based auth cho endpoint đó —
  verify contract thật trước khi giả định.
- **G6**: TC-ID dùng suffix `-API-NN` (vd `TC-FEAT-{{FEAT_PREFIX}}-XXX-API-01`).
- **G7**: Business field qua `performAndExtract`-tương-đương + AssertJ; jsonPath ≤ 30%.
- **G8**: Seed qua shared JPA-based helper trong base test class — KHÔNG duplicate raw SQL INSERT giữa
  test class.

## Verification command mẫu (khi có test class api-integration mới)

```bash
./gradlew integrationTest --tests "*<XxxApiIntegrationTest>*"
```

Paste output tail (`N tests, 0 failures`) vào commit body dưới dòng `Self-run evidence:` — bắt buộc theo
`test-rules.md` FORBIDDEN#19.
