# MESSAGING TEMPLATE — OUTBOX + INBOX

> ⚠️ **MANDATORY**: Đọc `design/design/HLD.md` (section messaging/integration) +
> `design/design/integration/*.md` + `design/contracts/event/*.md` TRƯỚC khi implement — outbox/inbox
> mechanism PHẢI theo quyết định cụ thể trong HLD của TARGET, KHÔNG phải giả định generic. Pattern dưới
> đây minh hoạ 1 lựa chọn thật đã verify ở 1 lần port — luôn re-verify với HLD hiện hành của TARGET vì
> broker/số liệu/TTL-vs-permanent có thể khác hẳn.

> **Trước khi tự viết**: verify TARGET có shared kit nội bộ sẵn dùng cho outbox/inbox chưa (module tách
> riêng dùng chung nhiều boundary). Nếu chưa có và pattern chưa lặp lại đủ ngưỡng (≥3 boundary), tự viết
> trong `infrastructure/messaging/{outbox,inbox}/` là hợp lý — đây là quyết định generic, không phải luật
> cứng cho mọi TARGET.

---

## M.1 Outbox — pattern 4-state (ví dụ minh hoạ, verify số liệu thật)

**Bảng outbox event (tên bảng theo convention TARGET):**

| Column | Type | Note |
|---|---|---|
| `event_id` | UUID | PK |
| `status` | CHECK(`PENDING`\|`RETRYING`\|`PUBLISHED`\|`FAILED`) | 4-state |
| `retry_count` | int | max N (verify BR) |
| `next_retry_at` | timestamp | backoff formula (verify BR) |
| `event_type` | string | vd `order-state-changed` |
| `routing_key` | string | từ contract event registry |
| `payload_json` | JSONB/CLOB | payload đã build |
| `published_at` | timestamp nullable | |

**JpaEntity + Repository:**

```java
package {{base.package}}.infrastructure.messaging.outbox;

import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;

@Entity
@Table(name = "outbox_event")
@Getter @Setter
public class OutboxEventJpaEntity {

    @Id
    private String eventId;                  // UUID

    @Enumerated(EnumType.STRING)
    private OutboxStatus status;             // PENDING | RETRYING | PUBLISHED | FAILED

    private Integer retryCount;
    private Instant nextRetryAt;
    private String eventType;
    private String routingKey;

    @Column(columnDefinition = "CLOB")
    private String payloadJson;

    private Instant publishedAt;
    private Instant createdAt;
}

public enum OutboxStatus { PENDING, RETRYING, PUBLISHED, FAILED }
```

```java
public interface OutboxEventJpaRepository extends JpaRepository<OutboxEventJpaEntity, String> {
    @Query("SELECT e FROM OutboxEventJpaEntity e WHERE e.status = 'PENDING' " +
           "OR (e.status = 'RETRYING' AND e.nextRetryAt <= :now)")
    List<OutboxEventJpaEntity> findPendingOrRetryDue(@Param("now") Instant now);
}
```

**Writer (application-facing helper, gọi trong transaction nghiệp vụ):**

```java
package {{base.package}}.infrastructure.messaging.outbox;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import java.time.Instant;
import java.util.UUID;

@Component
@RequiredArgsConstructor
public class OutboxWriter {

    private final OutboxEventJpaRepository repository;
    private final com.fasterxml.jackson.databind.ObjectMapper objectMapper;

    /** Gọi TRONG transaction nghiệp vụ (Handler @Transactional — HEX-10), nếu không mất atomicity. */
    public void enqueue(String routingKey, String eventType, String aggregateId, Object payload) {
        OutboxEventJpaEntity entity = new OutboxEventJpaEntity();
        entity.setEventId(UUID.randomUUID().toString());
        entity.setStatus(OutboxStatus.PENDING);
        entity.setRetryCount(0);
        entity.setEventType(eventType);
        entity.setRoutingKey(routingKey);
        entity.setPayloadJson(writeJson(payload));
        entity.setCreatedAt(Instant.now());
        repository.save(entity);
    }

    private String writeJson(Object payload) {
        try {
            return objectMapper.writeValueAsString(payload);
        } catch (Exception e) {
            throw new IllegalStateException("Failed to serialize outbox payload", e);
        }
    }
}
```

**Drain cron (per-event save cho error isolation, R19 exception):**

