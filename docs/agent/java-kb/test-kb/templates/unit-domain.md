# Template: Unit — Domain Layer (POJO thuần, bind Business Rule)

Load khi viết test `layer: unit-domain`. Test **domain logic thuần**: aggregate state machine (nếu HLD
quy định forward-only), value-object invariant — **KHÔNG Spring, KHÔNG DB/broker/cache, KHÔNG fake repo**
(domain không phụ thuộc port). Mục tiêu: chứng minh **Business Rule** (`BR-<slug>-001`) ở tầng rẻ nhất,
deterministic, mili-giây.

> Đọc `../test-rules.md` (T1–T22 + §Risk-based scoping) + `../test-naming.md` (TC-RULE namespace)
> trước. Đọc BR canonical tại `design/product/business-rules/BR-*.md`.

**Khi nào dùng unit-domain (KHÔNG cào bằng — "test đủ không test full"):**
- State-machine transition (nếu forward-only theo HLD), retry eligibility logic, dedupe invariant.
- BR có nhánh lỗi rõ (vd invalid transition, quota exceeded).
- **KHÔNG** dùng cho getter/passthrough/boilerplate.

**Binding:** mỗi BR ↔ ≥1 `TC-RULE-{{FEAT_PREFIX}}-NNN` khai trong `br_matrix[]` của YAML (KHÔNG nhét vào
`coverage_matrix` AC).

```java
package {{base.package}}.domain.model.aggregate;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import {{base.package}}.domain.exception.DomainBusinessException;
import {{base.package}}.domain.model.enums.OrderState;
import {{base.package}}.infrastructure.testing.OrderRecordTestData; // Object-Mother (T7)

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * Unit-domain test cho {@link OrderRecord} state machine — POJO thuần, no Spring/fake.
 * Bind Business Rule qua br_matrix trong docs/test-cases/{{TC-YAML-FILE}}.yaml.
 */
class OrderRecordStateMachineTest {   // T10: class package-private OK

    // ── BR-order-flow-001: forward-only, INITIATED → REQUESTED → SENT hợp lệ ───
    @Test
    @DisplayName("TC-RULE-{{FEAT_PREFIX}}-{{NNN}} — INITIATED → REQUESTED → SENT hợp lệ (BR-order-flow-001)")
    void initiatedToSent_validForwardTransition() {
        // given (T7 builder): order mới tạo, state = INITIATED
        OrderRecord order = OrderRecordTestData.initiatedOrder().build();

        // when: transition tuần tự forward-only
        order.markRequested();
        order.markSent("PARTNER-TXN-001");

        // then (T13 .as message; T14 expected là giá trị cụ thể từ BR)
        assertThat(order.getState()).as("state sau markSent").isEqualTo(OrderState.SENT);
    }

    // ── Nhánh lỗi: backward regression bị chặn ──────────────────────────────────
    @Test
    @DisplayName("TC-RULE-{{FEAT_PREFIX}}-{{NNN}} — SENT → REQUESTED (backward) → reject (BR-order-flow-001)")
    void backwardTransition_throws() {
        // given: order đã ở state SENT
        OrderRecord order = OrderRecordTestData.initiatedOrder().build();
        order.markRequested();
        order.markSent("PARTNER-TXN-002");

        // when + then: exception qua assertThatThrownBy (T3) — KHÔNG try/catch + fail
        assertThatThrownBy(() -> order.markRequested())
                .isInstanceOf(DomainBusinessException.class);
        assertThat(order.getState()).as("state không đổi khi reject").isEqualTo(OrderState.SENT);
    }

    // ── PENDING_RETRY là loop-back hợp lệ (nếu domain-model quy định) ───────────
    @Test
    @DisplayName("TC-RULE-{{FEAT_PREFIX}}-{{NNN}} — scheduleRetry từ REQUESTED → PENDING_RETRY (BR-retry-policy-001)")
    void scheduleRetry_fromRequested_setsPendingRetry() {
        // given
        OrderRecord order = OrderRecordTestData.initiatedOrder().build();
        order.markRequested();

        // when
        order.scheduleRetry(OrderRecordTestData.FIXED_INSTANT.plusSeconds(300));

        // then
        assertThat(order.getState()).isEqualTo(OrderState.PENDING_RETRY);
        assertThat(order.getRetryCount()).as("retry_count tăng sau schedule").isEqualTo(1);
    }
}
```

## Checklist trước khi commit
- [ ] TC-ID là `TC-RULE-{{FEAT_PREFIX}}-NNN`; khai trong `br_matrix[]` (KHÔNG `coverage_matrix`).
- [ ] Mỗi method bind ≥1 `BR-<slug>-001` tồn tại trong `design/product/business-rules/*.md`;
      `@DisplayName` nêu BR (T1).
- [ ] **POJO thuần** — KHÔNG `@SpringBootTest`/Spring context, KHÔNG fake repo (FORBIDDEN#5).
- [ ] **3 block `// given` / `// when` / `// then`** (T2); 1 behavior/test (T8).
- [ ] Data qua Object-Mother builder, fixed instant (T7, T15) — KHÔNG inline/`Instant.now()`.
- [ ] State machine: assert đủ `state trước → state sau` + nhánh lỗi không đổi state (T14, nếu HLD quy định forward-only).
- [ ] AssertJ `assertThat`/`assertThatThrownBy` (T3); message `.as` khi không hiển nhiên (T13).
- [ ] CHỈ test rule phức tạp/rủi ro.
