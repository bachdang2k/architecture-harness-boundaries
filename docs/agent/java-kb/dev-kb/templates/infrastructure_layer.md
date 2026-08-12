# INFRASTRUCTURE LAYER TEMPLATES (Hexagonal — Outbound Adapters)

> ⚠️ **MANDATORY**: Adapter implement output port (khi tồn tại) hoặc gọi trực tiếp domain repository
> port. JpaEntity CHỈ ở đây (HEX-4). PK type theo data-contract thật — KHÔNG mặc định 1 kiểu cho mọi
> entity (verify trước cho từng entity, xem `design/design/data/*.md`).

---

## 1. JPA Entity (Infrastructure — Spring Data JPA Auditing, KHÔNG base class)

```java
package {{base.package}}.infrastructure.persistence.entity;

import {{base.package}}.domain.model.enums.OrderState;
import jakarta.persistence.*;
import lombok.*;
import org.springframework.data.annotation.CreatedDate;
import org.springframework.data.annotation.LastModifiedDate;
import org.springframework.data.jpa.domain.support.AuditingEntityListener;
import java.time.Instant;

@Entity
@Table(name = "order_record", indexes = {
    @Index(name = "idx_order_record_business", columnList = "business_id"),
    @Index(name = "idx_order_record_state", columnList = "state")
})
@Getter @Setter
@EntityListeners(AuditingEntityListener.class)
@EqualsAndHashCode(of = "id")
public class OrderRecordJpaEntity {

    @Id
    private String id;                        // PK — theo data-contract thật của TARGET

    @Column(name = "business_id", nullable = false)
    private String businessId;

    @Enumerated(EnumType.STRING)
    @Column(name = "state", nullable = false, length = 20)
    private OrderState state;

    @Column(name = "retry_count", nullable = false)
    private Integer retryCount;

    @Column(name = "scheduled_at")
    private Instant scheduledAt;

    @Column(name = "partner_ref")
    private String partnerRef;

    // Audit fields — Spring Data JPA Auditing (library-ref.md §1), KHÔNG base class
    @CreatedDate
    @Column(name = "created_at", updatable = false)
    private Instant createdAt;

    @LastModifiedDate
    @Column(name = "updated_at")
    private Instant updatedAt;
}
```

---

## 2. Persistence Mapper (JpaEntity ↔ Aggregate)

```java
package {{base.package}}.infrastructure.persistence.mapper;

import {{base.package}}.domain.model.aggregate.OrderRecord;
import {{base.package}}.infrastructure.persistence.entity.OrderRecordJpaEntity;
import org.mapstruct.*;

@Mapper(componentModel = "spring", unmappedTargetPolicy = ReportingPolicy.IGNORE)
public interface OrderRecordPersistenceMapper {
    OrderRecord toDomain(OrderRecordJpaEntity entity);
    OrderRecordJpaEntity toEntity(OrderRecord aggregate);
}
```

---

## 3. Domain Repository (Port — domain/repository, returns Aggregate)

```java
package {{base.package}}.domain.repository;

import {{base.package}}.domain.model.aggregate.OrderRecord;
import java.util.Optional;

public interface OrderRecordRepository {
    OrderRecord save(OrderRecord aggregate);
    Optional<OrderRecord> findById(String id);
    Optional<OrderRecord> findByIdForUpdate(String id);      // pessimistic lock cho CAS transition nếu cần
}
```

---

## 4. JPA Repository (Spring Data)

```java
package {{base.package}}.infrastructure.persistence.jpa;

import {{base.package}}.infrastructure.persistence.entity.OrderRecordJpaEntity;
import org.springframework.data.jpa.repository.*;
import jakarta.persistence.LockModeType;
import java.util.Optional;

public interface OrderRecordJpaRepository extends JpaRepository<OrderRecordJpaEntity, String> {

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("SELECT e FROM OrderRecordJpaEntity e WHERE e.id = :id")
    Optional<OrderRecordJpaEntity> findByIdForUpdate(@Param("id") String id);

    // CAS transition (nếu HLD yêu cầu forward-only) — verify đúng cột state name thật trước khi implement
    @Modifying
    @Query("UPDATE OrderRecordJpaEntity e SET e.state = :toState WHERE e.id = :id AND e.state = :fromState")
    int updateStateIfMatches(@Param("id") String id, @Param("fromState") String fromState,
                              @Param("toState") String toState);
}
```

---

## 5. Repository Implementation (Adapter)

```java
package {{base.package}}.infrastructure.persistence.repository;

import {{base.package}}.domain.model.aggregate.OrderRecord;
import {{base.package}}.domain.repository.OrderRecordRepository;
import {{base.package}}.infrastructure.persistence.jpa.OrderRecordJpaRepository;
import {{base.package}}.infrastructure.persistence.mapper.OrderRecordPersistenceMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Repository;
import java.util.Optional;

@Repository
@RequiredArgsConstructor
public class OrderRecordRepositoryImpl implements OrderRecordRepository {

    private final OrderRecordJpaRepository jpaRepository;
    private final OrderRecordPersistenceMapper mapper;

    @Override
    public OrderRecord save(OrderRecord aggregate) {
        return mapper.toDomain(jpaRepository.save(mapper.toEntity(aggregate)));
    }

    @Override
    public Optional<OrderRecord> findById(String id) {
        return jpaRepository.findById(id).map(mapper::toDomain);
    }

    @Override
    public Optional<OrderRecord> findByIdForUpdate(String id) {
        return jpaRepository.findByIdForUpdate(id).map(mapper::toDomain);
    }
}
```

---

## 6. Event Publisher (implements output port khi cần → Outbox)

> Outbox mechanics (entity/repository/drain cron) — verify HLD trước (tự viết trong repo hay dùng shared
> kit nội bộ nếu TARGET đã có sẵn). Chi tiết đầy đủ: [messaging_kit.md](messaging_kit.md).

```java
package {{base.package}}.infrastructure.messaging.publisher.statechange;

import {{base.package}}.application.port.out.OrderEventPublisherPort;
import {{base.package}}.infrastructure.messaging.outbox.OutboxWriter;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

/**
 * Ghi outbox trong transaction nghiệp vụ (HEX-14). Routing key + topic từ contract event (R17);
 * payload model COPY field từ contract (R8/R16).
 */
@Component
@RequiredArgsConstructor
public class StateChangeEventPublisherAdapter implements OrderEventPublisherPort {

    private final OutboxWriter outboxWriter;   // xem messaging_kit.md

    @Override
    public void publishStateChanged(String orderId, String stateFrom, String stateTo) {
        outboxWriter.enqueue("order.event.state-changed", "order-state-changed",
                orderId, buildPayload(orderId, stateFrom, stateTo));
    }

    private Object buildPayload(String orderId, String stateFrom, String stateTo) {
        // build payload record theo design/contracts/event/*.md
        return null;
    }
}
```

> `ExternalServiceClient` (WebClient adapter tới hệ thống ngoài) implement `ExternalServiceClientPort`
> (nếu tạo, theo relax rule) hoặc được inject trực tiếp vào Handler nếu chưa cần test double — xem
> `library-ref.md §3` cho WebClient config chi tiết.
