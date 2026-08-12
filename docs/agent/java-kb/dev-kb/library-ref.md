# Library Reference — {{BOUNDARY_NAME}} (Java / Spring Boot)

> Đúc kết từ 3 lần port harness Java thật — xem [README.md](../README.md). Thư viện chuẩn OSS dùng trong
> service Java/Spring Boot. Đọc file này khi cần biết import cụ thể.

> Service nên KHÔNG dùng thư viện nội bộ độc quyền — ưu tiên toàn bộ stack Spring Boot 3.x OSS + thư viện
> community chuẩn (verify thật với `build.gradle`/`pom.xml` của TARGET, không giả định). Khi cần external
> HTTP/messaging/persistence pattern cụ thể, ưu tiên đọc `design/design/HLD.md` +
> `design/design/integration/*.md` + `design/contracts/event/*.md` trước — dùng đúng cơ chế HLD đã chỉ
> định (xem §4 Outbox/Inbox bên dưới), KHÔNG tự áp pattern generic nếu HLD đã quyết định khác.

---

## Quick Import Reference

| What | Import |
|------|--------|
| Entity audit fields | `org.springframework.data.jpa.domain.support.AuditingEntityListener` (`@EntityListeners`) + `@CreatedDate`/`@LastModifiedDate` |
| Error response (RFC 7807) | `org.springframework.http.ProblemDetail` |
| Global exception handling | `org.springframework.web.bind.annotation.RestControllerAdvice` |
| External HTTP client | `org.springframework.web.reactive.function.client.WebClient` |
| Message broker publish/consume | `spring-kafka` (`KafkaTemplate`/`@KafkaListener`) hoặc `spring-boot-starter-amqp` (`RabbitTemplate`/`@RabbitListener`) — theo broker thật của TARGET |
| Security context (JWT claims) | `org.springframework.security.core.context.SecurityContextHolder` |
| Distributed lock / cache | `org.redisson.api.RedissonClient` (Redisson) hoặc Lettuce/Jedis tuỳ TARGET đã chốt |
| Bean validation | `jakarta.validation.Valid` + `jakarta.validation.constraints.*` |
| Structured logging | `org.slf4j.Logger` / `org.slf4j.LoggerFactory` (SLF4J, JSON encoder via `logstash-logback-encoder`) |

---

## 1. Entity audit fields — Spring Data JPA Auditing

```java
@Entity
@Table(name = "order_record")
@Getter @Setter
@EntityListeners(AuditingEntityListener.class)
public class OrderRecordJpaEntity {

    @Id
    private String id;                       // PK — theo data-contract thật của TARGET

    // ... business fields theo design/design/data/*.md

    @CreatedDate
    @Column(name = "created_at", updatable = false)
    private Instant createdAt;

    @LastModifiedDate
    @Column(name = "updated_at")
    private Instant updatedAt;
}
```

Bật auditing 1 lần ở application class hoặc `@Configuration` riêng:

```java
@Configuration
@EnableJpaAuditing
public class JpaAuditingConfig {}
```

> Field convention theo HLD/data-contract thật của TARGET (không suy đoán tên field — copy nguyên từ
> `design/design/data/*.md`). Timestamp dùng `Instant`.

---

## 2. Error / response wrapper — ProblemDetail (RFC 7807)

Nếu boundary có REST API công khai, dùng response wrapper theo convention team đã chốt (verify
`design/CHARTER.md`/`MANIFEST.md`). Nếu chỉ cần chuẩn hoá lỗi cho internal/actuator endpoint hoặc chưa có
convention riêng, dùng `ProblemDetail` built-in Spring 6/Boot 3:

```java
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(DomainBusinessException.class)
    public ProblemDetail handleBusiness(DomainBusinessException ex) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, ex.getMessage());
        problem.setProperty("errorCode", ex.getErrorCode());
        return problem;
    }
}
```

Domain business exception tự định nghĩa **local trong service** (không phải shared jar):

```java
public class DomainBusinessException extends RuntimeException {
    private final String errorCode;
    private DomainBusinessException(String errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }
    public String getErrorCode() { return errorCode; }
    // static factory methods theo domain error case
}
```

---

## 3. External HTTP client — WebClient (mặc định)

> **Verify legacy fact trước khi chọn retry strategy**: nếu code hiện có đã dùng pattern retry manual
> (`.onErrorResume(...)`) mà KHÔNG có `@Retry`/`@CircuitBreaker` annotation, đây có thể là quyết định
> có chủ đích (không phải thiếu sót) — xem CHARTER §NON-NEGOTIABLES cho lý do trước khi tự áp
> Resilience4j. Upgrade retry strategy cần Architecture Authority chốt, không tự quyết trong task code.
> Ví dụ dưới đây minh hoạ 1 lựa chọn thật đã verify ở 1 lần port cụ thể — TARGET mới tự quyết theo
> HLD/library-ref của mình, KHÔNG copy máy móc.

```java
@Configuration
public class ExternalServiceClientConfig {

    @Bean
    public WebClient externalServiceWebClient(WebClient.Builder builder,
                                         @Value("${app.external-service.base-url}") String baseUrl) {
        return builder.baseUrl(baseUrl)
                .clientConnector(new ReactorClientHttpConnector(
                        HttpClient.create().responseTimeout(Duration.ofSeconds(30))))
                .build();
    }
}
```

Retry manual backoff (per BR retry policy target — đọc contract thật trước khi hardcode giá trị):

