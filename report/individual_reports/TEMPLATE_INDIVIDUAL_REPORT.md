# Individual Report: Lab 3 - Chatbot vs ReAct Agent

- **Student Name**: [Điền tên của bạn]
- **Student ID**: [Điền mã sinh viên]
- **Date**: 2026-06-01
- **Group Name**: [Điền tên nhóm]

---

## I. Technical Contribution (15 Points)

Trong phần cá nhân của Lab 3, đóng góp chính của tôi là chuyển hệ thống từ một chatbot trả lời trực tiếp sang một ReAct Agent có khả năng gọi công cụ, quan sát kết quả thật, ghi telemetry và dừng bằng `Final Answer`.

### Files / Modules Contributed

- `src/agent/agent.py`: triển khai vòng lặp ReAct `Thought -> Action -> Observation -> Final Answer`.
- `src/tools/server_log.py`: sử dụng và kiểm thử hai tool chính:
  - `search_rentals(city, max_price, min_rating)`: tìm danh sách chỗ thuê theo thành phố, giá tối đa và rating tối thiểu.
  - `calculate_stay_cost(price_per_night, nights, cleaning_fee, tax_rate)`: tính tổng chi phí lưu trú.
- `src/telemetry/logger.py`: tận dụng structured log JSON để theo dõi hành vi agent.
- `src/telemetry/metrics.py`: ghi nhận latency, token usage và cost estimate ở từng lần gọi LLM.
- `run_agent.py`: chạy thử agent với provider Gemini và câu hỏi đánh giá thực tế.

### Features Implemented

- Thiết kế system prompt cho agent theo chuẩn ReAct:
  - yêu cầu model chỉ dùng tool được cung cấp;
  - bắt buộc format `Action: tool_name(arg_name=value, ...)`;
  - yêu cầu không tự bịa `Observation`;
  - chỉ trả lời cuối cùng khi đã có đủ dữ liệu từ tool.
- Xây dựng logic parse action để tách `tool_name` và arguments từ output của LLM.
- Thực thi tool động thông qua field `function` trong tool schema.
- Ghi log cho các event quan trọng:
  - `AGENT_START`
  - `LLM_METRIC`
  - `AGENT_STEP`
  - `TOOL_CALL`
  - `TOOL_RESULT`
  - `AGENT_END`
- Thêm cơ chế dừng bằng `max_steps` để tránh vòng lặp vô hạn.
- Phân loại lỗi phục vụ phân tích:
  - parser error khi model không xuất đúng format action;
  - hallucination error khi model gọi tool không tồn tại;
  - timeout khi agent vượt quá số bước cho phép.

### Code Quality & Testing

- Code được chia theo trách nhiệm rõ ràng:
  - provider xử lý LLM;
  - agent xử lý reasoning loop;
  - tool xử lý dữ liệu nghiệp vụ;
  - telemetry xử lý quan sát và đánh giá.
- Agent không hard-code riêng từng tool, mà lấy hàm từ tool schema nên có thể mở rộng thêm tool mới.
- Các bước agent đều có log JSON để phục vụ debugging và so sánh định lượng.
- Kiểm thử thủ công bằng câu hỏi:

```text
Find rentals in Ha Noi under 150 with rating 4.5
```

Kết quả agent gọi đúng `search_rentals`, trả về danh sách chỗ thuê phù hợp và kết thúc sau 2 bước.

### Evidence of Successful Trace

```text
AGENT_START: input = "Find rentals in Ha Noi under 150 with rating 4.5"
AGENT_STEP 1: Action: search_rentals(city='Ha Noi', max_price=150, min_rating=4.5)
TOOL_CALL: search_rentals với city='Ha Noi', max_price=150, min_rating=4.5
TOOL_RESULT: trả về 12 rental phù hợp
AGENT_STEP 2: Final Answer
AGENT_END: steps=2, status='final_answer', total_latency_ms=4684
```

### Evaluation Metrics Covered

Tôi cũng đảm bảo phần triển khai hỗ trợ các tiêu chí trong `EVALUATION.md`:

| Metric | Cách đo trong project | Kết quả quan sát |
| :--- | :--- | :--- |
| Token Efficiency | `LLM_METRIC` ghi `prompt_tokens`, `completion_tokens`, `total_tokens` | Gemini trace trả về `None`, nên cần cải thiện adapter token usage |
| Cost Analysis | `cost_estimate` trong `src/telemetry/metrics.py` | Hiện bằng `0.0` vì token usage chưa có dữ liệu thật |
| Latency | `latency_ms` từng LLM call và `total_latency_ms` của agent | Agent `4684 ms`, chatbot baseline `13545 ms` |
| Loop Count | `AGENT_END` ghi số `steps` | Agent hoàn thành sau 2 bước |
| Termination Quality | `AGENT_END.status` | `final_answer`, không bị endless loop |
| Failure Analysis | Log error code cho parser, hallucination, timeout | Sẵn sàng để phân tích lỗi Agent v1 vs v2 |

