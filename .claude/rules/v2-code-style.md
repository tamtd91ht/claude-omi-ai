---
paths:
  - "chatbot-v2/src/**"
  - "chatbot-v2/tests/**"
  - "chatbot-v2/scripts/**"
---

# V2: quy ước code

Python 3.12, quản lý bằng `uv`. CI kiểm các mục dưới đây, nên code không đạt sẽ bị từ chối.

## Format, lint, kiểu

- Format bằng YAPF theo `.style.yapf` (pep8, cột 140, `dedent_closing_brackets`). Không format lại `src/app/schemas/api_contract.py`: YAPF 0.43.0 không đọc được cú pháp generic class của 3.12.
- `ruff check src/ tests/` (dài dòng 140).
- `mypy src/app` ở chế độ `strict`: mọi hàm có type đầy đủ, không `Any` ngầm. Thư mục `tests/` được miễn.

## Cấu hình và phụ thuộc

- Mọi endpoint, key, địa chỉ bootstrap lấy từ `Settings` (`src/app/core/config.py`) qua biến môi trường. Không hard-code. Biến mới phải có dòng mẫu trong `.env.example`.
- Không khai báo client, model hay state ở cấp module. Tạo trong `lifespan` và truyền qua dependency (`CompilerDeps`, `NodeRuntime`, `core/deps.py`). `tests/lint/test_no_module_level_globals.py` kiểm điều này.
- Không viết địa chỉ IP Kafka trong code (`tests/lint/test_no_hardcoded_kafka_ips.py`).
- Tool, node và pipeline dùng Protocol (`LLMProvider`, `EmbeddingProvider`, `VectorDBProvider`, `RerankerProvider`, `DecisionProvider`), không dùng kiểu của SDK trực tiếp. Đổi nhà cung cấp không được buộc sửa nơi gọi.

## Log

- Chỉ dùng `loguru.logger`. Không `print()`, không `logging.getLogger(__name__)`.
- Format lười: `logger.debug("Payload: {}", payload)`, không dùng f-string.
- Giữ nguyên các tag hiện có (`[ENTER]`, `[CONDITION]`, `[COND:compare]`, `[MULTI_MSG]`, `[collect:*]`, `rag.search step=`); đội vận hành tra log theo tag. Thêm tag mới thì bổ sung vào bảng trong `docs/90-operations/logging.md`.

## Async

- Tool trong một node chạy song song; một tool lỗi trả `ToolResult` rỗng, không raise ra khỏi node.
- Không gọi I/O chặn trong event loop. Việc nặng CPU (BM25, reranker) đẩy ra executor như code hiện có.
- Việc chạy nền kiểu fire-and-forget (lưu NLU record, tóm tắt) phải nuốt lỗi và ghi log, không được làm hỏng lượt chat.

## Test

- Bố cục: `tests/unit` (nhanh, cô lập), `tests/integration` (cần dịch vụ ngoài hoặc fake), `tests/e2e`, `tests/lint`. Đặt test mới theo đúng vùng code nó kiểm.
- `asyncio_mode = "auto"`: test async không cần decorator.
- Dùng `fakeredis` và `mongomock-motor` có sẵn thay vì dịch vụ thật trong unit test.
- Sửa lỗi thì thêm test tái hiện lỗi trước.