```java
package {{base.package}}.infrastructure.messaging.outbox;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import java.time.Instant;
import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class OutboxDrainer {

    private static final long[] BACKOFF_SECONDS = {300, 600, 1200};  // verify formula thật từ BR
    private static final int MAX_RETRIES = 3;

    private final OutboxEventJpaRepository repository;
    // publisher client theo broker thật (KafkaTemplate / RabbitTemplate / v.v.)

    @Scheduled(fixedDelay = 1000)
    public void drain() {
        List<OutboxEventJpaEntity> due = repository.findPendingOrRetryDue(Instant.now());
        due.forEach(this::publishAndMark);   // per-event save — error isolation (R19 exception)
    }

    private void publishAndMark(OutboxEventJpaEntity event) {
        try {
            publish(event);
            event.setStatus(OutboxStatus.PUBLISHED);
            event.setPublishedAt(Instant.now());
        } catch (Exception ex) {
            log.warn("Outbox publish failed eventId={}: {}", event.getEventId(), ex.getMessage());
            int attempt = event.getRetryCount() + 1;
            if (attempt >= MAX_RETRIES) {
                event.setStatus(OutboxStatus.FAILED);   // cần Ops can thiệp
            } else {
                event.setStatus(OutboxStatus.RETRYING);
                event.setRetryCount(attempt);
                event.setNextRetryAt(Instant.now().plusSeconds(BACKOFF_SECONDS[attempt - 1]));
            }
        }
        repository.save(event);
    }

    private void publish(OutboxEventJpaEntity event) {
        // implement theo broker thật — verify exchange/topic name từ contract/HLD trước khi hardcode
    }
}
```

---

## M.2 Inbox — dedupe pattern (TTL hoặc permanent, verify HLD)

> **Verify trước khi chọn**: dedupe permanent (unique constraint, KHÔNG TTL) khác hẳn generic
> `event_id` TTL-based inbox pattern (vd Redis SETNX 60s). Chọn theo BR/HLD thật của TARGET — KHÔNG
> mặc định 1 trong 2.

**Bảng inbox event:** unique constraint trên dedupe key (thường `msg_id`/`order_id`/tuỳ contract).

```java
package {{base.package}}.infrastructure.messaging.inbox;

import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;

@Entity
@Table(name = "inbox_event", uniqueConstraints = @UniqueConstraint(columnNames = "dedupe_key"))
@Getter @Setter
public class InboxEventJpaEntity {
    @Id
    private String id;                 // generated
    @Column(name = "dedupe_key", nullable = false, unique = true)
    private String dedupeKey;
    private Instant receivedAt;
}
```

**Dedupe gate (INSERT trong CÙNG transaction với business INSERT/UPDATE):**

```java
package {{base.package}}.infrastructure.messaging.inbox;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Component;
import java.time.Instant;

@Component
@RequiredArgsConstructor
@Slf4j
public class InboxDedupeGate {

    private final InboxEventJpaRepository repository;

    /**
     * Trả true nếu dedupeKey là lần đầu tiên thấy (proceed); false nếu duplicate (skip idempotent).
     * PHẢI gọi trong CÙNG transaction với insert business record (R29).
     */
    public boolean tryClaim(String dedupeKey) {
        try {
            InboxEventJpaEntity entity = new InboxEventJpaEntity();
            entity.setDedupeKey(dedupeKey);
            entity.setReceivedAt(Instant.now());
            repository.save(entity);
            return true;
        } catch (DataIntegrityViolationException dup) {
            log.info("Duplicate dedupeKey={} — idempotent skip", dedupeKey);
            return false;
        }
    }
}
```

Consumer/Handler flow:

```java
@Transactional
public void ingest(String dedupeKey, DispatchOutboundMessageCommand command) {
    if (!inboxDedupeGate.tryClaim(dedupeKey)) {
        return;   // idempotent no-op — KHÔNG raise error, KHÔNG spawn row mới
    }
    dispatchHandler.handle(command);   // proceed trong CÙNG transaction
}
```

---

## M.3 Swap broker / provider (tư tưởng)

Nếu tương lai cần đổi broker, điểm chạm duy nhất là `OutboxDrainer.publishAndMark` (publish call) và
consumer listener annotation (vd `@KafkaListener` → `@RabbitListener`/tương đương). Domain/application
KHÔNG đụng. Không cần abstraction interface riêng cho broker nếu chưa có nhu cầu multi-broker thật (YAGNI,
cùng tinh thần HEX-2/HEX-6 relax).

---

## FORBIDDEN (blocker khi review)

- ❌ Dùng TTL-based dedupe (vd Redis SETNX) khi HLD đã quyết định permanent unique-constraint dedupe (hoặc
  ngược lại) — verify đúng cơ chế đã chốt trong HLD target trước khi code.
- ❌ Trộn broker pattern (implement Kafka-style outbox cho boundary dùng RabbitMQ, hoặc ngược lại) —
  boundary dùng đúng 1 broker theo HLD, không tự trộn.
- ❌ Spawn NEW row cho outbox status thay vì update cùng row qua các state (PENDING→RETRYING→PUBLISHED/FAILED).
- ❌ Publish trong loop không batch cho outbox drain — per-event save/publish LÀ đúng (error isolation,
  R19 exception áp dụng ngược cho outbox).
- ❌ Inbox insert NGOÀI transaction nghiệp vụ chính (phải cùng Tx).
- ❌ Business logic trong consumer (interfaces) — chỉ parse → gọi Handler (HEX-16).
- ❌ Hardcode exchange/topic/routing key mà không verify từ `design/contracts/event/*.md` (R17).
