# Template: Slice — Controller (chỉ khi boundary có endpoint)

> Verify CHARTER §NON-NEGOTIABLES trước — nếu boundary event-driven only (không REST công khai), layer
> này chỉ áp dụng nếu FEAT/HLD yêu cầu rõ 1 internal/admin/actuator endpoint (hiếm). Nếu boundary không
> có controller nào, layer này không cần coverage.

Load khi viết test `layer: slice-controller`. `@WebMvcTest`, mock Handler, KHÔNG khởi động DB/broker/cache.

```java
package {{base.package}}.interfaces.rest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.BDDMockito.given;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest({{Resource}}Controller.class)   // T11: slice, no full context
class {{Resource}}ControllerSliceTest {

    @Autowired MockMvc mockMvc;
    @MockitoBean {{Verb}}{{Noun}}Handler handler;   // Spring Boot ≥3.4 — verify version trước khi dùng

    @Test
    @DisplayName("TC-FEAT-{{FEAT_PREFIX}}-{{NNN}}-{{MMM}} — {{mô tả VN}}")
    void action_returnsExpectedResponse() throws Exception {
        // given
        given(handler.handle(org.mockito.ArgumentMatchers.any())).willReturn(/* result */ null);

        // when + then
        mockMvc.perform(get("/v1/{{resource}}"))
                .andExpect(status().isOk());
    }
}
```

## Checklist
- [ ] `@WebMvcTest({{Controller}}.class)` — KHÔNG `@SpringBootTest` (T6/T11).
- [ ] Service/Handler mock bằng `@MockitoBean` (Spring Boot ≥3.4) hoặc `@MockBean`.
- [ ] Stub/verify dùng BDDMockito `given(...).willReturn(...)`.
- [ ] `MockMvc` autowired; KHÔNG khởi động DB/broker/cache.
- [ ] 1 method = 1 TC-ID + 1 behavior; 3 block GWT (T1/T2/T8).
