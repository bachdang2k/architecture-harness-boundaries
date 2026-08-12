# Template: Unit — Application Handler Layer (in-memory fake + AssertJ)

Load khi viết test `layer: unit-service`. POJO class, KHÔNG Spring context. Wire Handler thật với
`InMemory*` fakes (T4), AssertJ `assertThat` (T3), **explicit given/when/then** (T2 BẮT BUỘC), fresh
`Ctx` mỗi method (T5). Layer này chiếm phần lớn suite — ưu tiên ở đây trước integration (T17 pyramid).

> Đọc `../test-rules.md` (T1–T22 + FORBIDDEN) trước.

In-memory fake dự kiến tại `src/test/java/{{base/package/path}}/infrastructure/testing/`:
`InMemoryOrderRecordRepository`, `InMemoryOutboxEventRepository`, `InMemoryInboxEventRepository`.

```java
package {{base.package}}.application.handler;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import {{base.package}}.application.command.DispatchOutboundMessageCommand;
import {{base.package}}.application.result.DispatchResult;
import {{base.package}}.domain.model.enums.OrderState;
import {{base.package}}.infrastructure.testing.*;   // in-memory fakes (T4)

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * Unit test cho {{Handler}} — application-layer thuần, no Spring.
 * TC-ID binding theo docs/test-cases/{{TC-YAML-FILE}}.yaml.
 */
class DispatchOutboundMessageHandlerTest {   // T10: class package-private OK

    // ── Happy path ──────────────────────────────────────────────────────────
    @Test
    @DisplayName("TC-FEAT-{{FEAT_PREFIX}}-{{NNN}}-{{MMM}} — {{mô tả VN ngắn}}")   // T1 binding
    void dispatch_validCommand_createsRequestedOrder() {
        // given (T2): fresh Ctx mỗi method — KHÔNG shared static state (T5)
        Ctx ctx = new Ctx();
        var command = new DispatchOutboundMessageCommand("order-001", "biz-001", "SMS",
                "+840000000000", "tpl-001");

        // when
        DispatchResult result = ctx.handler.handle(command);

        // then (T3 AssertJ, T13 .as() message, T14 expected là giá trị cụ thể từ AC)
        assertThat(result.state()).as("state sau dispatch").isEqualTo(OrderState.REQUESTED);
        // T16 one-concept: nhiều field của CÙNG 1 object → soft assert
        assertThat(ctx.repository.findById("order-001")).isPresent().get().satisfies(saved -> {
            assertThat(saved.getBusinessId()).isEqualTo("biz-001");
            assertThat(saved.getRetryCount()).isEqualTo(0);
        });
    }

    // ── Negative case ───────────────────────────────────────────────────────
    @Test
    @DisplayName("TC-FEAT-{{FEAT_PREFIX}}-{{NNN}}-{{MMM}} — {{mô tả lỗi VN}}")
    void dispatch_blankOrderId_throws() {
        // given
        Ctx ctx = new Ctx();
        var command = new DispatchOutboundMessageCommand("", "biz-001", "SMS",
                "+840000000000", "tpl-001");

        // when + then: exception qua assertThatThrownBy (T3) — KHÔNG try/catch + fail
        assertThatThrownBy(() -> ctx.handler.handle(command))
                .isInstanceOf({{base.package}}.domain.exception.DomainBusinessException.class);
    }

    // ── Fixture (T5: tạo fresh mỗi @Test; helper được phép private/static per T10) ──
    private static final class Ctx {
        final InMemoryOrderRecordRepository repository = new InMemoryOrderRecordRepository();
        final DispatchOutboundMessageHandler handler;

        Ctx() {
            this.handler = new DispatchOutboundMessageHandler(repository /*, mapper, ... */);
        }
    }
}
```

## Checklist trước khi commit
- [ ] 1 method = 1 TC-ID, `@DisplayName` đúng format (T1, test-naming.md).
- [ ] **3 block `// given` / `// when` / `// then`** explicit trong MỖI test (T2).
- [ ] Test data qua Object-Mother builder — KHÔNG inline construction / magic literal (T7).
- [ ] **Determinism**: timestamp dùng fixed constant — KHÔNG `Instant.now()`/`Random`/`UUID.randomUUID()` (T15, FORBIDDEN#10).
- [ ] Nhiều field của CÙNG 1 object → **soft assert** `assertThat(obj).satisfies(o -> {...})` (T16).
- [ ] AssertJ `assertThat`/`assertThatThrownBy` — KHÔNG `require()`/JUnit Assertions (T3, FORBIDDEN#1,#2).
- [ ] Repo/port = in-memory fake; Mockito chỉ cho external boundary thật (WebClient) (T4, FORBIDDEN#7).
- [ ] Fresh `Ctx` mỗi method, no shared mutable static (T5, FORBIDDEN#3).
- [ ] Method package-private `void`; helper/factory mới được `private static` (T10).
- [ ] KHÔNG infra thật — nếu cần DB/broker/cache thật → dùng `integration.md` (T6, FORBIDDEN#5).
