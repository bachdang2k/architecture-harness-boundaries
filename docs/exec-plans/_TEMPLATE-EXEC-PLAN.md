# <Tên kế hoạch thực thi>

> Naming: dùng `exec-plan-YYYYMMDD-<kebab-scope>.md` cho plan thông thường, hoặc `exec-plan-YYYYMMDD-feat-XXX-<kebab-scope>.md` cho pipeline/feature plan. `<kebab-scope>` viết thường, không dấu, chỉ dùng `a-z`, `0-9`, `-`, và giữ nguyên filename khi move từ `active/` sang `completed/`.

| Trường | Giá trị |
|---|---|
| Status | active - <phase/trạng thái hiện tại> |
| Created | YYYY-MM-DD |
| Completed | - |
| Owner | <agent/người phụ trách/session> |
| Scope | <phạm vi feature/CR/task trong 1 câu> |

## Mục tiêu

- <Mục tiêu 1>
- <Mục tiêu 2>
- <Mục tiêu 3>

## Quyết định kỹ thuật

| # | Quyết định | Lý do |
|---|---|---|
| D1 | <Quyết định> | <Lý do/trade-off> |

## Phạm vi

### Trong phạm vi

- <Hạng mục thuộc phạm vi>

### Ngoài phạm vi

- <Non-goal rõ ràng>

## Bố cục file

### Tạo mới

- [path/to/new-file.md](../relative/path/from/this-plan.md) - <mục đích>

### Sửa

- [path/to/existing-file.md](../relative/path/from/this-plan.md) - <tóm tắt thay đổi>

### Xóa

- [path/to/deleted-file.md](../relative/path/from/this-plan.md) - <lý do>

### Giữ nguyên

- `<generic/path/*.md>` - <lý do giữ nguyên>

## Cách chạy

```bash
<command>
```

## Tham chiếu API / Event / Workflow

| Mã | Contract | Ghi chú |
|---|---|---|
| <ID> | `<method/event/transition>` | <ghi chú> |

## Checklist

### Phase 1 - <tên phase>

- [ ] <việc cần làm>
- [ ] <verification>

### Phase 2 - <tên phase>

- [ ] <việc cần làm>
- [ ] <verification>

## Bằng chứng verification

| Check | Command | Result |
|---|---|---|
| <check> | `<command>` | <pending/pass/fail + evidence> |

## Rủi ro & vấn đề mở

| # | Rủi ro / Vấn đề | Cách xử lý / Next Action |
|---|---|---|
| R1 | <rủi ro> | <cách xử lý> |

## Tài liệu liên quan

- Source: [<nhãn file>](../relative/path/from/this-plan.md)
- Checklist: [<nhãn file>](../relative/path/from/this-plan.md)
- Handoff: [<nhãn file>](../relative/path/from/this-plan.md)

## Handoff / Next Task

- Next owner: <agent/người phụ trách>
- Next action: <hành động cụ thể>
- Task subject: `<subject nếu có>`
