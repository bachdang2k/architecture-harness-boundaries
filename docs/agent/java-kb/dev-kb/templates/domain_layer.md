# DOMAIN LAYER TEMPLATES

> ⚠️ **MANDATORY (HEX-3)**: Domain layer là **PURE JAVA**. KHÔNG import Spring/JPA/broker/Redis/
> HTTP/JSON. KHÔNG annotation framework trong `domain`. Wiring qua `@Configuration` (`config/DomainConfig`).
> Domain exception KHÔNG gắn HTTP status (HEX-12). PK type theo data-contract thật — KHÔNG suy đoán.

## 1. Domain Aggregate — Pure Java (state machine nếu HLD quy định)

> **CRITICAL DDD RULES (R13):**
> - Lombok `@Getter` — KHÔNG native getter, KHÔNG `@Setter`.
> - Mọi state change PHẢI qua business method (`markRequested()`, `markSent()`, ...) — nếu HLD/domain-model
>   quy định forward-only, CAS atomic verify ở adapter layer (`UPDATE ... WHERE state = <from>`).
> - Constructor: factory method `create(...)`.

```java
package {{base.package}}.domain.model.aggregate;

import {{base.package}}.domain.model.enums.OrderState;
import {{base.package}}.domain.exception.DomainBusinessException;
import lombok.*;
import java.time.Instant;

@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@EqualsAndHashCode(of = "id")
public class OrderRecord {

    private String id;                 // PK — theo data-contract thật của TARGET
    private String businessId;
    private OrderState state;          // enum theo design/design/domain-model.md — KHÔNG suy đoán giá trị
    private Integer retryCount;
    private Instant scheduledAt;
    private String partnerRef;
    private Instant createdAt;
    private Instant updatedAt;

    // ==================== FACTORY (DDD) ====================

    public static OrderRecord create(String orderId, String businessId /* ...các field khác theo
            design/design/data/*.md — COPY tên field, KHÔNG tự đặt */) {
        validateOrderId(orderId);
        OrderRecord order = new OrderRecord();
        order.id = orderId;
        order.businessId = businessId;
        order.state = OrderState.INITIATED;
        order.retryCount = 0;
        return order;
    }

    // ==================== BUSINESS METHODS ====================
    // Guard hiện tại chỉ minh hoạ hướng — verify đúng transition table thật từ
    // design/design/domain-model.md trước khi implement.

    public void markRequested() {
        requireState(OrderState.INITIATED);
        this.state = OrderState.REQUESTED;
    }

    public void markSent(String partnerRef) {
        requireState(OrderState.REQUESTED);
        this.state = OrderState.SENT;
        this.partnerRef = partnerRef;
    }

    public void markSucceeded() {
        requireState(OrderState.SENT);
        this.state = OrderState.SUCCEEDED;
    }

    public void markFailed(String errorCode) {
        // FAILED có thể đến từ nhiều state theo error type — verify domain-model.md cho transition table đầy đủ
        this.state = OrderState.FAILED;
    }

    public void scheduleRetry(Instant nextAttemptAt) {
        this.state = OrderState.PENDING_RETRY;
        this.retryCount = this.retryCount + 1;
        this.scheduledAt = nextAttemptAt;
    }

    // ==================== VALIDATION ====================

    private void requireState(OrderState expected) {
        if (this.state != expected) {
            throw DomainBusinessException.invalidTransition(this.id, expected, this.state);
        }
    }

    private static void validateOrderId(String orderId) {
        if (orderId == null || orderId.isBlank()) {
            throw DomainBusinessException.orderIdRequired();
        }
    }
}
```

---

## 2. Domain Exception (business exception — NO HTTP, HEX-12)

```java
package {{base.package}}.domain.exception;

import {{base.package}}.domain.model.enums.OrderState;

public class DomainBusinessException extends RuntimeException {

    private final String errorCode;

    private DomainBusinessException(String errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }

    public String getErrorCode() { return errorCode; }

    public static DomainBusinessException orderIdRequired() {
        return new DomainBusinessException("ORD-001", "order_id must not be blank");
    }

    public static DomainBusinessException invalidTransition(String id, OrderState expected, OrderState actual) {
        return new DomainBusinessException("ORD-002",
            "Invalid state transition for OrderRecord " + id + ": expected " + expected + ", got " + actual);
    }
}
```

---

## 3. Domain Service (chỉ khi cần — cross-aggregate logic)

> **CRITICAL (HEX-11)**: Domain Service CHỈ chứa business logic **cross-aggregate**. Logic thuộc 1
> aggregate → để trong aggregate. Ví dụ hợp lệ: tính retry backoff schedule cross-entity nếu logic phức
> tạp hơn 1 formula đơn giản (nếu chỉ là formula, để trực tiếp trong aggregate `scheduleRetry` hoặc trong
> Handler — không cần Domain Service riêng).

```java
package {{base.package}}.domain.service;

// HEX-3: KHÔNG @Service — domain là pure Java. Bean khai báo ở config/DomainConfig nếu cần.
public interface RetryBackoffPolicy {
    java.time.Instant nextAttemptAt(int retryCount, java.time.Instant now);
}
```

---

## 4. RÀNG BUỘC ENTITY GENERATION

Xem [entity-rules.md](../entity-rules.md) — 5 quy tắc mandatory (không tự thêm/đổi tên/di chuyển/bỏ sót
field, cross-check checklist).
