---
paths:
  - "chatbot-v2/src/app/graph/**"
  - "chatbot-v2/src/app/nodes/**"
  - "chatbot-v2/src/app/conditions/**"
  - "chatbot-v2/tests/**/graph/**"
  - "chatbot-v2/tests/**/conditions/**"
  - "chatbot-v2/tests/**/nodes/**"
---

# V2: bất biến của graph

Các điều dưới đây là "quick facts must not drift" trong `chatbot-v2/docs/README.md`, cùng các bài học prod ghi trong `docs/direction-shift.md`. Thay đổi làm sai một điều thì cần ADR mới và sự đồng ý của người dùng trước khi viết code.

## Cấu trúc và compile

1. Mỗi campaign có đúng một `BEGIN_CONTEXT`.
2. Graph compile một lần cho mỗi `(assistant_id, version)` và cache trong process. Không compile theo lượt, không giữ state hội thoại trong object đã cache.
3. `END_NODE` được tự sinh (`__synthetic_end_bot__`) nếu campaign thiếu, và chỉ tới được qua nối dây tường minh.
4. `COLLECT_INFO`, `ACTION`, `CONDITION`, `MULTI_CHANNEL_MESSAGE` có `default_next` rỗng thì tự điền về `BEGIN_CONTEXT` (ADR 009).
5. Node `KICK_OFF_CONTEXT` và `START_NODE` chỉ là metadata; kickoff trở thành điều kiện `CUSTOM_INTENT` gắn vào node assistant.

## Chống lặp trong một lượt

6. Visit guard tính theo lượt, giới hạn `max_node_visits_per_turn = 2`. Vào lại quá giới hạn thì chuyển về `BEGIN_CONTEXT`; chỉ rơi về `END` khi guard kích hoạt ngay trên `BEGIN_CONTEXT`.
7. Bộ lọc kickoff xét cả nhánh: bỏ kickoff khi tập node của nhánh (`kickoff_branch_nodes`) giao với `node_path` của lượt hiện tại.
8. `BEGIN_CONTEXT` bỏ qua `default_next` của chính nó nếu đích đã được thăm trong lượt.

## Biến và điều kiện

9. `CONDITION` kiểu compare không bao giờ bỏ qua: tra biến ở **cả** `context_variables` và `collected_variables`; giá trị rỗng vẫn đi qua toán tử và cho `False` tường minh.
10. Toán tử compare là Python thuần, không dùng `eval`. Toán tử lạ rơi về `EQUAL`.
11. Nội suy `{{var_code}}` chỉ ở điểm **đầu ra** (reply của BEGIN, reply của COLLECT, `MULTI_CHANNEL_MESSAGE`). Thứ tự gộp: `context_variables` làm nền, `validated_variables` ghi đè. Điểm đầu ra dùng `drop_missing=True` để không lộ `{{key}}` ra người dùng. Không nội suy vào prompt LLM.
12. `contextualized_query` là biến cục bộ, không đưa vào `AgentState`.

## Side-effect

13. `ACTION` chỉ thêm `node_id` vào `execute_node_ids`. Không đẩy Kafka, không gọi HTTP, không chờ BE (ADR 002).

## Subgraph COLLECT

14. Bốn lớp, mỗi lớp một trách nhiệm: `intent_predict` → `entity_execute` → `collection_state_router` → `respond`.
15. `bot_intent` tồn tại qua các lượt nhờ checkpointer riêng, `thread_id = "collect:{conversation_id}:{node_id}"`, và phải ghim `checkpoint_ns=""`, `checkpoint_id=None` khi invoke subgraph. Không đưa `bot_intent` vào dict khởi tạo mỗi lượt.
16. `bot_intent` được suy **tất định** từ `response_route` (`_ROUTE_TO_INTENT`); nhãn do LLM trả về bị bỏ qua.
17. Thoát ở trạng thái `finished` hoặc `cancelled` thì đặt lại `bot_intent` về `unclear`; `qa_answer` đặt lại mỗi lượt; `collected_variables` được giữ khi hủy.
18. Giá trị mơ hồ: lớp extract điền `options` (đủ nguyên văn từng lựa chọn), code tự nối danh sách vào reply; LLM không liệt kê lại.
19. Lượt có `user_intent = asking` không trích biến.

## Prompt trả lời

20. Thứ tự lớp: `instructions` của campaign → ngữ cảnh truy xuất → `PLATFORM_SYSTEM_PROMPT` (luôn ở cuối, campaign không ghi đè được).

## Trước khi kết thúc một thay đổi ở vùng này

- Tự hỏi: thay đổi có thể tạo vòng lặp trong một lượt, hoặc khiến lượt kết thúc mà không có reply không? Đây là hai dạng lỗi prod lặp lại nhiều nhất.
- Chạy `uv run pytest tests/unit/graph tests/unit/conditions tests/unit/nodes tests/integration/graph -q`.
- Gọi agent `v2-graph-reviewer` cho diff không tầm thường.
