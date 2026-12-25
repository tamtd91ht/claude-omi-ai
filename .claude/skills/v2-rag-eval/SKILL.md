---
name: v2-rag-eval
description: Chạy eval retrieval của chatbot-v2 (scripts/eval) và so kết quả với baseline trước khi quyết định một thay đổi RAG. Dùng khi đổi ngưỡng min_dense_score, reranker, fusion, chunking, sparse provider, graph search, hoặc khi người dùng nói "chạy eval", "đo lại RAG".
---

# /v2-rag-eval

Đối số tùy chọn: `vector` (mặc định), `graph`, `trap`, `sasin`; có thể kèm `--limit N` để chạy thử.

Mọi lệnh chạy trong `chatbot-v2/`. Cần `uv`; không có thì dừng và báo.

## Trước khi chạy: xác nhận với người dùng

Eval gọi OpenAI thật (embedding, judge, LLM) và kết nối Qdrant, FalkorDB, Mongo thật theo `.env`. Trước lần chạy đầu trong phiên, nói cho người dùng biết sẽ chạy loại nào, ước lượng quy mô (toàn bộ hay `--limit`), và hỏi họ đồng ý. Không đọc `.env` để kiểm tra; nếu thiếu cấu hình, script sẽ báo lỗi và bạn chuyển lỗi đó cho người dùng.

Dữ liệu eval Layer A nằm ở `tests/eval_data/layer_a/` (`CHATBOT.xlsx`, hai PDF), hoặc thư mục trong biến `DATA_DIR`.

## Các loại eval

**`vector`**: retrieval qua pipeline prod `run_retrieval`, nhiều cấu hình.
```bash
uv run python scripts/eval/run_eval.py                    # mọi cấu hình
uv run python scripts/eval/run_eval.py --config baseline  # một cấu hình, hoặc danh sách cách nhau dấu phẩy
uv run python scripts/eval/run_eval.py --limit 10         # chạy thử
uv run python scripts/eval/run_eval.py --no-judge         # tắt judge GPT, chỉ so chuỗi
```
Chỉ số theo nhóm câu hỏi: recall@k, containment@k, MRR, `avg_top1_score`, độ trễ p50/p95 từng bước.

**`graph`**: `graph_search` trên FalkorDB.
```bash
uv run python scripts/eval/run_graph_eval.py [--limit 10]
```
Hai chế độ: `question` (hành vi prod) và `answer_probe` (cận trên; chế độ này mà còn trượt thì thực thể chưa từng được trích vào graph).

**`trap`**: quét ngưỡng trên cosine dense thô cho nhóm câu bẫy.
```bash
uv run python scripts/eval/trap_threshold_analysis.py
```
Bắt buộc chạy khi định đổi `min_dense_score`.

**`sasin`**: kịch bản đặt lịch đầu-cuối trên một server đang chạy (33 ca). Đo chất lượng luồng COLLECT, không đo retrieval. Làm theo `scripts/eval/README.md`; cần server local ở cổng 8901 hoặc `--base-url` do người dùng cung cấp. Lỗi `ReadTimeout` hoặc lỗi đổi chỗ giữa các lần chạy là nhiễu của LLM: chạy lại riêng ca đó bằng `--only` trước khi kết luận hồi quy.

## Ingest dữ liệu eval (chỉ khi cần)

Chỉ cần khi collection eval chưa có, hoặc khi thay đổi đang đo ảnh hưởng tới ingest (chunking, sparse provider, trích graph). Việc này ghi vào Qdrant và FalkorDB ở phạm vi eval (`files-eval-rag-v1`, `EVAL_USER_ID`); xác nhận với người dùng trước.

```bash
uv run python scripts/eval/ingest_layer_a.py            # vector
uv run python scripts/eval/ingest_layer_a.py --graph    # vector + graph (đắt: LLM trích từng chunk)
uv run python scripts/eval/ingest_layer_a.py --vnseg    # BM25 tách từ tiếng Việt, collection riêng
```
Không chạy `--cleanup` hay `--graph-only` (xóa dữ liệu eval hiện có) nếu người dùng không yêu cầu.

## Quy trình so sánh

1. Chạy eval trên code **chưa** thay đổi nếu chưa có số nền cho đúng cấu hình và collection này. Baseline trong `docs/40-rag/eval-summary-20260604.md` chỉ so được khi cùng dữ liệu và cùng provider.
2. Áp thay đổi, ingest lại nếu thay đổi đụng tới ingest, rồi chạy lại đúng lệnh đó.
3. Kết quả ghi ở `scripts/eval/results/` (gitignore). Ghi lại tên hai file trước và sau.
4. Giao agent `rag-eval-analyst` đọc hai file và baseline trong docs, trả về bảng so sánh và kết luận. Đưa cho agent đường dẫn file và mô tả thay đổi; đừng đưa kết luận bạn mong đợi.

## Báo cáo

Chuyển lại cho người dùng: kết luận, bảng so sánh theo nhóm, các câu hỏi đổi từ đúng sang sai, thay đổi độ trễ p95, và những gì chưa đo được. Lần chạy lỗi giữa chừng thì báo là lỗi kèm thông báo lỗi; không báo số liệu từ lần chạy dở.

Nếu thay đổi được giữ: cập nhật `docs/direction-shift.md` với con số và ngày, cập nhật `docs/40-rag/open-decisions.md` nếu nó chốt một quyết định còn mở, và bảng ngưỡng trong `.claude/rules/v2-rag.md`.
