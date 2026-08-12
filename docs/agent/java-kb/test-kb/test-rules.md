# Test Coding Rules — {{BOUNDARY_NAME}} (Java)

> Đúc kết từ 3 lần port harness Java thật — xem [../README.md](../README.md).

Đọc file này TRƯỚC KHI viết bất kỳ JUnit test code nào. Owner: `agent-testauthor-{{BOUNDARY_NAME}}`
(`/test-author-agent`).

> **Phân biệt với `dev-kb/coding-rules.md`**: dev-kb là rule cho PRODUCTION code (`src/main`). test-kb là
> rule cho TEST code (`src/test`). Test-author CHỈ áp test-kb; KHÔNG sửa `src/main`.

> **File này có 2 phần:**
> - **Part A — Canonical rule index (T1–T22 + FORBIDDEN#1–20):** narrative + lý do, conflict priority.
>   ĐỌC TRƯỚC khi viết test.
> - **Part B — Acceptance checklist rules (R-XX-NNN):** atomic YES/NO rules extract từ từng
>   template/naming/pattern doc, dùng làm gate cho test code review. Mỗi rule reference template gốc.

---

## Nguyên lý nền (BẮT BUỘC đọc — định hình mọi rule)

> **Test là spec thực thi được. Người review phải hiểu hành vi được đảm bảo CHỈ bằng đọc test, không
> cần đọc implementation.**

Test code tối ưu cho **human-review ergonomics** + **maintainability**. Mọi rule T1-T22 phục vụ nguyên lý
này: test phải đọc như tài liệu hành vi, deterministic, và không mục nát khi domain đổi.

### Risk-based scoping — "test đủ không test full"

- **Confidence > coverage.** KHÔNG cào bằng test mọi class/AC. Chọn **layer rẻ nhất đủ chứng minh** hành
  vi, dừng khi đủ confidence.
- **Risk tier quyết định bắt buộc/defer** (gán per-AC trong `coverage_matrix[].risk` bởi designer):
  - `high` (retry transport / state-machine transition / concurrency / dedupe / outbox atomicity /
    security-sensitive logic) → **BẮT BUỘC** ≥1 happy + ≥1 negative nếu có nhánh lỗi.
  - `medium` (mapping có nhánh, validation): nên cover; defer phải có justification.
  - `low` (getter/passthrough, boilerplate): defer tự do.
- **Layer ⊥ Traceability:** 1 AC có thể cover bởi mix nhiều layer; domain rule phức tạp → bổ sung
  `unit-domain` (bind BR qua `br_matrix`); event contract → `contract` (bind qua `contract_matrix`).
- Chi tiết taxonomy + DoD risk-tiered: [../dod.md](../dod.md).

# Part A — Canonical Rule Index (T1–T22 + FORBIDDEN)

## Rule Index

| ID | Rule | Category |
|----|------|----------|
| T1 | 1 test method = 1 TC-ID. `@DisplayName("TC-<ID> — <mô tả VN>")` bind tới YAML test case (xem `test-naming.md`). Validator `scripts/java/check-test-coverage.sh` là gate | Binding |
| T2 | **BẮT BUỘC** 3 block `// given: <mô tả>`, `// when: <mô tả>`, `// then: <mô tả>` trong MỖI test. CẤM để trống `// given:`; blank line trước mỗi marker; mô tả dùng ngôn ngữ domain/business — KHÔNG lặp tên method | Structure |
| T3 | Assertion dùng **AssertJ `assertThat(...)` ONLY**. CẤM `require`/`assertEquals` tự chế, CẤM `org.junit.jupiter.api.Assertions.*` | Assertion |
| T4 | Repository/port dùng **in-memory fake** (`infrastructure/testing/InMemory*`). Mockito `mock` chỉ cho external boundary thật (WebClient tới external system) khi không có fake | Fixture |
| T5 | Mỗi `@Test` **độc lập** — tạo fresh fixture/context trong từng method. **CẤM shared mutable static state** giữa các test | Isolation |
| T6 | unit/slice KHÔNG dùng infra thật. Test cần DB/broker/cache thật = **integration** → `@Tag("integration")` + `extends AbstractIntegrationTest`, chạy qua `./gradlew integrationTest` | Layer |
| T7 | Test data qua **Builder/Object-Mother tập trung** (`{{Entity}}TestData.someState()....build`, per-scope `<Scope>TestData` khi cần) — default hợp lệ + `.with*` override field cần thiết. CẤM rải magic literal / inline construction | Data |
| T8 | 1 behavior / 1 test method. CẤM `if`/`for` giấu assertion; CẤM gộp nhiều behavior unrelated trong 1 method | Structure |
| T9 | CẤM `@Disabled` không kèm blocker doc reference (handoff / plan). Mirror dev FORBIDDEN#15 | Gap |
| T10 | Test method là **package-private** (`void mName`, KHÔNG `private`/`static`/`public`). Helper/factory được phép `private static` | Convention |
| T11 | Layer phải khớp `layer` field trong YAML — enum hợp lệ (canonical `_TEMPLATE-TC.yaml`): `unit-domain` / `unit-service` / `unit-consumer` / `unit-mapper` / `slice-controller` / `contract` / `integration` / `api-integration` / `e2e-api` / `repo`. slice dùng `@WebMvcTest` nếu có endpoint; consumer test dùng in-memory inbox | Layer |
| T12 | **readonly env**: CẤM mutate DB/broker/cache thật ngoài test schema/exchange. unit dùng fake; integration dùng isolated schema/exchange (`AbstractIntegrationTest`) | Security |
| T13 | Assertion message (AssertJ `.as("...")`/`.describedAs("...")`) khi assert không hiển nhiên | Readability |
| T14 | KHÔNG copy business logic của production vào test để "tự tính expected" — expected phải là giá trị cụ thể từ AC/spec/BR | Correctness |
| T15 | **Determinism**: CẤM `Instant.now`/`LocalDate.now`/`new Random`/`UUID.randomUUID` cho giá trị bị assert. Dùng fixed value. Async CẤM `Thread.sleep` → dùng Awaitility | Determinism |
| T16 | **One concept / test**: nhiều field của CÙNG 1 object → soft assert `assertThat(obj).satisfies(o -> {...})` hoặc `SoftAssertions` (1 test = 1 concept) | Assertion |
| T17 | **Test pyramid**: ưu tiên `unit-service` (in-memory, mili-giây) — phần lớn test. `slice` cho web/serialization nếu có. `integration` ít, đắt (real infra) | Layer |
| T18 | **Parameterized cho biến thể**: nhiều case gần giống (cùng act, khác input/expected) → `@ParameterizedTest @MethodSource` thay vì N method copy-paste | Structure |
| T19 | **Assertion idiom**: collection dùng `containsExactly`/`containsExactlyInAnyOrder`; `BigDecimal` dùng `isEqualByComparingTo`; CẤM assert trên log message text; CẤM test private method | Assertion |
| T20 | **Config / `@Bean` factory test**: KHÔNG assert giá trị config **mặc định** (literal magic number). Chỉ verify **invariant kiến trúc**: bean lấy giá trị TỪ properties (config-driven) | Value-of-test |
| T21 | **jsonPath ≤ 30% — prefer deserialize+AssertJ** (nếu có endpoint cần test): jsonPath chỉ cho HTTP status + envelope + error envelope nhỏ. Business field BẮT BUỘC qua deserialize+AssertJ | Assertion |
| T22 | **Integration test seed via JPA factory cho happy path; raw JDBC/SQL CHỈ cho edge state**: seed qua centralized factory + autowired repository → JPA path. Raw SQL CHỈ cho state mà domain reject by-design, timestamp precision, hoặc bulk seed lớn. Mỗi raw SQL seed BẮT BUỘC comment `// SQL: <reason edge>` | Data |

---

## FORBIDDEN

| # | KHÔNG làm | Lý do |
|---|-----------|-------|
| 1 | Custom assert helper (`require`, `assertEquals` tự chế) | Dùng AssertJ (T3) |
| 2 | `org.junit.jupiter.api.Assertions.*` | Dùng AssertJ thay JUnit assert (T3) |
| 3 | Shared mutable `static` field giữa test method | Phá isolation (T5) |
| 4 | `main`-runner style (`public static void main`) | Mọi test là `@Test` JUnit 5 — chạy qua `./gradlew test` |
| 5 | Infra thật (DB/broker/cache) trong unit/slice | Phải `@Tag("integration")` + `AbstractIntegrationTest` (T6) |
| 6 | `@Disabled` không blocker doc | Test gap không track được (T9) |
| 7 | Mockito mock cho repository/port đã có in-memory fake | Fake deterministic + reuse (T4) |
| 8 | Sửa file ngoài `src/test/java/**` | Boundary: production change → `dev-agent` |
| 9 | Sinh/sửa YAML test case (`docs/test-cases/*.yaml`) | Đó là `test-designer-agent` |
| 10 | `Instant.now`/`Random`/`UUID.randomUUID`/`Thread.sleep` cho giá trị bị assert | Flaky (T15) |
| 11 | Assert trên log message text; test private method | Brittle (T19) |
| 12 | Đẩy test không cần infra vào integration layer | Suite chậm, sai pyramid (T17) |
| 13 | `// given:` / `// when:` / `// then:` không có mô tả (để trống sau dấu `:`) | Mất traceability (T2a) |
| 14 | Thiếu blank line giữa các GWT block | Mất visual separation (T2b) |
| 15 | Assert giá trị config **mặc định** trong test `@Bean`/config | Test framework wiring + brittle (T20) |
| 16 | Multi-`jsonPath` assertion cho business field | Brittle, no type safety (T21) |
| 17 | Duplicate raw SQL INSERT statement copy-paste giữa 2+ test class | Phá DRY, schema drift (T22) |
| 18 | Raw SQL cho happy path seed khi JPA factory đã có | T22 violation |
| 19 | Claim "test ready" khi chưa run `integrationTest` cho test class mới | Compile success ≠ test runtime success. **BẮT BUỘC** chạy `./gradlew integrationTest --tests "*<NewTest>*"` VÀ paste output tail vào commit body dưới dòng `Self-run evidence:` |
| 20 | Test giả lập outbox/inbox mechanism khác với thiết kế thật đã port | Phải mirror đúng cơ chế đã port trong `dev-kb/library-ref.md §4` — không test theo pattern khác không match HLD |

---

## Rule Priority (khi conflict)

1. Isolation (T5) + readonly env (T12) + determinism (T15) — không bao giờ hi sinh
2. TC-ID binding (T1) — gate validator
3. Assertion correctness (T14) + AssertJ (T3) + idiom (T16, T19)
4. Review ergonomics: given-when-then (T2) + one-concept (T16) + naming (T10)
5. Structure (T8, T17, T18) + readability (T13)

---

## Test layers (T11)

| Layer (YAML) | Cơ chế | Base / annotation | Chạy bởi |
|---|---|---|---|
| `unit-domain` | Domain/value-object/rule thuần (no Spring/DB/fake) — bind BR qua `br_matrix` (vd state machine forward-only) | POJO class, `@Test` | `./gradlew test` |
| `unit-service` | Application handler + in-memory fake repo/port | POJO class, `@Test` | `./gradlew test` |
| `slice-controller` | Web layer slice (chỉ nếu có endpoint) | `@WebMvcTest` + `@MockitoBean`/`@MockBean` service | `./gradlew test` |
| `unit-consumer` | Message consumer/ingestion logic | In-memory inbox fake + dispatch call trực tiếp | `./gradlew test` |
| `unit-mapper` | Mapper/projection thuần (domain↔DTO/message shape) | POJO class, `@Test` | `./gradlew test` |
| `contract` | Verify event envelope/schema (field/enum/version) theo `design/contracts/event/*.md` — bind qua `contract_matrix` | POJO class, `@Test` | `./gradlew test` |
| `integration` | Real DB/broker/cache isolated, gọi service trực tiếp | `@Tag("integration")` + `extends AbstractIntegrationTest` | `./gradlew integrationTest` |
| `api-integration` | Real DB/cache + MockMvc qua controller (nếu có) | `@Tag("integration") + @Tag("api-integration")` | `./gradlew integrationTest` |
| `e2e-api` | End-to-end qua flow thật | `@Tag("e2e")` + base e2e | `./gradlew integrationTest` |
| `repo` | Persistence adapter / repository slice trên DB thật | `@DataJpaTest` (nếu tương thích) hoặc `extends AbstractIntegrationTest` | `./gradlew integrationTest` |

> `unit-domain` = POJO thuần test domain logic phức tạp/rủi ro (state machine, retry eligibility, quota
> logic); KHÔNG dùng `@SpringBootTest`. `contract` = đảm bảo producer/consumer cùng hợp đồng event.

---

## Canonical seed helper pattern (T22 implementation — 4-part bundle)

Khi viết / sửa `*IntegrationTest` cần seed aggregate, BẮT BUỘC extract seed logic vào shared helper trong
base test class. 4-part bundle:

| Failure mode | Root cause | Fix |
|---|---|---|
| `IllegalStateException: not found` khi save | Custom JPA adapter treat `id != null` = UPDATE path | `.idNull` builder method (nếu ID app-gen) |
| UNIQUE constraint violation khi seed nhiều aggregate | Builder default set unique field thành constant | Override mọi UNIQUE field với value unique-per-call |
| Subsequent raw SQL seed fail hoặc trả empty | `FlushMode.AUTO` không trigger flush trước raw JDBC | `em.flush` ngay sau `repository.save` |
| JPA cache stale sau raw SQL UPDATE | Persistence context cache entity ở state cũ | `em.clear` sau raw SQL UPDATE |

```java
// Canonical implementation (place trong project's AbstractIntegrationTest)
@Autowired protected OrderRecordRepository orderRecordRepository;
@PersistenceContext protected EntityManager em;
@Autowired protected JdbcTemplate jdbc;

protected OrderRecord seedInitiatedOrder(String orderIdHint) {
    OrderRecord order = OrderRecordTestData.initiatedOrder
        .orderId(orderIdHint)             // unique per call
        .build();
    OrderRecord saved = orderRecordRepository.save(order);
    em.flush();                       // visible to subsequent JDBC + FK checks
    return saved;
}
```

### Checklist khi viết shared seed helper mới

- [ ] Override mọi field có UNIQUE constraint trong test scope
- [ ] `em.flush()` sau `save` cho happy path
- [ ] `em.clear()` sau raw SQL `UPDATE` nếu test sau đó query qua JPA
- [ ] Edge raw SQL kèm comment `// SQL: <reason — vì sao bypass>`
- [ ] Helper return aggregate (caller capture ID); KHÔNG return void
- [ ] **Run `./gradlew integrationTest --tests "*<NewTest>*"` thực sự trước commit** (FORBIDDEN#19)

---

# Part B — Acceptance Checklist Rules (per-template)

> Atomic rules để review test code có matching template không. Mỗi rule = YES/NO. Reference cuối mỗi
> rule link tới `## References` cùng file.

## 1. Unit Domain Test Rules (`layer: unit-domain`)

- [ ] R-UD-001: Class là POJO thuần — KHÔNG `@SpringBootTest`, KHÔNG `@ExtendWith(MockitoExtension.class)` [\[1\]](#ref-1)
- [ ] R-UD-002: TC-ID dạng `TC-RULE-{{FEAT_PREFIX}}-NNN`, bind trong `br_matrix[]` của YAML [\[1\]](#ref-1)[\[8\]](#ref-8)
- [ ] R-UD-003: Mỗi test method bind ≥1 `BR-<slug>-001` tồn tại trong `design/product/business-rules/*.md`; BR ID xuất hiện rõ trong `@DisplayName` [\[1\]](#ref-1)
- [ ] R-UD-004: Test data dựng qua Object-Mother tập trung — KHÔNG inline construction / magic literal [\[1\]](#ref-1)
- [ ] R-UD-005: Timestamp dùng fixed constant — KHÔNG `Instant.now`/`LocalDate.now` (T15) [\[1\]](#ref-1)
- [ ] R-UD-006: State-machine test assert đủ cặp **state trước → state sau** (nếu HLD quy định forward-only); nhánh lỗi assert state KHÔNG đổi sau reject [\[1\]](#ref-1)
- [ ] R-UD-007: Test method package-private, `void` (T10) [\[1\]](#ref-1)
- [ ] R-UD-008: CHỈ test rule phức tạp/rủi ro (state machine, retry eligibility, dedupe, quota) — KHÔNG cào bằng getter/passthrough [\[1\]](#ref-1)

## 2. Unit Service Test Rules (`layer: unit-service`)

- [ ] R-US-001: Class POJO, KHÔNG Spring context [\[2\]](#ref-2)
- [ ] R-US-002: Repository/port wire bằng `InMemory*` fake — KHÔNG `Mockito.mock(...)` cho repo có fake (FORBIDDEN#7) [\[2\]](#ref-2)
- [ ] R-US-003: Mỗi test method tạo fresh fixture — KHÔNG `static` mutable shared (T5) [\[2\]](#ref-2)
- [ ] R-US-004: TC-ID dạng `TC-FEAT-{{FEAT_PREFIX}}-NNN-MMM`; `@DisplayName` format `"TC-... — <mô tả VN>"` (T1) [\[2\]](#ref-2)[\[8\]](#ref-8)
- [ ] R-US-005: AssertJ `assertThat`/`assertThatThrownBy` ONLY (T3/FORBIDDEN#1,#2) [\[2\]](#ref-2)
- [ ] R-US-006: Method package-private `void mName` (T10) [\[2\]](#ref-2)
- [ ] R-US-007: 3 block `// given:` / `// when:` / `// then:` với mô tả VN inline + blank line trước mỗi marker (T2) [\[2\]](#ref-2)

## 3. Unit Consumer Test Rules (`layer: unit-consumer`)

- [ ] R-UC-001: KHÔNG real broker — gọi handler/dispatch trực tiếp với event record (T6/FORBIDDEN#5) [\[3\]](#ref-3)
- [ ] R-UC-002: Idempotency dedupe verify qua `InMemoryInboxEventRepository` THẬT (unique constraint simulation) — KHÔNG dựa outbox.count vô căn cứ [\[3\]](#ref-3)
- [ ] R-UC-003: Business effect verify qua in-memory fake repo — KHÔNG DB thật [\[3\]](#ref-3)
- [ ] R-UC-004: Idempotent test deliver cùng dedupe key 2 lần và assert inbox row count KHÔNG tăng ở lần 2 [\[3\]](#ref-3)
- [ ] R-UC-005: Expected value (state, retry_count) lấy từ AC/BR — KHÔNG tự tính trong test (T14) [\[3\]](#ref-3)
- [ ] R-UC-006: 3 block GWT explicit (T2) [\[3\]](#ref-3)

## 4. Slice Controller Test Rules (`layer: slice-controller`)

> Chỉ áp dụng nếu boundary có endpoint cần test — verify CHARTER trước khi giả định layer này áp dụng.

- [ ] R-SC-001: Annotated `@WebMvcTest({{Controller}}.class)` — KHÔNG `@SpringBootTest` [\[4\]](#ref-4)
- [ ] R-SC-002: Service dependency mock bằng `@MockitoBean` (Spring Boot ≥3.4) hoặc `@MockBean` [\[4\]](#ref-4)
- [ ] R-SC-003: Stub/verify dùng BDDMockito `given(...).willReturn(...)` [\[4\]](#ref-4)
- [ ] R-SC-004: `MockMvc` autowired; KHÔNG khởi động DB/broker/cache [\[4\]](#ref-4)

## 5. Integration Test Rules (`layer: integration`)

- [ ] R-IT-001: Class `extends AbstractIntegrationTest` — KHÔNG tự thêm `@SpringBootTest`/`@Tag` [\[5\]](#ref-5)
- [ ] R-IT-002: Chỉ chạm schema/exchange test-isolated; embed `testRunId` cho broker/cache key isolation (T12) [\[5\]](#ref-5)
- [ ] R-IT-003: Seed qua autowired repository THẬT + Object-Mother builder — KHÔNG raw SQL cho happy path (T22) [\[5\]](#ref-5)
- [ ] R-IT-004: TC-ID dạng `TC-SCOPE-{{FEAT_PREFIX}}-<NAME>-NNN`; bind trong `coverage_matrix` AC [\[5\]](#ref-5)[\[8\]](#ref-8)
- [ ] R-IT-005: Outbox drain test verify broker publish thật (Testcontainers) hoặc verify outbox row transition `PENDING→PUBLISHED` qua repository nếu broker publish out-of-scope cho layer này [\[5\]](#ref-5)

## 6. Contract Test Rules (`layer: contract`)

- [ ] R-CTR-001: Class POJO thuần — KHÔNG broker thật, KHÔNG `@SpringBootTest` (FORBIDDEN#5) [\[7\]](#ref-7)
- [ ] R-CTR-002: TC-ID dạng `TC-CONTRACT-{{FEAT_PREFIX}}-NNN`; bind trong `contract_matrix[]` [\[7\]](#ref-7)[\[8\]](#ref-8)
- [ ] R-CTR-003: Field name / enum value / version **copy nguyên từ `design/contracts/event/*.md`** — KHÔNG đoán tên [\[7\]](#ref-7)
- [ ] R-CTR-004: Verify HÌNH DẠNG hợp đồng (field tồn tại, kiểu, enum hợp lệ, envelope theo convention TARGET) — KHÔNG verify business logic build event [\[7\]](#ref-7)
- [ ] R-CTR-005: Enum variants → `@ParameterizedTest @ValueSource` (T18) [\[7\]](#ref-7)
- [ ] R-CTR-006: Determinism: fixed instant, không `now`/random (T15) [\[7\]](#ref-7)

## 7. Test Naming Rules

Xem chi tiết: [test-naming.md](test-naming.md).

## 8. Outbox/Inbox Test Pattern Rules

- [ ] R-OI-001: Outbox drain test PHẢI verify đúng state machine (vd 4-state) và backoff formula đã chốt trong HLD — KHÔNG test theo generic outbox pattern khác [\[10\]](#ref-10)
- [ ] R-OI-002: Inbox dedupe test PHẢI verify đúng cơ chế đã chốt (unique constraint hoặc TTL) — insert duplicate → assert exception/no-op bắt được và business processing KHÔNG chạy lần 2 [\[10\]](#ref-10)
- [ ] R-OI-003: Outbox insert test PHẢI verify atomicity trong CÙNG transaction với state change nghiệp vụ (test rollback scenario: nếu state update fail, outbox row cũng KHÔNG được persist) [\[10\]](#ref-10)

---

## Open Questions / Conflicts

Không phát hiện conflict nội tại giữa templates tại thời điểm port. Layer `slice-controller` và
`api-integration` hiếm dùng cho boundary event-driven only — giữ lại cho tương lai (internal
actuator/admin endpoint) nhưng không bắt buộc coverage nếu CHARTER khẳng định boundary không có API.

**Lưu ý vận hành:**

- Part A (T1–T22 + FORBIDDEN) là canonical narrative — đọc TRƯỚC khi viết test.
- Part B (R-XX-NNN) là gate review nhanh.
- Khi conflict giữa Part A rule (Tx) và Part B rule (R-XX): Part A win.
- Khi template update → update Part B tương ứng (sync).

## References

- <a id="ref-1"></a>**[1]** [Unit Domain Template](templates/unit-domain.md)
- <a id="ref-2"></a>**[2]** [Unit Service Template](templates/unit-service.md)
- <a id="ref-3"></a>**[3]** [Unit Consumer Template](templates/unit-consumer.md)
- <a id="ref-4"></a>**[4]** [Slice Controller Template](templates/slice-controller.md)
- <a id="ref-5"></a>**[5]** [Integration Template](templates/integration.md)
- <a id="ref-6"></a>**[6]** [API Integration Template](templates/api-integration.md)
- <a id="ref-7"></a>**[7]** [Contract Template](templates/contract.md)
- <a id="ref-8"></a>**[8]** [Test Naming](test-naming.md)
- <a id="ref-9"></a>**[9]** [API Integration Test Pattern](api-integration-test-pattern.md)
- <a id="ref-10"></a>**[10]** [Messaging Kit Template](../dev-kb/templates/messaging_kit.md)