---

## II. Debugging Case Study (10 Points)

### Failure Description

Lỗi quan sát được ở baseline chatbot là chatbot không có quyền truy cập tool hoặc database nội bộ. Khi nhập:

```text
Find rentals in Berlin under 150 with rating 4.5
```

chatbot không trả về danh sách rental thật từ dataset của lab. Thay vào đó, nó trả lời rất dài, hỏi lại người dùng về short-term hoặc long-term rental, rồi gợi ý các nền tảng như Booking.com, Airbnb, Google Hotels, Expedia, Kayak và Trivago.

### Example Trace

```text
Chatbot response:
Okay, I need to make an important clarification first:
Are you looking for short-term accommodation (per night) or a long-term rental (per month)?
...
Where to Search:
1. Booking.com
2. Airbnb
3. Google Hotels
4. Expedia / Hotels.com / Kayak / Trivago

Usage:
{'prompt_tokens': None, 'completion_tokens': None, 'total_tokens': None}
Latency: 13545 ms
```

### Root Cause

Nguyên nhân chính là baseline chatbot chỉ sinh văn bản dựa trên kiến thức ngôn ngữ của model. Nó không có bước `Action` để truy vấn `search_rentals`, không có `Observation` từ dữ liệu thật, và cũng không có log tool call để kiểm chứng. Vì vậy câu trả lời có ba hạn chế:

- không grounded vào mock database của bài lab;
- không lọc chính xác theo điều kiện `city`, `max_price`, `min_rating`;
- latency cao hơn và output dài hơn cần thiết.

### Fix / Improvement

Tôi khắc phục bằng cách dùng ReAct Agent:

- prompt yêu cầu model sinh `Action` thay vì trả lời ngay;
- parser đọc action `search_rentals(city='Ha Noi', max_price=150, min_rating=4.5)`;
- agent gọi tool thật từ `server_log.py`;
- kết quả tool được thêm lại vào prompt dưới dạng `Observation`;
- model chỉ được trả lời cuối cùng sau khi có observation.

### Result

Với câu hỏi:

```text
Find rentals in Ha Noi under 150 with rating 4.5
```

agent tạo trace rõ ràng:

```text
Step 1 latency: 1837 ms
Action: search_rentals(city='Ha Noi', max_price=150, min_rating=4.5)
Tool result: 12 rentals matched
Step 2 latency: 2844 ms
Final Answer: danh sách rental phù hợp
Total latency: 4684 ms
Loop count: 2
```

So với chatbot baseline, agent trả lời ngắn hơn, có bằng chứng dữ liệu rõ hơn, và có telemetry để phân tích lỗi. Điểm cải thiện quan trọng nhất không chỉ là câu trả lời đúng hơn, mà là quá trình suy luận trở nên kiểm chứng được.

### Aggregate Reliability Calculation

Theo yêu cầu trong `EVALUATION.md`, có thể dùng log JSON trong thư mục `logs/` để tính reliability:

```text
success_rate = successful_final_answers / total_requests
parser_error_rate = parser_errors / total_requests
hallucination_rate = hallucination_errors / total_requests
timeout_rate = timeouts / total_requests
avg_loop_count = total_steps / total_requests
avg_latency_ms = total_latency_ms / total_requests
```

Với trace agent hiện tại:

```text
successful_final_answers = 1
parser_errors = 0
hallucination_errors = 0
timeouts = 0
success_rate = 100%
avg_loop_count = 2
avg_latency_ms = 4684
```

---

## III. Personal Insights: Chatbot vs ReAct (10 Points)

### 1. Reasoning

Chatbot thường cố gắng trả lời trực tiếp từ kiến thức tổng quát. Điều này phù hợp với câu hỏi mở, nhưng yếu khi bài toán yêu cầu dữ liệu cụ thể hoặc nhiều bước. Trong ví dụ Berlin, chatbot suy luận theo hướng tư vấn du lịch chung, nhưng không thực sự lọc rental từ dataset.

ReAct Agent tách quá trình trả lời thành nhiều bước rõ ràng. `Thought` giúp model xác định cần làm gì tiếp theo, `Action` buộc model gọi đúng tool, và `Observation` đưa dữ liệu thật quay lại ngữ cảnh. Nhờ vậy agent không cần đoán danh sách rental mà có thể truy vấn tool.

