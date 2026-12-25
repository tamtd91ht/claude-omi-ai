---
paths:
  - "chatbot-v2/src/app/rag/**"
  - "chatbot-v2/src/app/graph/tools/**"
  - "chatbot-v2/src/app/providers/**"
  - "chatbot-v2/scripts/eval/**"
  - "chatbot-v2/docs/40-rag/**"
---

# V2: RAG và retrieval

Pipeline: expand → dense → sparse (BM25) → fusion DBSF → rerank → fetch. Chi tiết ở `chatbot-v2/docs/40-rag/`.

## Điểm số

- **Điểm fused (DBSF) là tương đối trong từng truy vấn.** Một kết quả đơn lẻ luôn được chuẩn hóa thành 1.0. Không bao giờ dùng điểm fused làm ngưỡng liên quan tuyệt đối.
- Ngưỡng tuyệt đối chỉ đặt trên cosine dense thô (`FusedResult.dense_score`, `metadata["dense_score"]`) hoặc điểm rerank cross-encoder (`metadata["rerank_score"]`, sigmoid 0..1).
- `score_threshold` vẫn là bộ lọc theo điểm fused cho từng kết quả; đừng nhầm với cổng chặn.

## Các ngưỡng hiện hành

| Ngưỡng | Giá trị | Căn cứ |
|---|---|---|
| `FileSearchConfig.min_dense_score` | 0.42 | Eval 2026-06-04: bắt 75% câu bẫy ngoài tài liệu, từ chối nhầm 3.4% |
| `QARetrieveConfig.min_dense_score` | 0.35 | Phán đoán, chưa có eval; mục D1 trong `open-decisions.md` |
| `QA_TRUST_THRESHOLD` (rerank) | 0.75 | Điều kiện để Q&A trả thẳng không qua LLM |

Không đổi các số này theo cảm tính hay để một ca kiểm thử lẻ chạy qua. Đổi thì phải có số liệu trước và sau từ `/v2-rag-eval`, và cập nhật `direction-shift.md`.

## Cổng chặn dense

- Lọc theo từng kết quả: tài liệu có điểm dense dưới ngưỡng bị loại khỏi **cả** danh sách dense và sparse trước khi fusion. Không còn dense đủ mạnh thì dừng sớm (`step=dense_gate`), bỏ qua fusion và rerank.
- Giữ cả cổng sau rerank trong `run_file_search` và `run_qa_retrieval`.
- Bỏ qua dừng sớm cho fallback kiểu V1 (`dense_vector_name=""`).

## Sparse, reranker, chunking

- Đổi sparse provider (ví dụ sang `VNSegmentedBM25Provider`) làm đổi từ vựng: mọi collection phải ingest lại toàn bộ bằng cùng provider. Không đổi mặc định prod khi chưa có kế hoạch ingest lại.
- Reranker chọn qua `RAG_RERANKER` (`none|local|gpt`, mặc định `local`), model ONNX nạp sẵn trong `lifespan`. Không thêm phụ thuộc kéo theo `torch`.
- Chunk theo heading (`structured_chunking.py`): một mục FAQ là một chunk, `section_path` lưu ở Mongo `file_chunks` và payload Qdrant. Chunk cũ không có `chunk_index` đi qua nguyên vẹn; cải tiến chunking chỉ có tác dụng sau khi ingest lại.
- Vector, graph và Mongo `file_chunks` dùng chung một lần chunk trong `_ingest_task`. Không tách thành các lần chunk riêng.

## Tool

- `qa_retrieval` luôn chạy, kể cả khi resolver trả `need_rag=false`; file, web, graph thì bị chặn theo `need_rag`.
- Đường tắt trả thẳng do `ToolGate` quyết định (`graph/tools/fanout.py`). Thêm tool trả thẳng bằng một gate có `reply_direct=True`, không sửa `begin_context`.
- Tool lỗi trả `ToolResult` rỗng, không raise.
- Không thêm lời gọi LLM mới trên đường retrieval khi chưa đo độ trễ; tính năng dịch và validate theo ngôn ngữ cho FAQ đã bị gỡ vì lý do này.
- Bộ lọc quyền truy cập (`vector_store_ids`, `file_ids`, `qa_ids`, `user_id`) phải có ở mọi truy vấn mới.
