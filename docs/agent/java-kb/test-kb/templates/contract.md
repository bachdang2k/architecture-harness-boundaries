# Template: Contract — Event envelope & schema

Load khi viết test `layer: contract`. Mục tiêu: đảm bảo **producer/consumer cùng một hợp đồng** — verify
event envelope/payload (field tồn tại, kiểu, enum hợp lệ, version) khớp `design/contracts/event/*.md`.
**POJO thuần — KHÔNG infra thật, KHÔNG broker.**

> Đọc `../test-rules.md` + `../test-naming.md` (TC-CONTRACT namespace) trước. Schema source-of-truth là
> `design/contracts/event/*.md` — **copy nguyên** field/enum, KHÔNG đoán.

**Khi nào dùng contract:**
- Event payload có field/enum nghiệp vụ mà downstream boundary phụ thuộc (vd `state` enum, envelope
  fields theo convention TARGET).
- Đổi schema (CR) cần đảm bảo không phá consumer.
- **KHÔNG** dùng để test logic build event (đó là unit-service); contract chỉ verify **hình dạng hợp đồng**.

**Binding:** mỗi contract ↔ ≥1 `TC-CONTRACT-{{FEAT_PREFIX}}-NNN` khai trong `contract_matrix[]` của YAML.
`contract` field nên trỏ event file + field (vd `order-state-changed#state`).

```java
package {{base.package}}.infrastructure.messaging.publisher.statechange;

import static org.assertj.core.api.Assertions.assertThat;

import {{base.package}}.infrastructure.testing.OrderTestData;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/**
 * Contract test cho event {@code order-state-changed} — envelope/payload khớp
 * design/contracts/event/order-state-changed.md. Bind qua contract_matrix trong
 * docs/test-cases/{{TC-YAML-FILE}}.yaml.
 */
class OrderStateChangedContractTest {

    // ── Envelope/payload có đủ field bắt buộc theo contract ────────────────────
    @Test
    @DisplayName("TC-CONTRACT-{{FEAT_PREFIX}}-{{NNN}} — order-state-changed payload đủ field bắt buộc (contract §4)")
    void stateChangedEvent_payload_hasRequiredFields() {
        // given: build event payload qua factory/builder thật (T7) — KHÔNG broker
        var payload = OrderTestData.stateChangedPayload().build();

        // then (T16 one-concept: nhiều field CÙNG payload → soft assert satisfies)
        assertThat(payload).satisfies(p -> {
            assertThat(p.orderId()).as("order_id bắt buộc").isNotNull();
            assertThat(p.businessId()).isNotNull();
            assertThat(p.stateFrom()).isNotBlank();
            assertThat(p.stateTo()).isNotBlank();
        });
    }

    // ── Enum hợp lệ theo hợp đồng (state machine) ───────────────────────────────
    @ParameterizedTest   // T18: biến thể enum → data-table
    @ValueSource(strings = {"INITIATED", "REQUESTED", "SENT", "SUCCEEDED", "FAILED", "PENDING_RETRY"})
    @DisplayName("TC-CONTRACT-{{FEAT_PREFIX}}-{{NNN}} — state chỉ nhận giá trị hợp lệ (BR-order-flow-001)")
    void stateChangedEvent_state_acceptsContractEnum(String state) {
        // given
        var payload = OrderTestData.stateChangedPayload().stateTo(state).build();

        // then: giá trị nằm trong tập enum hợp đồng (T14 expected từ contract)
        assertThat(payload.stateTo()).isIn(
                "INITIATED", "REQUESTED", "SENT", "SUCCEEDED", "FAILED", "PENDING_RETRY");
    }
}
```

## Checklist trước khi commit
- [ ] TC-ID là `TC-CONTRACT-{{FEAT_PREFIX}}-NNN`; khai trong `contract_matrix[]` (KHÔNG `coverage_matrix`).
- [ ] Field/enum/version **copy nguyên từ `design/contracts/event/*.md`** — KHÔNG đoán tên.
- [ ] **POJO thuần** — KHÔNG broker/`@SpringBootTest`/infra (FORBIDDEN#5).
- [ ] Verify **hình dạng hợp đồng** (field tồn tại, kiểu, enum, envelope theo convention TARGET), KHÔNG
      verify business logic build event.
- [ ] **3 block given/when/then** (T2); enum/biến thể → `@ParameterizedTest` (T18).
- [ ] AssertJ (T3); `isIn(...)` cho enum (T19); soft assert cho nhiều field cùng payload (T16).
- [ ] Determinism: fixed instant, không `now`/random (T15).
