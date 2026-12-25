---
paths:
  - "ai-chatbot/**"
---

# V1 (`ai-chatbot`): chỉ bảo trì

V1 đang phục vụ prod. Tính năng mới làm ở `chatbot-v2`. Ở đây chỉ sửa lỗi, và sửa ở mức nhỏ nhất giải quyết được lỗi: không refactor, không đổi tên, không dọn code xung quanh.

## Bẫy đã biết (nguồn: `ai-chatbot/docs/operations.md`)

- **Hai đường trả lời đã lệch nhau.** `POST /api/queries` và `POST /api/queries/stream` có cài đặt riêng (đường stream không có `thread_id`, tự viết lại bước kiểm tra answerability, lưu tin nhắn user sau khi trả lời xong). Sửa một đường thì phải mở đường kia và quyết định có sửa theo không; ghi rõ quyết định trong báo cáo.
- **`assistant.model` không quyết định model trả lời.** `OMIBotRun.setup` dựng chain trả lời bằng `gpt-4o-mini`. `assistant.model` chỉ dùng cho prompt hỏi biến thiếu, bước validate Q&A và đếm token dự phòng.
- **Hàm tên `reciprocal_rank_fusion` thực chất là DBSF.** Đừng "sửa" cho khớp tên.
- **`app/src/graph/` là code chết**, app không import. Không sửa ở đó, không dùng làm tham chiếu hành vi.
- **Docker chạy Python 3.11 và cài từ `requirements.txt`**, còn `pyproject.toml`/`uv.lock` yêu cầu 3.12. Thêm thư viện thì phải cập nhật cả hai, và không dùng cú pháp chỉ có ở 3.12.
- **`tests/` bị `.gitignore` bỏ qua** (dòng `test*`). Test mới cần `git add -f`, và nêu điều này với người dùng.
- **Chọn file cấu hình theo biến `ENV`**, không phải `ENVIRONMENT`. Thiếu `ENV=prod` thì container nạp `config/dev.yaml`.
- **Host bị hard-code** (OMI NLU, OMI post API, Kafka broker) và prod đang gọi host `-stg`. Không thêm host hard-code mới; nếu phải đụng tới thì chuyển sang biến môi trường.
- **Upload trực tiếp `upload_file` đang hỏng** ở `convert_to_v2`; chỉ `file_url`, `website`, `post_id` hoạt động.
- **Hàng đợi ingest là MongoDB** (`beanie_batteries_queue`), không phải Kafka. Kafka chỉ dùng cho sự kiện trạng thái cuối.

## Khi sửa

- Xác định luồng trong `docs/how-it-works.md` trước (① query, ② ingest, ③ detectors, ④ Q&A, ⑤ auto-responder).
- Thay đổi ở `/api/detectors/*` ảnh hưởng trực tiếp việc rẽ nhánh kịch bản của flow engine OMI; kiểm tra `gate_context` (intent và entity cùng một `input` dùng chung).
- Thay đổi phần ingest thì worker phải được build lại riêng (`ingest_worker_prod`); nêu điều này trong báo cáo vì deploy API không tự cập nhật worker.
- Sửa xong mà hành vi trong `docs/how-it-works.md` hoặc mục known issues thay đổi thì cập nhật docs cùng lúc.
- Không deploy. Lệnh deploy nằm trong `docs/operations.md` và do người dùng chạy.
