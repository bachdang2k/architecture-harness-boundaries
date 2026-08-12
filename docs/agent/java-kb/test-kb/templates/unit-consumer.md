# Template: Unit — Message Consumer (in-memory inbox, no real broker)

Load khi viết test `layer: unit-consumer`. Test logic consumer bằng cách **gọi handler/dispatch trực
tiếp** với message record — KHÔNG real broker (T6, FORBIDDEN#5). Idempotency dedupe verify qua
**`InMemoryInboxEventRepository` THẬT** (T4, simulate unique-constraint dedupe key); business effect
verify qua fake repo. AssertJ (T3), explicit given/when/then (T2 BẮT BUỘC).

> Đọc `../test-rules.md` trước. Consumer thật:
> `{{base/package/path}}/interfaces/consumer/OrderAcceptedConsumer.java`.
> Inbox fake: `infrastructure/testing/InMemoryInboxEventRepository.java` — `tryClaim(dedupeKey)` trả
> `false` nếu `dedupeKey` đã tồn tại (mô phỏng unique constraint — TTL hay permanent tuỳ HLD target).

```java
package {{base.package}}.interfaces.consumer;

import static org.assertj.core.api.Assertions.assertThat;

import {{base.package}}.domain.model.enums.OrderState;
import {{base.package}}.infrastructure.testing.InMemoryInboxEventRepository;
import {{base.package}}.infrastructure.testing.InMemoryOrderRecordRepository;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * Unit test cho {{Consumer}} — logic xử lý event, KHÔNG real broker (T6).
 * Gọi handle/dispatch trực tiếp với message record + in-memory inbox/repo.
 * TC-ID binding theo docs/test-cases/{{TC-YAML-FILE}}.yaml.
 */
class OrderAcceptedConsumerTest {

    // ── Business effect: event hợp lệ → mutate state qua fake repo ───────────
    @Test
    @DisplayName("TC-FEAT-{{FEAT_PREFIX}}-{{NNN}}-{{MMM}} — order-accepted hợp lệ → tạo OrderRecord REQUESTED")
    void consume_validEvent_createsOrderRecord() {
        // given (T2): fresh fixture mỗi method (T5); message record build từ payload cố định (T7)
        Ctx ctx = new Ctx();
        var message = OrderTestData.orderAcceptedMessage("order-001", "biz-001");

        // when: gọi consumer handler trực tiếp với payload record (no broker)
        ctx.consumer.consume(OrderTestData.toJson(message));

        // then: inbox đã claim dedupe key đúng 1 lần + business effect áp dụng (T13 message)
        assertThat(ctx.inboxRepo.count())
                .as("event hợp lệ claim dedupe key đúng 1 lần")
                .isEqualTo(1);
        var saved = ctx.repository.findById("order-001").orElseThrow();
        assertThat(saved.getState())
                .as("state sau khi consume order-accepted")
                .isEqualTo(OrderState.REQUESTED);   // T14: expected từ AC, không tự tính
    }

    // ── Idempotency: cùng dedupe key lần 2 → no-op ────────────────────────────
    @Test
    @DisplayName("TC-FEAT-{{FEAT_PREFIX}}-{{NNN}}-{{MMM}} — replay cùng dedupe key → dedupe, no double-apply (BR-{{slug}}-001)")
    void consume_duplicateDedupeKey_isIdempotent() {
        // given: cùng 1 dedupe key, deliver 2 lần
        Ctx ctx = new Ctx();
        var message = OrderTestData.orderAcceptedMessage("order-dup", "biz-001");
        String rawPayload = OrderTestData.toJson(message);

        // when: lần 1 claim + apply; lần 2 phải bị inbox dedupe (unique constraint)
        ctx.consumer.consume(rawPayload);
        int afterFirst = ctx.inboxRepo.count();
        ctx.consumer.consume(rawPayload);

        // then: inbox KHÔNG tăng ở lần 2 — dedupe theo cơ chế đã chốt trong HLD target
        assertThat(ctx.inboxRepo.count())
                .as("replay cùng dedupe key không claim thêm inbox row")
                .isEqualTo(afterFirst)
                .isEqualTo(1);
        var saved = ctx.repository.findById("order-dup").orElseThrow();
        assertThat(saved.getRetryCount())
                .as("replay không apply lại → retryCount không đổi")
                .isEqualTo(0);
    }

    // ── Fixture (T5) ─────────────────────────────────────────────────────────
    private static final class Ctx {
        final InMemoryOrderRecordRepository repository = new InMemoryOrderRecordRepository();
        final InMemoryInboxEventRepository inboxRepo = new InMemoryInboxEventRepository();
        final OrderAcceptedConsumer consumer;

        Ctx() {
            // wire inboxRepo + repository vào consumer — KHÔNG real broker/DB
            this.consumer = new OrderAcceptedConsumer(/* handler wired với repository, inboxRepo */);
        }
    }
}
```

> Consumer dedupe theo `inboxRepo.tryClaim(dedupeKey)` — trả `false` nếu đã tồn tại (mô phỏng unique
> constraint DB thật; TTL hay permanent tuỳ HLD target). Nếu consumer thật cần thêm fake khác (vd outbox),
> thêm vào `infrastructure/testing/` (vẫn `src/test`, hợp lệ — FORBIDDEN#8 chỉ cấm `src/main`).

## Checklist
- [ ] Gọi handler/dispatch trực tiếp với record — KHÔNG `@KafkaListenerTest`/`@RabbitListenerTest`/real broker (T6, FORBIDDEN#5).
- [ ] **3 block `// given` / `// when` / `// then`** explicit (T2).
- [ ] Dedupe verify bằng `InMemoryInboxEventRepository.count()` (THẬT) — KHÔNG dựa outbox.count() vô căn cứ (T4).
- [ ] Business effect verify qua fake repo (T4); expected từ AC (T14).
- [ ] Determinism: fixed timestamp nếu bị assert (T15, FORBIDDEN#10).
- [ ] AssertJ + `.as()` message (T3, T13).
- [ ] Fresh `Ctx` mỗi method (T5); method package-private `void` (T10).
- [ ] 1 method = 1 TC-ID, `@DisplayName` đúng format (T1).
