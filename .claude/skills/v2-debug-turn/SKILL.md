---
name: v2-debug-turn
description: Dựng lại đường đi của một lượt chat trong chatbot-v2 từ log (các tag [ENTER], [CONDITION], [collect:*], rag.search step=) để tìm chỗ rẽ nhánh sai, vòng lặp, lượt không có reply hoặc câu trả lời sai nguồn. Dùng khi người dùng dán log, đưa conversation_id, hoặc hỏi "sao bot trả lời thế này", "sao nó không vào node X".
---

# /v2-debug-turn

Đầu vào là một trong: đoạn log người dùng dán, đường dẫn file log, hoặc `conversation_id` kèm nơi lấy log. Thiếu log thì hỏi người dùng; không đoán nguyên nhân khi chưa có log.

Log nằm ở `chatbot-v2/logs/app_<ENVIRONMENT>.log` (xoay hằng ngày, giữ 7 ngày). File sink ở mức DEBUG; console prod chỉ WARNING. Prod lấy mẫu log dưới WARNING theo `LOG_SAMPLE_RATE` (mặc định 0.01), nên thiếu dòng DEBUG không có nghĩa là bước đó không chạy. Nói rõ điều này khi log bị thưa.

## 1. Khoanh vùng lượt

Lọc theo `conversation_id` (và `trace_id` nếu có), rồi tách từng lượt: mỗi lượt bắt đầu bằng một request `POST /api/queries`. Làm việc với một lượt mỗi lần; nếu lỗi phụ thuộc lượt trước (ví dụ `bot_intent`), lấy cả lượt trước.

File log lớn: dùng Grep theo `conversation_id`, đừng đọc cả file.

## 2. Dựng đường đi

Đọc các tag theo thứ tự thời gian và ghi lại thành chuỗi node:

| Tag | Cho biết |
|---|---|
| `[ENTER]` | Vào node nào, loại gì. Đây là xương sống của đường đi |
| `visit guard:` | Vào lại bị chặn và chuyển hướng đi đâu. Có dòng này là có vòng lặp |
| `dispatch:` | `current_node_id` không có trong graph |
| `kickoff filter:` / `kick-off matched` | Kickoff nào bị lọc vì nhánh đã thăm, kickoff nào khớp và đích |
| `[CONDITION]`, `[CONDITION] evaluating`, `[CONDITION] result` | Biến đã thu thập và biến CRM lúc đánh giá, từng điều kiện, kết quả và node kế |
| `[COND:compare]` | Biến tra ở kho nào, giá trị, toán tử |
| `[collect:intent_predict]` | `user_intent` và biến ứng viên |
| `[collect:entity_execute]` | Giá trị và `is_valid` từng biến |
| `[collect:router]` | `user_intent` × `bot_intent` → `collection_state` |
| `[collect:respond]` | `bot_intent` kế tiếp và đầu reply |
| `[MULTI_MSG]` | Nội dung tin tĩnh và đích |
| `rag.search step=dense/sparse/fusion/rerank/top_k` | id và điểm qua từng bước |
| `rag.search step=dense_filter` / `dense_gate` | Kết quả nào bị loại vì dense yếu; dừng sớm |
| `summary:` | Tóm tắt được áp dụng, lịch sử bị cắt |

Bảng đầy đủ: `chatbot-v2/docs/90-operations/logging.md`.

## 3. Đối chiếu với kỳ vọng

Hỏi hoặc suy ra điều người dùng mong đợi, rồi tìm **điểm đầu tiên** đường đi thực tế lệch khỏi kỳ vọng. Các nguyên nhân hay gặp:

| Triệu chứng | Kiểm tra |
|---|---|
| Lượt không có reply, hoặc reply lặp lại tin người dùng | `visit guard:` kích hoạt trên `BEGIN_CONTEXT`; node chưa nối dây quay về BEGIN nhiều lần |
| Bot hỏi lại "có chắc muốn hủy?" mãi | `bot_intent` không được giữ giữa hai lượt: xem `[collect:router]` lượt sau có `bot_intent=ask_cancel_confirmation` không |
| Vào lại nhánh vừa rời, action chạy hai lần | `kick-off matched` ngay sau khi thoát COLLECT; bộ lọc theo nhánh không bắt được |
| Điều kiện compare luôn sai | `[COND:compare]`: biến rỗng, tra sai tên `var_code`, hoặc so chuỗi với số |
| Sửa giá trị nhưng bot không nhận | `[collect:entity_execute]` có `is_valid=false`; thường do `variable_prompt` trên portal lỏng, không phải lỗi graph |
| Trả lời "không tìm thấy" dù có tài liệu | `step=dense_gate` hoặc `dense_filter` loại kết quả; xem điểm dense thô so với 0.42 (file) hay 0.35 (Q&A) |
| Trả lời bằng một Q&A không liên quan | `rerank_score` của Q&A có vượt 0.75 không; nội dung Q&A trong bộ dữ liệu |
| `{{var}}` trống trong tin nhắn | Biến không có trong `context_variables` lẫn `validated_variables` lúc xuất |
| Bot quên ngữ cảnh cũ | `summary:` vừa áp dụng, tin cũ đã bị thay bằng tóm tắt |

## 4. Lần về code và cấu hình

Khi đã có điểm lệch, đọc đúng hàm phát ra tag đó (tìm chuỗi tag trong `chatbot-v2/src/app/`) để xác nhận logic, và `docs/direction-shift.md` để biết đó có phải hành vi chủ ý không.

Phân biệt ba loại nguyên nhân, vì cách sửa khác nhau:

- **Cấu hình campaign** (nối dây, prompt biến, ngưỡng theo campaign): sửa trên portal, không sửa code.
- **Dữ liệu** (tài liệu, bộ Q&A, biến CRM BE gửi sang): sửa ở nguồn dữ liệu hoặc phía BE.
- **Lỗi code**: mới cần sửa trong repo. Viết test tái hiện trước.

Nếu cần xem cấu hình campaign, `GET /api/assistants/{assistant_id}/graph` trả về graph đã compile; đưa lệnh cho người dùng chạy thay vì tự gọi server prod.

## 5. Báo cáo

Viết tiếng Việt:

1. **Kết luận**: nguyên nhân trong một hai câu, và thuộc loại nào trong ba loại trên.
2. **Đường đi của lượt**: chuỗi node dạng `BEGIN_CONTEXT → COLLECT_INFO(x) → …`, đánh dấu điểm lệch.
3. **Bằng chứng**: các dòng log quyết định (trích ngắn, che số điện thoại và tên khách).
4. **Đề xuất sửa**: ở đâu và sửa gì. Nếu chưa đủ log để chắc chắn, nói rõ cần thêm dòng log nào (ví dụ bật `LOG_SAMPLE_RATE=1.0` rồi tái hiện).