### 2. Reliability

Agent vượt trội hơn chatbot trong các tác vụ:

- lọc dữ liệu theo điều kiện cụ thể;
- tính toán chi phí bằng tool thay vì tự cộng nhẩm;
- trả lời các bài toán nhiều bước như tìm phòng rồi tính tổng tiền;
- tạo log để biết lỗi xảy ra ở bước nào.

Tuy nhiên chatbot vẫn có lợi thế ở các câu hỏi đơn giản, không cần tool, ví dụ giải thích khái niệm hoặc viết đoạn văn. Với các tác vụ này, ReAct có thể chậm hơn vì phải thêm prompt format, parsing và loop control.

### 3. Observability

Điểm khác biệt lớn nhất là agent có thể quan sát được. Với chatbot, tôi chỉ thấy input, output và latency tổng. Với ReAct Agent, tôi thấy từng event:

- model sinh action gì;
- tool nào được gọi;
- arguments truyền vào tool;
- tool trả về kết quả gì;
- agent cần bao nhiêu bước để hoàn thành;
- lỗi thuộc parser, hallucination hay timeout.

Điều này giúp việc debug dựa trên bằng chứng thay vì đoán prompt.

### 4. Tooling Impact

Tool description ảnh hưởng trực tiếp đến chất lượng agent. Nếu mô tả tool mơ hồ, model có thể gọi sai tool hoặc thiếu argument. Nếu format action không chặt, parser dễ lỗi. Vì vậy tool schema cần ghi rõ:

- tên tool;
- mục đích tool;
- các tham số bắt buộc;
- kiểu dữ liệu của từng tham số;
- khi nào nên dùng tool đó.

Trong lab này, `search_rentals` và `calculate_stay_cost` tạo ra ranh giới rõ giữa reasoning của LLM và thao tác nghiệp vụ. LLM quyết định cần gọi gì, còn tool đảm bảo dữ liệu và tính toán đáng tin cậy hơn.

### 5. Capability and Limitation Comparison

| Tiêu chí | Chatbot Baseline | ReAct Agent |
| :--- | :--- | :--- |
| Khả năng dùng dữ liệu thật | Không gọi được database/tool | Gọi được `search_rentals` |
| Độ chính xác khi lọc điều kiện | Dễ trả lời chung chung | Lọc theo city, price, rating |
| Multi-step reasoning | Dễ bỏ qua bước hoặc tự tính | Có loop `Action -> Observation` |
| Debugging | Chủ yếu nhìn output cuối | Có structured logs từng bước |
| Latency ví dụ | 13545 ms | 4684 ms |
| Hạn chế | Hallucination, trả lời dài | Phụ thuộc parser, tool schema, max_steps |

---

## IV. Future Improvements (5 Points)

### Production Scaling

- Thêm RAG layer để agent tìm rental từ dữ liệu thật thay vì mock database.
- Kết nối database hoặc API booking thực tế.
- Hỗ trợ nhiều tool hơn như kiểm tra availability, chính sách hủy phòng, bản đồ, khoảng cách tới trung tâm.
- Cho phép agent chọn chiến lược theo intent: tìm phòng, so sánh phòng, tính chi phí, hoặc giải thích lựa chọn.

### Safety / Guardrails

- Validate input trước khi gọi tool, ví dụ giá phải là số dương và rating nằm trong khoảng 0 đến 5.
- Giới hạn số lần gọi tool để tránh loop hoặc tốn chi phí API.
- Tạo allowlist tool để model không gọi function ngoài phạm vi.
- Chuẩn hóa city name để tránh lỗi do khác biệt như `Ha Noi`, `Hanoi`, `Hà Nội`.

### Observability / Metrics

- Tạo dashboard từ log JSON để hiển thị:
  - success rate;
  - average latency;
  - average loop count;
  - parser error rate;
  - hallucination error rate;
  - timeout rate;
  - cost estimate theo model/provider.
- Thêm trace id cho từng request để dễ theo dõi toàn bộ phiên agent.
- So sánh nhiều prompt version để làm ablation experiment.

### Next Step

Bước tiếp theo nên là xây dựng Agent v2 với parser chắc hơn, output format ổn định hơn và bộ test cố định gồm các case thành công, case không tìm thấy rental, case gọi sai city, và case tính tổng chi phí nhiều đêm. Khi đó nhóm có thể tính reliability score thay vì chỉ đánh giá thủ công từng ví dụ.

---

> [!NOTE]
> Trước khi nộp, đổi tên file này thành `REPORT_[YOUR_NAME].md` và điền đầy đủ tên, mã sinh viên, tên nhóm.
