---
name: v2-adr
description: Ghi nhận một thay đổi hành vi trong chatbot-v2 bằng cách tạo ADR mới trong docs/adr và thêm mục tương ứng vào docs/direction-shift.md. Dùng khi một hành vi đã mô tả trong docs bị đổi, khi chọn một phương án có đánh đổi, hoặc khi người dùng nói "viết ADR", "ghi lại quyết định".
---

# /v2-adr

Đối số: mô tả ngắn quyết định. Nếu không có, suy từ thay đổi vừa làm trong phiên và xác nhận tiêu đề với người dùng trước khi ghi.

Mọi file viết bằng tiếng Anh, theo quy ước trong `.claude/rules/v2-docs-sync.md`.

## 1. Thu thập nội dung

Cần đủ bốn thứ trước khi viết. Lấy từ diff, hội thoại và docs hiện có; thiếu thứ nào thì hỏi người dùng, không tự bịa lý do.

- **Trước đây** hành vi là gì (dẫn mục docs hoặc ADR cũ mô tả nó).
- **Bây giờ** hành vi là gì, nêu tên hàm, class, biến cấu hình liên quan.
- **Vì sao**: sự cố prod, số liệu eval, yêu cầu của BE. Có ngày và con số thì ghi.
- **Đánh đổi**: được gì, mất gì, phương án nào đã cân nhắc và loại.

## 2. Chọn số

```bash
ls chatbot-v2/docs/adr/
```

Lấy số lớn nhất hiện có cộng một, viết ba chữ số. Thư mục đang có số trùng (hai file 009, hai file 010) và thiếu 011; không đổi tên file cũ, không lấp số thiếu.

Tên file: `chatbot-v2/docs/adr/NNN-kebab-case-title.md`.

## 3. Viết ADR

```markdown
# ADR NNN: <Title>

## Status
Accepted

## Context

<Tình huống và vấn đề. Hành vi cũ. Dữ kiện dẫn tới quyết định.>

## Decision

<Quyết định, đủ cụ thể để người đọc biết code làm gì: tên Protocol, hàm,
biến cấu hình, giá trị mặc định, hành vi khi lỗi.>

## Consequences

Positives
- ...

Negatives
- ...
```

Dùng `Proposed` thay cho `Accepted` nếu code chưa merge và người dùng chưa chốt.

Nếu ADR này thay thế một ADR cũ: sửa `Status` của ADR cũ thành `Superseded by ADR NNN` và nhắc ADR cũ trong mục Context của ADR mới.

## 4. Cập nhật `docs/direction-shift.md`

- Hành vi chưa có mục: thêm mục mới **phía trên** dòng `---` cuối file, theo mẫu:

  ```markdown
  ## <Tên hành vi>

  - **Old**: ...
  - **New**: ... See ADR NNN.
  - **Reason**: ...
  ```

- Hành vi đã có mục: sửa dòng `New` và `Reason`, hoặc thêm `- **Addendum (YYYY-MM-DD)**: ...` nếu là bổ sung. Phần bị thay thế thì gạch bằng `~~…~~` và ghi "Superseded — see …"; không xóa.

## 5. Các file liên quan

Kiểm tra và sửa nếu bị ảnh hưởng:

- File chủ đề trong `docs/<nhóm>/` mô tả hành vi này, và `outline.md` của nhóm.
- Danh sách "Quick facts" trong `docs/README.md`.
- `docs/00-overview/glossary.md` nếu thêm hoặc đổi nghĩa một thuật ngữ.
- `.claude/rules/v2-graph-invariants.md` hoặc `v2-rag.md` ở gốc `omi-ai` nếu quyết định làm đổi một bất biến hay một ngưỡng ghi ở đó.

## 6. Báo cáo

Liệt kê các file đã tạo và sửa, kèm tóm tắt quyết định trong một hai câu. Không commit trừ khi người dùng yêu cầu; nếu commit thì ADR đi cùng commit với thay đổi code.
