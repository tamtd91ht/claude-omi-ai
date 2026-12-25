---
name: v2-check
description: Chạy chuỗi kiểm tra giống CI của chatbot-v2 (yapf, ruff, mypy, pytest unit) và báo lỗi theo file. Dùng trước khi commit hoặc push thay đổi trong chatbot-v2, hoặc khi người dùng nói "check", "chạy CI", "kiểm tra trước khi push".
---

# /v2-check

Chạy lại cục bộ những gì `chatbot-v2/.github/workflows/ci.yml` kiểm. Remote là GitLab nên không mặc định pipeline đó sẽ chạy thay.

Đối số tùy chọn: `full` để chạy toàn bộ test kèm coverage thay vì chỉ unit test.

## Điều kiện

Mọi lệnh chạy trong `chatbot-v2/`. Kiểm tra `uv --version` trước. Nếu không có `uv`: dừng, báo người dùng rằng máy chưa có `uv` trong PATH và skill này cần nó. Không tự cài `uv`, không thay bằng `pip`.

## Các bước

Chạy tuần tự, bước nào lỗi vẫn chạy tiếp các bước sau để có bức tranh đầy đủ.

1. **Format**
   ```bash
   uvx pre-commit run yapf --all-files
   ```
   Lệnh này tự sửa file. Nếu có file bị sửa, liệt kê bằng `git status --short` và nói rõ đó là thay đổi format.

2. **Lint**
   ```bash
   uv run ruff check src/ tests/
   ```

3. **Kiểu**
   ```bash
   uv run mypy src/app --ignore-missing-imports
   ```

4. **Test**

   Mặc định:
   ```bash
   uv run pytest tests/unit tests/lint -q
   ```
   Với `full` (CI yêu cầu coverage tối thiểu 80%):
   ```bash
   OPENAI_API_KEY=sk-test-placeholder MONGODB_URI=mongodb://localhost:27017 REDIS_URL=redis://localhost:6379 QDRANT_URL=http://localhost:6333 KAFKA_BOOTSTRAP_SERVERS=localhost:9092 uv run pytest --cov=src/app --cov-fail-under=80
   ```
   Các giá trị trên là giá trị giả mà CI dùng. Test `integration` và `e2e` có thể cần dịch vụ thật; test nào lỗi vì không kết nối được thì báo riêng, đừng gộp với lỗi logic.

## Xử lý lỗi

- Lỗi do thay đổi trong phiên này: sửa rồi chạy lại đúng bước đó.
- Lỗi có sẵn từ trước, ở file không đụng tới: không sửa, chỉ báo. Xác nhận bằng `git stash` là không cần thiết; so với danh sách file trong `git diff --name-only` là đủ.
- Không tắt kiểm tra để cho qua: không thêm `# type: ignore`, `# noqa`, `@pytest.mark.skip` hay hạ ngưỡng coverage, trừ khi người dùng yêu cầu.

## Báo cáo

Một bảng bốn dòng (format, lint, kiểu, test) với trạng thái đạt hoặc lỗi và số lỗi. Sau đó liệt kê lỗi theo `file:dòng`, tách "do thay đổi này" và "có sẵn". Bước nào không chạy được thì ghi rõ lý do; không ghi là đạt.
