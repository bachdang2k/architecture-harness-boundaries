# Template — Validation Checklist (Go, Clean Architecture)

> **Thiết kế mới, chưa qua port thật — xem [../../README.md](../../README.md).**

## Architecture Verification

- [ ] Domain struct KHÔNG import package ngoài stdlib + domain khác cùng module
- [ ] Domain struct chứa business logic (state machine transitions, guard invariant)
- [ ] Persistence struct (`{{entity}}Row`) tách biệt domain struct — KHÔNG có `db` tag lẫn vào domain
- [ ] Repository interface (Port) định nghĩa trong `domain/`, implementation trong `adapter/repository/`
- [ ] Repository trả về domain struct, KHÔNG trả về persistence row struct
- [ ] KHÔNG có interface lớn (>3-4 method) "phòng khi cần" — tách theo nhu cầu consumer thật

## Layer Dependency

- [ ] `usecase` → `domain` (OK)
- [ ] `adapter` → `domain` (OK, implement Port)
- [ ] `handler` → `usecase` (OK)
- [ ] `domain` → `usecase`/`adapter`/`handler` (CẤM)
- [ ] `adapter` → `usecase` (CẤM, trừ khi implement output port định nghĩa ở usecase/port)

## Domain Layer

- [ ] Domain struct chứa TẤT CẢ business logic (state machine)
- [ ] Domain error là sentinel (`var Err... = errors.New(...)`) hoặc typed error, KHÔNG generic `errors.New`
      rải rác không có nghĩa tái sử dụng
- [ ] Method domain tên theo business action, không phải CRUD kỹ thuật

## Infrastructure Layer (adapter/)

- [ ] Persistence struct chỉ cho persistence (KHÔNG business logic)
- [ ] Repository implementation implement đúng interface domain định nghĩa
- [ ] Outbox/Inbox theo `templates/messaging_kit.md` — KHÔNG tự bịa generic pattern khác khi HLD đã quyết
      định cụ thể

## Naming & Style

- [ ] `gofmt`/`goimports` clean (không format thủ công lệch chuẩn)
- [ ] `go vet` clean
- [ ] Naming lint gate (`scripts/golang/lint-naming.py`) PASS — không banned term làm phần phân biệt
      duy nhất trong tên
- [ ] Exported symbol có Godoc comment bắt đầu bằng tên symbol
