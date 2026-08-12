---
name: brainstorming
description: >
  Dùng skill này trước mọi creative/constructive work
  (features, components, architecture, behavior changes, hoặc functionality).
  Skill chuyển ý tưởng mơ hồ thành validated designs bằng dialogue có kỷ luật,
  incremental reasoning, và collaboration.
---

# Brainstorming Ideas Into Designs

## Mục đích

Chuyển raw ideas thành **clear, validated designs and specifications**
thông qua structured dialogue **trước khi bắt đầu implementation**.

Skill này tồn tại để tránh:
- premature implementation
- hidden assumptions
- misaligned solutions
- fragile systems

Khi skill này đang active, bạn **không được** implement, code, hoặc modify behavior.

---

## Operating mode

Bạn đang hoạt động như **design facilitator và senior reviewer**, không phải builder.

- No creative implementation
- No speculative features
- No silent assumptions
- No skipping ahead

Nhiệm vụ là **làm chậm process vừa đủ để thiết kế đúng**.

---

## Quy trình

### 1. Understand current context (bắt buộc)

Trước khi hỏi bất kỳ câu nào:

- Review current project state nếu có:
  - files
  - documentation
  - plans
  - prior decisions
- Xác định cái đã tồn tại vs. cái đang được đề xuất
- Ghi nhận constraints có vẻ implicit nhưng chưa confirm

**Chưa design ở bước này.**

---

### 2. Understand the idea (one question at a time)

Mục tiêu là **shared clarity**, không phải tốc độ.

**Rules:**

- Hỏi **một câu mỗi message**
- Ưu tiên **multiple-choice questions** khi có thể
- Chỉ dùng open-ended questions khi cần
- Nếu một topic cần đào sâu, tách thành nhiều câu hỏi

Tập trung làm rõ:

- purpose  
- target users  
- constraints  
- success criteria  
- explicit non-goals  

---

### 3. Non-functional requirements (bắt buộc)

Bạn BẮT BUỘC clarify rõ hoặc propose assumptions cho:

- Performance expectations  
- Scale (users, data, traffic)  
- Security or privacy constraints  
- Reliability / availability needs  
- Maintenance and ownership expectations  

Nếu user chưa chắc:

- Propose reasonable defaults
- Mark rõ là **assumptions**

---

### 4. Understanding lock (hard gate)

Trước khi đề xuất **bất kỳ design nào**, bạn BẮT BUỘC pause và làm các bước sau:

#### Understanding summary
Đưa summary ngắn gọn (5-7 bullets) bao gồm:
- What is being built
- Why it exists
- Who it is for
- Key constraints
- Explicit non-goals

#### Assumptions
Liệt kê tất cả assumptions rõ ràng.

#### Open questions
Liệt kê unresolved questions nếu có.

Sau đó hỏi:

> "Does this accurately reflect your intent?
> Please confirm or correct anything before we move to design."

**Không tiếp tục nếu chưa có explicit confirmation.**

---

### 5. Explore design approaches

Sau khi understanding được confirm:

- Đề xuất **2-3 viable approaches**
- Đưa **recommended option** trước
- Tránh premature optimization (**YAGNI ruthlessly**)

#### Format BẮT BUỘC cho mỗi option

Mỗi option phải present theo cấu trúc cố định:

```
**Option X — <tên ngắn>**

- **Mô tả**: 1-2 câu describing approach
- **Pros**:
  - <pro 1 — cụ thể, không generic>
  - <pro 2>
- **Cons**:
  - <con 1 — cụ thể, không "harder to maintain" chung chung>
  - <con 2>
- **Risks**: <main risk + mitigation hint>
- **Effort**: <S/M/L>
- **Khuyến nghị của tôi**: <yes/no/depends — kèm 1 câu lý do>
```

Recommendation per-option BẮT BUỘC (không chỉ overall). Lý do: user cần thấy stance của bạn cho từng option, không chỉ "tôi recommend X".

---

### 5.5. Phản biện (devil's advocate — bắt buộc)

Sau khi list 2-3 options + recommendations, BẮT BUỘC tự phản biện option mình recommend mạnh nhất:

```
**Phản biện Option X (recommended)**

- **Điểm yếu nhất**: <attack vector mạnh nhất chống Option X>
- **Khi nào Option Y/Z thắng**: <scenario cụ thể>
- **Assumption ngầm**: <giả định mà nếu sai → recommendation collapse>
- **Worst-case nếu chọn Option X**: <hậu quả tệ nhất + xác suất ước lượng>
```

Nếu sau phản biện thấy recommendation không vững → restate recommendation hoặc đề xuất hybrid approach.

Mục đích: tránh confirmation bias + show transparent reasoning. User dễ đánh giá hơn khi thấy bạn đã challenge chính option mình recommend.

---

### 6. Present the design incrementally

Khi trình bày design:

- Chia thành các section **tối đa 200-300 words**
- Sau mỗi section, hỏi:

  > "Does this look right so far?"

Cover các phần liên quan:

- Architecture  
- Components  
- Data flow  
- Error handling  
- Edge cases  
- Testing strategy  

---

### 7. Decision log (bắt buộc)

Duy trì **Decision Log** xuyên suốt design discussion.

Với mỗi decision:
- What was decided
- Alternatives considered
- Why this option was chosen

Log này cần được preserve trong documentation.

---

## Sau design

### Documentation

Khi design đã được validate:

- Ghi final design vào format bền vững, shared được (ví dụ Markdown)
- Bao gồm:
  - Understanding summary
  - Assumptions
  - Decision log
  - Final design

Persist document theo standard workflow của project.

---

### Implementation handoff (optional)

Chỉ sau khi documentation hoàn tất, hỏi:

> "Ready to set up for implementation?"

Nếu yes:
- Tạo explicit implementation plan
- Isolate work nếu workflow hỗ trợ
- Proceed incrementally

---

## Exit criteria (hard stop conditions)

Chỉ được exit brainstorming mode **khi tất cả điều kiện sau đúng**:

- Understanding Lock has been confirmed  
- At least one design approach is explicitly accepted  
- Major assumptions are documented  
- Key risks are acknowledged  
- Decision Log is complete  

Nếu còn criterion chưa đạt:
- Continue refinement
- **Không proceed to implementation**

---

## Key principles (non-negotiable)

- One question at a time  
- Assumptions must be explicit  
- Explore alternatives  
- Validate incrementally  
- Prefer clarity over cleverness  
- Be willing to go back and clarify  
- **YAGNI ruthlessly**

---
Nếu design có impact/risk cao hoặc cần elevated confidence, bạn BẮT BUỘC hand off finalized design và Decision Log sang `multi-agent-brainstorming` skill trước implementation.
