---
name: v1-hotfix
description: Quy trình sửa một lỗi prod trong ai-chatbot (V1): khoanh vùng luồng, viết test tái hiện, sửa tối thiểu, kiểm tra đường stream, chuẩn bị nhánh và MR vào dev. Dùng khi người dùng báo lỗi ở V1, ở các endpoint /api/queries, /api/detectors, ingest file, hoặc nói "hotfix V1".
---

# /v1-hotfix

Đối số: mô tả lỗi, kèm log hoặc request mẫu nếu có.

V1 đang chạy prod và chỉ bảo trì. Mục tiêu là bản sửa nhỏ nhất giải quyết lỗi, có test chứng minh. Đọc `.claude/rules/v1-maintenance.md` trước; các bẫy ở đó quyết định phần lớn cách sửa.

Mọi lệnh chạy trong `ai-chatbot/`.

## 1. Khoanh vùng

Xác định lỗi thuộc luồng nào trong `docs/how-it-works.md`:

| Luồng | Điểm vào | Logic chính |
|---|---|---|
| ① Trả lời | `app/api/queries/endpoints.py` | `OMIBotRun` trong `app/src/chains.py`, `app/src/retrievers.py` |
| ② Ingest | `app/api/files/`, `app/api/vector_stores/files/` | `tasks.py`, worker `app/task_runner.py` |
| ③ Detectors | `app/api/detectors/endpoints.py` | `gate_context`, `app/src/date_resolution.py` |
| ④ Q&A | `app/api/question_answers/` | `items/tasks.py` |
| ⑤ Auto-responder | `app/api/conversations/endpoints.py` | |

Kiểm tra mục known issues trong `docs/operations.md`: lỗi có thể đã được ghi nhận, kèm hướng sửa.

Đọc code tới khi giải thích được vì sao đầu vào đó cho kết quả sai. Chưa giải thích được thì chưa sửa.

## 2. Nhánh

```bash
git status
git switch dev && git pull --ff-only    # chỉ khi cây làm việc sạch; nếu không, hỏi người dùng
git switch -c fix/<mô-tả-ngắn>
```
Nếu `git pull` bị treo hoặc lỗi xác thực, dùng `GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0` và báo người dùng nếu vẫn lỗi.

## 3. Test tái hiện

Viết test thất bại trên code hiện tại, đặt trong `tests/` (mẫu sẵn có: `tests/test_action_routing.py`). Mock LLM và dịch vụ ngoài; test không gọi OpenAI thật, không cần `.env`.

```bash
uv run pytest tests/<file>.py -q
```

Xác nhận test **đỏ** vì đúng nguyên nhân đã tìm. `tests/` bị `.gitignore` bỏ qua (dòng `test*`), nên khi commit phải `git add -f tests/<file>.py`.

Không có `uv`: báo người dùng và dừng ở đây cho tới khi họ quyết định cách chạy test.

Lỗi không tái hiện được bằng test đơn vị (chỉ xảy ra với dữ liệu prod, phụ thuộc hạ tầng): nói rõ điều đó, mô tả cách kiểm chứng thay thế, và hỏi người dùng trước khi sửa mà không có test.

## 4. Sửa

- Chỉ sửa đúng chỗ gây lỗi. Không refactor, không đổi tên, không format lại file.
- Sửa ở `/api/queries` thì mở `/api/queries/stream` (và ngược lại): hai đường có cài đặt riêng. Quyết định có sửa cả hai không và ghi lý do.
- Không dùng cú pháp riêng của Python 3.12; image prod chạy 3.11.
- Thêm thư viện thì cập nhật cả `requirements.txt` và `pyproject.toml`.
- Không hard-code host, key. Không sửa trong `app/src/graph/` (code chết).

Chạy lại test: phải **xanh**. Chạy thêm các test hiện có trong `tests/` để chắc không làm hỏng gì.

## 5. Docs

Nếu bản sửa làm đổi hành vi mô tả trong `docs/how-it-works.md`, hoặc xóa một mục khỏi known issues trong `docs/operations.md`, sửa docs cùng lúc.

## 6. Commit và MR (chỉ khi người dùng yêu cầu)

Hai commit, message tiếng Anh, theo đúng cách repo đang làm:

```
test: reproduce <hiện tượng>
fix: <điều đã sửa>
```

Push:
```bash
GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0 git push -u origin fix/<mô-tả-ngắn>
```
MR vào `dev` trên GitLab. Không push lên `prod`, không deploy.

## 7. Báo cáo

- Nguyên nhân gốc, một hai câu.
- File và dòng đã sửa.
- Kết quả test: lệnh đã chạy và đầu ra đỏ trước, xanh sau.
- Đường stream: đã sửa theo hay không, vì sao.
- Việc người dùng cần làm để lên prod: merge `dev` → `prod`, chạy `scripts/build_prod.sh`, và build lại `ingest_worker_prod` nếu bản sửa đụng phần ingest.
- V2 có cùng lỗi không: nếu logic tương ứng tồn tại ở `chatbot-v2`, nêu ra (có thể giao agent `v1-v2-parity-checker` kiểm tra).
