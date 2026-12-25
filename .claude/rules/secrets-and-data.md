# Secret và dữ liệu khách hàng

Áp dụng cho cả hai repo.

## Không đọc, in, sửa, tìm kiếm trong các file sau

- `.env`, `.env.dev`, `.env.prod` ở cả hai repo. `ai-chatbot/.env` đang bị track trong git và chứa key thật của các nhà cung cấp LLM cùng chuỗi kết nối.
- `ai-chatbot/config/dev.yaml`, `ai-chatbot/config/product.yaml`: có MongoDB URI kèm mật khẩu.
- `ai-chatbot/resource/user-*/`, `ai-chatbot/nohup.out`, `ai-chatbot/outputs.json`: dữ liệu khách hàng.

Cần biết tên biến môi trường thì đọc `chatbot-v2/.env.example`, `chatbot-v2/src/app/core/config.py` hoặc `ai-chatbot/app/settings.py`.

Hook `block_secrets.py` chặn các truy cập này. Khi bị chặn, không tìm đường vòng (đổi công cụ, viết script, giao subagent); nói rõ cho người dùng và để họ tự chạy nếu thật sự cần.

## Khi viết code, test, docs, log

- Không đưa API key, token, mật khẩu, URI có thông tin đăng nhập vào code, fixture, docs, commit message hay câu trả lời.
- Không đưa nội dung hội thoại thật, số điện thoại, tên khách hàng vào test hay docs. Dùng dữ liệu giả.
- Không thêm log in ra header `Authorization` hay toàn bộ body request. V1 đang mắc lỗi này ở `CurlLoggerMiddleware`; không lặp lại ở V2.
- Mọi giá trị cấu hình mới đi qua `Settings` (biến môi trường), kèm một dòng mẫu không có giá trị thật trong `.env.example`.

## Gọi dịch vụ ngoài

Không gửi tên khách hàng, email, `assistant_id`/`conversation_id` thật hay nội dung hội thoại ra dịch vụ ngoài (tìm kiếm web, pastebin…) khi tra cứu.
