# INTERFACES LAYER TEMPLATES (Hexagonal — Inbound Adapters)

> ⚠️ **MANDATORY**: Inbound adapter (consumer/scheduler/controller) CHỈ gọi Handler (HEX-2, relax: Handler
> thay UseCase interface khi 1 impl). CẤM gọi thẳng Repository/JpaRepository/PersistenceMapper/domain.
> Message DTO CHỈ tồn tại ở layer này (HEX-5); adapter map message → Command. Verify CHARTER trước khi
> giả định boundary có/không có REST API công khai.

---

## 1. Message Consumer (parse → validate → map → Handler — HEX-16)

```java
package {{base.package}}.interfaces.consumer;

import {{base.package}}.application.command.DispatchOutboundMessageCommand;
import {{base.package}}.application.handler.DispatchOutboundMessageHandler;
import {{base.package}}.interfaces.consumer.message.OrderAcceptedMessage;
import {{base.package}}.interfaces.consumer.mapper.OrderAcceptedMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/**
 * Inbound message consumer adapter. HEX-16: parse → validate kỹ thuật → map→Command → gọi Handler.
 * KHÔNG update DB/gọi repo trực tiếp, KHÔNG chứa domain logic.
 * Idempotency bằng dedupe key unique constraint (R29) — xem messaging_kit.md §Inbox cho gate chi tiết.
 */
@Component
@RequiredArgsConstructor
@Slf4j
public class OrderAcceptedConsumer {

    private final DispatchOutboundMessageHandler dispatchHandler;   // relax: gọi Handler trực tiếp
    private final OrderAcceptedMapper mapper;

    @KafkaListener(topics = "${app.topics.order-accepted}")
    public void consume(String rawPayload) {
        var message = mapper.parse(rawPayload);           // parse envelope + payload
        log.info("Consume order-accepted: orderId={}", message.orderId());
        DispatchOutboundMessageCommand command = mapper.toCommand(message);
        dispatchHandler.handle(command);
        // Inbox dedupe: DataIntegrityViolationException bắt được ở Handler/repository layer
        // (unique constraint) → ack theo semantics broker thật (verify auto-ack vs manual-ack config).
    }
}
```

---

## 2. Message DTO (CHỈ ở interfaces — HEX-5)

```java
package {{base.package}}.interfaces.consumer.message;

/**
 * R8/R16: COPY cấu trúc field từ design/contracts/event/*.md — envelope (theo convention TARGET) +
 * payload nghiệp vụ. KHÔNG flatten, KHÔNG tự đặt tên field mới.
 * Message DTO là record — KHÔNG đi vào application/domain (consumer map → Command).
 */
public record OrderAcceptedMessage(
    String eventId, String eventType, String eventVersion, String occurredAt,
    String producer, String correlationId, String causationId, String businessId,  // envelope fields
    String orderId, String channelType, String recipient, String templateId
    // ... field khác COPY từ contract
) {}
```

---

## 3. Message Mapper (Message ↔ Command)

```java
package {{base.package}}.interfaces.consumer.mapper;

import {{base.package}}.application.command.DispatchOutboundMessageCommand;
import {{base.package}}.interfaces.consumer.message.OrderAcceptedMessage;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Component;

@Component
public class OrderAcceptedMapper {

    private final ObjectMapper objectMapper;

    public OrderAcceptedMapper(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    public OrderAcceptedMessage parse(String rawPayload) {
        // deserialize + validate kỹ thuật (schema) — KHÔNG validate nghiệp vụ (thuộc domain)
        return readJson(rawPayload, OrderAcceptedMessage.class);
    }

    public DispatchOutboundMessageCommand toCommand(OrderAcceptedMessage m) {
        return new DispatchOutboundMessageCommand(m.orderId(), m.businessId(), m.channelType(),
                m.recipient(), m.templateId());
    }

    private <T> T readJson(String raw, Class<T> type) {
        try {
            return objectMapper.readValue(raw, type);
        } catch (Exception e) {
            throw new IllegalArgumentException("Malformed message payload", e);
        }
    }
}
```

---

## 4. Scheduler (polling — inbound adapter → Handler)

```java
package {{base.package}}.interfaces.scheduler;

import {{base.package}}.application.handler.StatusCheckHandler;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/**
 * Poll external status endpoint theo backoff cascade (verify giá trị thật từ BR/HLD trước khi hardcode).
 * CHỈ gọi Handler (HEX-2) — KHÔNG business logic ở đây.
 */
@Component
@RequiredArgsConstructor
public class StatusCheckScheduler {

    private final StatusCheckHandler statusCheckHandler;

    @Scheduled(fixedDelayString = "${app.status-check.poll-interval-ms:60000}")
    public void pollDueMessages() {
        statusCheckHandler.pollAndUpdate();
    }
}
```

---

## References

- Application (Command/Handler): [application_layer.md](application_layer.md)
- Domain (pure): [domain_layer.md](domain_layer.md)
- Infrastructure (adapters): [infrastructure_layer.md](infrastructure_layer.md)
- Messaging outbox + inbox: [messaging_kit.md](messaging_kit.md)
- Project structure: [project_structure.md](project_structure.md)
