# Conventions

## Ngôn ngữ

Tiếng Việt là chính cho prose và instruction.

Giữ English cho technical terms và developer-facing terms thông dụng khi đó là cách dev đọc tự nhiên hơn,
ví dụ: `workflow`, `feature`, `status`, `review`, `test`, `handoff`, `scope`, `checklist`, `validation`,
`agent`, `skill`, `pipeline`, `source-of-truth`, `commit`, `build`, `deploy`.

Không dịch máy móc các term này nếu bản dịch làm instruction khó đọc, lệch convention ngành, hoặc dễ nhầm
với identifier/code.

## Commit Convention

Format: `<type>(<scope>): <subject>` — subject viết thường, imperative, tối đa 72 ký tự.

Types: `feat` | `fix` | `refactor` | `perf` | `test` | `docs` | `style` | `chore` | `hotfix` | `wip`

Examples:
- `feat({{BOUNDARY_NAME}}): add handler for X`
- `fix({{BOUNDARY_NAME}}): resolve dedupe race condition`
- `wip({{BOUNDARY_NAME}}): partial outbox drain implementation, continuing next session`

Breaking change: thêm `!` sau type và ghi `BREAKING CHANGE:` trong footer.

## WIP Commits (Incomplete Sessions)

Khi session kết thúc với feature chưa xong, dùng type `wip` với message format sau:

```
wip(<scope>): <what's partially done>

Completed:
- [việc đã xong + evidence nếu có]

Remaining:
- [việc chưa làm]

Current state: compiles [yes/no] | tests [X/Y pass]
Next session: [action cụ thể, file:line nếu có]
```

`wip` commits **không được merge vào main** — chỉ dùng cho handoff giữa sessions.
Khi feature hoàn thành: squash hoặc amend thành commit type chính thức.
