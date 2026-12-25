# Quy trình git

Hai repo độc lập trên GitLab, remote `origin`:

- `https://gitlab.vihatgroup.com/vihat-saas/crm/nlp-process/ai-chatbot`
- `https://gitlab.vihatgroup.com/vihat-saas/crm/nlp-process/chatbot-v2`

Thư mục gốc `omi-ai/` nằm trong một repo khác không liên quan. Luôn chạy `git -C ai-chatbot …` hoặc `git -C chatbot-v2 …` (hoặc `cd` vào repo con); không chạy `git` ở gốc.

## Nhánh

- Nhánh làm việc mặc định của cả hai repo là `dev`.
- V1: `prod` là nhánh phát hành, merge từ `dev`. `on_premise/idc` là nhánh on-premise.
- Tách nhánh mới từ `dev`: `fix/<mô-tả-ngắn>`, `feat/<mô-tả-ngắn>`, `docs/<…>`, `chore/<…>`.
- Không commit thẳng lên `dev` hay `prod`. Thay đổi vào `dev` qua Merge Request trên GitLab.
- Không push lên `prod`, không force push. Hook `block_dangerous_bash.py` chặn hai việc này.

## Commit

- Chỉ commit hoặc push khi người dùng yêu cầu.
- Message tiếng Anh, kiểu conventional commit, có scope khi rõ ràng: `fix(language): treat short unaccented messages as unknown language`, `test: reproduce router skipping file search via a non-existent API`.
- Sửa lỗi: commit test tái hiện lỗi trước (`test: reproduce …`), rồi commit sửa (`fix: …`).
- Thay đổi hành vi V2 đi cùng thay đổi docs trong một commit (xem `v2-docs-sync.md`).
- Trước khi `git add`, xem `git status` để chắc không có `.env*`, file log, file dữ liệu hay file nháp ở gốc repo.

## Push

Push lên `gitlab.vihatgroup.com` phải đặt biến để không treo chờ hộp thoại đăng nhập:

```bash
GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0 git -C chatbot-v2 push -u origin <nhánh>
```

Nếu lệnh báo lỗi xác thực thì dừng và báo người dùng; không thử lại nhiều lần.

## CI

`chatbot-v2` có `.github/workflows/ci.yml` (yapf, ruff, mypy, pytest với coverage tối thiểu 80%). Remote là GitLab nên không mặc định rằng pipeline này chạy; kiểm tra cục bộ bằng `/v2-check` trước khi push. `ai-chatbot` không có CI.
