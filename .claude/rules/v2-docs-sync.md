---
paths:
  - "chatbot-v2/docs/**"
  - "chatbot-v2/src/app/**"
---

# V2: giữ docs khớp với code

Docs của `chatbot-v2` là nguồn tham chiếu khi vận hành và debug prod. Thay đổi hành vi mà không sửa docs được coi là chưa xong.

## Khi nào phải sửa docs

Trong cùng commit với thay đổi code:

- Đổi một hành vi đã mô tả trong `docs/` → sửa file chủ đề tương ứng **và** thêm hoặc cập nhật mục trong `docs/direction-shift.md` theo mẫu `Old` / `New` / `Reason`. Mục đã có thì sửa dòng `New`/`Reason` hoặc thêm `Addendum (YYYY-MM-DD)`, không xóa lịch sử; phần bị thay thế thì gạch (`~~…~~`) và ghi "Superseded".
- Quyết định có đánh đổi (chọn phương án này thay vì phương án khác) → thêm ADR. Dùng skill `/v2-adr`.
- Đổi một trong các "Quick facts" → sửa cả danh sách trong `docs/README.md`.
- Thêm tag log → sửa bảng trong `docs/90-operations/logging.md`.
- Thêm biến môi trường → sửa `docs/90-operations/config.md` và `.env.example`.

Không cần sửa docs khi chỉ refactor không đổi hành vi, sửa test, hoặc sửa lỗi đưa code về đúng hành vi docs đã mô tả.

## Quy ước viết

- Tiếng Anh, kỹ thuật, ngắn gọn.
- Một chủ đề một file, khoảng 100–200 dòng; dài hơn thì tách.
- Tài liệu chủ đề không ghi đường dẫn file nguồn hay số dòng (code đổi vị trí liên tục). Gọi tên hàm, class, biến cấu hình là đủ.
- Mỗi thư mục có `outline.md`; thêm file mới thì thêm dòng vào outline đó.
- ADR: `docs/adr/NNN-title.md`, các mục `Status` (`Accepted | Superseded | Proposed`), `Context`, `Decision`, `Consequences`.

## ADR: lưu ý đánh số

Thư mục `docs/adr/` hiện có hai file số 009, hai file số 010 và không có 011 (dù `direction-shift.md` nhắc ADR 011). Không đổi tên file cũ vì nhiều docs đang trỏ tới. ADR mới lấy số lớn nhất hiện có cộng một.