```java
public Mono<ExternalServiceResponse> sendWithRetry(ExternalServiceRequest request, int attempt) {
    return webClient.post()
            .uri("/action")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(ExternalServiceResponse.class)
            .onErrorResume(WebClientException.class, ex -> {
                if (attempt >= MAX_RETRY_ATTEMPTS) {
                    return Mono.error(ex);
                }
                Duration backoff = Duration.ofSeconds(BACKOFF_SECONDS[attempt]);
                return Mono.delay(backoff).then(sendWithRetry(request, attempt + 1));
            });
}
```

Circuit breaker: nếu TARGET cần cluster-wide state, implement qua Redisson distributed state
(compare-swap OPEN/HALF_OPEN/CLOSED) hoặc dùng Resilience4j `CircuitBreaker` bean nếu HLD đã chốt thư
viện đó — verify quyết định thật trước khi chọn.

---

## 4. Outbox / Inbox — thiết kế theo HLD thật, KHÔNG theo kit generic mặc định

> Đọc `design/design/HLD.md §2.1` (hoặc section tương đương) + `design/design/integration/*.md` +
> `design/contracts/event/*.md` TRƯỚC khi implement — outbox/inbox mechanism phải theo quyết định cụ thể
> của HLD target (broker thật, TTL hay permanent dedupe, số state trong outbox), KHÔNG phải giả định
> generic. Pattern dưới đây minh hoạ 1 lựa chọn thật đã verify ở 1 lần port — verify lại với HLD hiện
> hành của TARGET vì con số/cơ chế có thể khác.

**Outbox (ví dụ 4-state pattern):**

- Bảng outbox event, cột `status` CHECK (`PENDING`/`RETRYING`/`PUBLISHED`/`FAILED`), `retry_count`,
  `next_retry_at`.
- Backoff (ví dụ `delay = 300 × 2^(attempt-1)` giây, max N lần retry rồi `FAILED` — verify số liệu thật
  từ HLD/BR trước khi hardcode).
- Cron/poller drain định kỳ: `status='PENDING' OR (status='RETRYING' AND next_retry_at<=NOW())`.
- Persist row trong CÙNG DB transaction với state change nghiệp vụ — outbox pattern mandatory.

```java
@Entity
@Table(name = "outbox_event")
public class OutboxEventJpaEntity {
    @Id
    private String eventId;                  // UUID
    @Enumerated(EnumType.STRING)
    private OutboxStatus status;             // PENDING | RETRYING | PUBLISHED | FAILED
    private Integer retryCount;
    private Instant nextRetryAt;
    // ... event_type, occurred_at, producer, correlation_id, causation_id, payload_json
}

@Scheduled(fixedDelay = 1000)
public void drainOutbox() {
    List<OutboxEventJpaEntity> pending = outboxRepository.findPendingOrRetryDue(Instant.now());
    pending.forEach(this::publishAndMark);   // publish qua broker template; per-event save (error isolation)
}
```

**Inbox dedupe (unique constraint pattern — TTL hoặc permanent tuỳ HLD target):**

- Bảng inbox event, unique constraint trên dedupe key — TTL-based hoặc dedupe vĩnh viễn tuỳ quyết định
  HLD target (KHÔNG mặc định 1 trong 2 nếu chưa verify).
- INSERT inbox row TRONG CÙNG DB transaction với INSERT/UPDATE business record.
- Duplicate insert → bắt `DataIntegrityViolationException` (unique violation) → ACK + skip idempotent
  no-op (KHÔNG raise error, KHÔNG spawn row mới).

```java
@Transactional
public void ingest(String dedupeKey, MessagePayload payload) {
    try {
        inboxRepository.save(new InboxEventJpaEntity(dedupeKey, Instant.now()));
    } catch (DataIntegrityViolationException dup) {
        log.info("Duplicate dedupeKey={} — idempotent skip", dedupeKey);
        return;
    }
    // proceed: INSERT/UPDATE business record trong CÙNG transaction
}
```

**Fallback generic** (transactional outbox table + poller/publisher qua broker OSS chuẩn) chỉ dùng khi
HLD/contract KHÔNG quy định cơ chế cụ thể khác. Nếu TARGET đã quyết định rõ (broker cụ thể, state cụ thể),
dùng đúng bảng/cơ chế đó, KHÔNG tự áp shared kit hay pattern khác không match.

Broker config: `spring-kafka` hoặc `spring-boot-starter-amqp` (tuỳ TARGET), routing key/topic theo
`design/contracts/event/*.md` §Topic/routing-key registry — copy nguyên, không tự đặt tên.

---

## 5. Security context — Spring Security

Nếu cần tenant/business context propagation từ envelope (JWT/service-to-service token qua header), dùng
Spring Security chuẩn:

```java
// filter tự viết hoặc SecurityContextHolder nếu context đã set bởi upstream filter chain
SecurityContext context = SecurityContextHolder.getContext();
```

> Tenant/business/correlation ID lấy từ envelope event hoặc request context chuẩn, KHÔNG tự suy đoán hoặc
> lấy từ payload không qua envelope.

---

## 6. Distributed lock / cache — Redisson (hoặc client tương đương)

Nếu TARGET dùng Redis, verify client chuẩn team đã chốt (Redisson thường ưu tiên hơn Jedis/Lettoop cho
distributed lock use case). Dùng cho: circuit breaker state, rate-limit bucket atomic, cache đọc
read-only + distributed lock multi-node refresh.

```java
RLock lock = redissonClient.getLock("app:resource:refresh-lock:" + resourceId);
if (lock.tryLock(0, 30, TimeUnit.SECONDS)) {
    try {
        refreshCache(resourceId);
    } finally {
        lock.unlock();
    }
}
```

---

## 7. Bean Validation

```java
public record DispatchRequest(
    @NotBlank String orderId,
    @NotNull ChannelType channelType
) {}
```

Dùng `jakarta.validation.constraints.*` chuẩn Jakarta EE — không cần thư viện wrapper thêm.
