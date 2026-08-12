# APPLICATION LAYER TEMPLATES (Hexagonal — relax UseCase interface)

> ⚠️ **MANDATORY**: Tuân thủ HEX-6..HEX-10, HEX-13, HEX-17, với relax note: Handler được TỰ LÀ service
> logic đã triển khai — KHÔNG bắt buộc UseCase interface riêng khi chỉ 1 impl (xem `coding-rules.md`
> Adaptation). Mỗi business action = Command + Handler.

---

## 1. Command (write intent — record, NO framework annotation)

> HEX-7/HEX-8: 1 Command = 1 business intent. Tên `Verb+Noun+Command`. CẤM gom intent bằng
> `source`/`type`+if/else.

```java
package {{base.package}}.application.command;

/**
 * Business intent: dispatch message qua external channel sau khi consume event upstream.
 * Command là record thuần — KHÔNG annotation framework, KHÔNG là Message DTO.
 */
public record DispatchOutboundMessageCommand(
    String orderId,
    String businessId,
    String channelType,
    String recipient,
    String templateId
    // ... field khác COPY từ contract event (R8/R16) — KHÔNG tự thêm field
) {}
```

**Ví dụ tách Command theo intent (HEX-8):**
```java
public record DispatchOutboundMessageCommand(String orderId, ...) {}  // trigger: consume event upstream
public record RetryDispatchCommand(String orderId, int retryCount) {}   // trigger: outbox retry scheduler
// ❌ SAI: DispatchCommand có field `source` rồi if (source == EVENT) ... else if (source == RETRY) ...
```

---

## 2. Handler (implement trực tiếp — relax UseCase interface)

> HEX-6: dùng output port CHỈ khi cần (xem relax rule). HEX-10: `@Transactional` ở đây. HEX-13: trả
> `Result`, không trả aggregate.

```java
package {{base.package}}.application.handler;

import {{base.package}}.application.command.DispatchOutboundMessageCommand;
import {{base.package}}.application.result.DispatchResult;
import {{base.package}}.application.mapper.OrderRecordAppMapper;
import {{base.package}}.domain.model.aggregate.OrderRecord;
import {{base.package}}.domain.repository.OrderRecordRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service                                   // @Service ở Handler (application) — KHÔNG ở domain (HEX-3)
@RequiredArgsConstructor
@Slf4j
public class DispatchOutboundMessageHandler {   // relax: KHÔNG bắt buộc implement UseCase interface

    private final OrderRecordRepository repository;       // domain output port
    private final OrderRecordAppMapper mapper;
    // ExternalClientPort chỉ khi cần test double thật cho WebClient call (xem relax rule HEX-6)

    @Transactional
    public DispatchResult handle(DispatchOutboundMessageCommand c) {
        log.info("Dispatch message: orderId={}, businessId={}", c.orderId(), c.businessId());

        // Domain quyết định nghiệp vụ — aggregate tự bảo vệ invariant (HEX-11)
        OrderRecord aggregate = OrderRecord.create(c.orderId(), c.businessId());
        aggregate.markRequested();

        // Persist + insert inbox dedupe row trong CÙNG transaction (R29) nếu áp dụng
        OrderRecord saved = repository.save(aggregate);

        // Outbox insert trong CÙNG transaction — xem messaging_kit.md
        // outboxWriter.enqueue(...)

        return mapper.toResult(saved);                   // KHÔNG trả aggregate ra ngoài (HEX-13)
    }
}
```

---

## 3. Output Ports (interfaces — application/port/out, CHỈ khi cần)

```java
// EventPublisherPort — cần khi có ≥3 collaborator lặp lại pattern hoặc cần test double
package {{base.package}}.application.port.out;

public interface OrderEventPublisherPort {
    void publishStateChanged(String orderId, String stateFrom, String stateTo);
}
```

> **Repository port** (`OrderRecordRepository`) đặt ở **domain/repository** (domain sở hữu abstraction
> persistence aggregate) — luôn bắt buộc, không thuộc phạm vi relax. Output port khác (external client,
> event publisher) chỉ tạo khi match 1 trong 3 điều kiện relax (xem `coding-rules.md`).

---

## 4. Result (application output — HEX-13)

```java
package {{base.package}}.application.result;

import {{base.package}}.domain.model.enums.OrderState;

public record DispatchResult(String orderId, OrderState state, String partnerRef) {}
```

---

## 5. AppMapper (domain → Result)

```java
package {{base.package}}.application.mapper;

import {{base.package}}.application.result.DispatchResult;
import {{base.package}}.domain.model.aggregate.OrderRecord;
import org.mapstruct.Mapper;

@Mapper(componentModel = "spring")
public interface OrderRecordAppMapper {
    DispatchResult toResult(OrderRecord aggregate);
}
```

> **LƯU Ý mapper boundary (HEX-13):**
> - `interfaces/consumer/mapper/{{Topic}}MessageMapper` — Message→Command
> - `application/mapper/{{Entity}}AppMapper` — domain→Result
> - `infrastructure/persistence/mapper/{{Entity}}PersistenceMapper` — JpaEntity↔Aggregate

---

## 6. Capability Overview (ví dụ minh hoạ — thay bằng bảng thật của TARGET)

| Trigger | Handler |
|---------|---------|
| Consume event upstream | `DispatchOutboundMessageHandler` |
| Status-check polling response | `UpdateMessageStatusHandler` |
| Outbox retry scheduler tick | `RetryDispatchHandler` |
| Downstream error mid-flight | `HandleDispatchFailureHandler` |

> Handler chi tiết (thin, map message→Command, gọi Handler.handle): xem
> [interfaces_layer.md](interfaces_layer.md) và [messaging_kit.md](messaging_kit.md).
