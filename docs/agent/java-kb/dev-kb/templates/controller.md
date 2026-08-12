<!-- [GUIDE]
  WHEN: boundary có REST API công khai HOẶC cần internal/actuator/admin endpoint. Nếu CHARTER/HLD khẳng
  định boundary KHÔNG có REST API công khai (event-driven only), file này chỉ là reference cho trường
  hợp hiếm (debug endpoint, health detail) — verify trước khi tạo bất kỳ controller nào.
  ALIGNS WITH: HEX-2 (chỉ gọi Handler, no repo), HEX-5 (DTO→Command), R1 (constructor injection),
               R6 (ProblemDetail nếu cần error response — xem library-ref.md §2)
-->

# Template: Controller

> Trước khi tạo bất kỳ controller nào, verify CHARTER §NON-NEGOTIABLES cho API surface thật của boundary.
> Nếu boundary event-driven only, chỉ tạo khi có yêu cầu rõ ràng từ FEAT/HLD cho internal/admin endpoint.

```java
package {{base.package}}.interfaces.rest;

import {{base.package}}.application.handler.*;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * REST controller (public hoặc internal tuỳ CHARTER). HEX-2: CHỈ gọi Handler — KHÔNG repository/service-gộp.
 * R1: @RequiredArgsConstructor. Không @Transactional trên controller.
 */
@RestController
@RequestMapping("/v1/{{resource}}")
@RequiredArgsConstructor
public class {{Resource}}Controller {

    private final {{Verb}}{{Noun}}Handler handler;

    @PostMapping
    public {{Resource}}Response action(@Valid @RequestBody {{Resource}}Request request) {
        var result = handler.handle(mapper.toCommand(request));
        return mapper.toResponse(result);
    }
}
```

Error response: dùng `ProblemDetail` (RFC 7807) — xem `library-ref.md §2`, hoặc response wrapper convention
riêng của TARGET nếu team đã chốt (verify `design/CHARTER.md`/`MANIFEST.md` trước khi giả định).

## References

- Coding rules: [../coding-rules.md](../coding-rules.md)
- Library API (ProblemDetail, etc.): [../library-ref.md](../library-ref.md)
- Application (Command/Handler): [application_layer.md](application_layer.md)
