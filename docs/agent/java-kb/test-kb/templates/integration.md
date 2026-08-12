# Template: Integration (`AbstractIntegrationTest`, real infra, isolated schema/exchange)

Load khi viết test `layer: integration` — chạy trên DB/broker/cache **thật nhưng isolated** (T6, T11,
T12). `extends AbstractIntegrationTest` để thừa hưởng schema guard + cleanup; `@Tag("integration")` đã có
sẵn ở base. Chạy bằng `./gradlew integrationTest` (KHÔNG `./gradlew test`). Layer này **đắt + chậm** —
chỉ dùng khi thật sự cần real infra; phần lớn behavior nên ở `unit-service` (T17 pyramid).

> Đọc `../test-rules.md` trước. Nếu boundary event-driven only (verify CHARTER trước), integration test
> verify **event consume → dispatch → outbox produce** end-to-end, KHÔNG qua `TestRestTemplate`.

Cơ chế isolation kế thừa từ base (KHÔNG tự làm lại):
- **Schema/exchange test-isolated** — auto setup trong `@BeforeAll`. T12: KHÔNG mutate schema production.
- **DB cleanup** — `@Transactional` + `@Rollback` mỗi method cho writes trong CÙNG thread test.
- **Broker/cache** — embed `testRunId` vào key/routing để filter assertion.

> ⚠️ **CẢNH BÁO async-consume (correctness — T17):** nếu test publish message vào queue thật rồi verify
> consumer đã xử lý, dùng **Awaitility** (`await().atMost(...).until(...)`) — KHÔNG `Thread.sleep` (T15
> FORBIDDEN). Consumer chạy async trên connection factory thread riêng.

```java
package {{base.package}}.integration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.awaitility.Awaitility.await;

import {{base.package}}.domain.model.enums.OrderState;
import {{base.package}}.infrastructure.testing.OrderTestData;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import java.time.Duration;

/**
 * Integration test cho {{Scope}} — real DB/broker/cache trên schema/exchange isolated (T6/T12).
 * Cleanup theo base: @Transactional rollback + testRunId. Chạy: ./gradlew integrationTest.
 * TC-ID binding theo docs/test-cases/{{TC-YAML-FILE}}.yaml.
 */
class DispatchFlowIntegrationTest extends AbstractIntegrationTest {   // @Tag("integration") đã có ở base (T11)

    @Autowired
    MessagePublisher messagePublisher;   // broker template/producer theo TARGET thật

    // ── Happy path: consume event upstream → dispatch → outbox produce ─────────
    @Test
    @DisplayName("TC-SCOPE-{{FEAT_PREFIX}}-{{NAME}}-{{NNN}} — consume order-accepted → OrderRecord REQUESTED + outbox state-changed")
    void consumeAcceptedEvent_dispatchesAndEnqueuesOutbox() {
        // given (T2): publish message thật vào queue test-isolated (embed testRunId để filter)
        String orderId = "order-" + testRunId();
        var message = OrderTestData.orderAcceptedMessage(orderId, "biz-001");
        messagePublisher.publish(testTopic(), testRoutingKey("order-accepted"), OrderTestData.toJson(message));

        // when + then: consumer xử lý async — Awaitility, KHÔNG Thread.sleep (T15)
        await().atMost(Duration.ofSeconds(5)).untilAsserted(() -> {
            var saved = orderRecordRepository.findById(orderId);
            assertThat(saved).as("order được ghi sau khi consume").isPresent();
            assertThat(saved.get().getState()).isEqualTo(OrderState.REQUESTED);
        });

        // outbox row đã enqueue trong CÙNG transaction với state change
        assertThat(outboxEventRepository.findByEventType("order-state-changed"))
                .as("outbox event enqueue sau dispatch")
                .isNotEmpty();
    }

    // ── Idempotency: duplicate order qua queue thật → dedupe ───────────────────
    @Test
    @DisplayName("TC-SCOPE-{{FEAT_PREFIX}}-{{NAME}}-{{NNN}} — duplicate order qua broker → dedupe (BR-{{slug}}-001)")
    void duplicateMessageViaQueue_isDeduped() {
        // given
        String orderId = "order-dup-" + testRunId();
        var message = OrderTestData.orderAcceptedMessage(orderId, "biz-001");
        String raw = OrderTestData.toJson(message);

        // when: publish 2 lần
        messagePublisher.publish(testTopic(), testRoutingKey("order-accepted"), raw);
        await().atMost(Duration.ofSeconds(5)).until(() -> orderRecordRepository.findById(orderId).isPresent());
        messagePublisher.publish(testTopic(), testRoutingKey("order-accepted"), raw);

        // then: KHÔNG spawn row mới, inbox count không tăng
        assertThat(inboxEventRepository.countByDedupeKey(orderId)).as("dedupe theo cơ chế HLD target").isEqualTo(1);
    }
}
```

## Lưu ý vận hành
- Chạy: `./gradlew integrationTest` (suite riêng, KHÔNG nằm trong `test`).
- Schema/exchange test-isolated tự tạo ở `@BeforeAll`. Agent readonly env: KHÔNG chạy gradle / mutate DB
  thật mà phải alert user nếu cần seed/cleanup thủ công.
- KHÔNG override `@Transactional`/`@Rollback`/`@Tag` của base.

## Checklist
- [ ] `extends AbstractIntegrationTest`; KHÔNG tự thêm `@SpringBootTest`/`@Tag` (T6, T11).
- [ ] **3 block `// given` / `// when` / `// then`** explicit (T2).
- [ ] Chỉ chạm schema/exchange test-isolated; embed `testRunId` (T12).
- [ ] Async consume verify qua Awaitility — KHÔNG `Thread.sleep` (T15).
- [ ] AssertJ assertion + `.as()` (T3, T13); expected từ AC/BR (T14).
- [ ] 1 method = 1 TC-ID `TC-SCOPE-{{FEAT_PREFIX}}-...`, `@DisplayName` đúng format (T1).
- [ ] Method package-private `void` (T10); 1 behavior/method (T8).
- [ ] Outbox/inbox mechanism test đúng thiết kế thật đã port — không generic pattern khác (test-rules.md FORBIDDEN#20).
