# Group Report: Lab 3 - Production-Grade Agentic System

- **Team Name**: [Điền tên nhóm]
- **Team Members**: [Thành viên 1, Thành viên 2, ...]
- **Submission Date**: 2026-06-01
- **Final Group Score Estimate**: 52/60

---

## 1. Executive Summary

Mục tiêu của Lab 3 là chứng minh sự khác biệt giữa một chatbot trả lời trực tiếp và một ReAct Agent có khả năng dùng công cụ. Nhóm đã triển khai agent cho bài toán tìm rental và tính chi phí lưu trú, trong đó agent có thể gọi tool, nhận observation, ghi telemetry và tạo final answer dựa trên dữ liệu thật.

- **Lab Objective**: Xây dựng ReAct Agent có thể xử lý tác vụ đặt chỗ nhiều bước bằng hai công cụ `search_rentals` và `calculate_stay_cost`.
- **Primary Provider**: Gemini `gemini-2.5-flash`.
- **Key Outcome**: Chatbot baseline trả lời chung chung và không dùng được dữ liệu nội bộ; ReAct Agent gọi đúng tool, trả về kết quả từ mock database, và có trace rõ ràng để đánh giá.
- **Representative Result**: Với câu hỏi `Find rentals in Ha Noi under 150 with rating 4.5`, agent hoàn thành trong 2 bước, tổng latency `4684 ms`, và trả về 12 rental phù hợp.

---

## 2. Group Contributions & Score Alignment

### 2.1 Group Deliverables

- **Chatbot Baseline**: Nhóm chạy baseline chatbot để quan sát giới hạn của LLM trả lời trực tiếp. Chatbot có thể giải thích và tư vấn chung, nhưng không truy vấn được dữ liệu rental trong project.
- **Agent v1 (Working)**: Nhóm triển khai ReAct loop với format `Action: tool_name(arg_name=value, ...)`, parser action, execution tool và final answer detection.
- **Agent v2 (Improved)**: Nhóm cải thiện prompt và loop control để giảm lỗi model tự bịa observation, gọi tool sai format hoặc không dừng.
- **Tool Design Evolution**: Tool schema được mô tả rõ tên, mục đích, tham số và function tương ứng. Hai tool chính là `search_rentals` và `calculate_stay_cost`.
- **Trace Quality**: Báo cáo có cả failure trace của chatbot baseline và success trace của ReAct Agent.
- **Evaluation & Analysis**: Nhóm so sánh theo latency, loop count, tool usage, groundedness và khả năng debug.
- **Code Quality**: Cấu trúc tách biệt provider, agent, tool và telemetry, giúp dễ mở rộng và dễ phân tích lỗi.

### 2.2 Group Scoring Checklist

- [x] Chatbot baseline implemented
- [x] Agent v1 uses at least 2 tools
- [x] Agent v2 improves on v1 failure modes
- [x] Tools are documented clearly with input/output expectations
- [x] Trace examples include both successful and failed cases
- [x] Comparative evaluation table included
- [x] Code modularity and logging / telemetry present
- [x] Flowchart included

### 2.3 Estimated Score Alignment

| Category | Evidence | Estimated Points |
| :--- | :--- | :--- |
| Chatbot Baseline | Baseline prompt and response documented | 2/2 |
| Agent v1 (Working) | ReAct loop, parser, tool execution | 7/7 |
| Agent v2 (Improved) | Prompt constraints, error handling, max steps | 6/7 |
| Tool Design Evolution | Two clear tool schemas | 4/4 |
| Trace Quality | Failure and success traces included | 8/9 |
| Evaluation & Analysis | Latency, loop count, behavior comparison | 7/7 |
| Flowchart & Insight | Mermaid flowchart and group learning points | 5/5 |
| Code Quality | Modular provider-agent-tool-telemetry design | 4/4 |
| Bonus: Extra Monitoring | Structured logs, latency, cost estimate | +3 |
| Bonus: Failure Handling | Parser, hallucination, timeout categories | +3 |
| **Total Estimate** | Base + selected bonus | **52/60** |

---

## 3. System Architecture & Tooling

### 3.1 ReAct Loop Implementation

- **Thought**: Model xác định bước tiếp theo: cần tìm rental, tính chi phí, hoặc trả lời cuối cùng.
- **Action**: Model sinh action theo format cố định, ví dụ `search_rentals(city='Ha Noi', max_price=150, min_rating=4.5)`.
- **Observation**: Ứng dụng thực thi tool và thêm kết quả vào prompt để model dùng ở bước sau.
- **Final Answer**: Khi đã có đủ dữ liệu, model trả về `Final Answer`.
- **Loop Control**: Agent dùng `max_steps` để tránh vòng lặp vô hạn và ghi `TIMEOUT` nếu vượt giới hạn.
- **Error Handling**: Agent ghi lỗi parser, hallucinated tool và tool execution error để phục vụ failure analysis.

### 3.2 Flowchart

```mermaid
flowchart TD
    A[User Question] --> B[Build ReAct Prompt]
    B --> C[LLM Generates Response]
    C --> D{Contains Final Answer?}
    D -- Yes --> E[Return Final Answer]
    D -- No --> F{Contains Valid Action?}
    F -- No --> G[Log Parser Error]
    G --> H[Append Error Observation]
    H --> C
    F -- Yes --> I[Parse Tool Name and Arguments]
    I --> J{Tool Exists?}
    J -- No --> K[Log Hallucination Error]
    K --> H
    J -- Yes --> L[Execute Tool Function]
    L --> M[Log Tool Call and Result]
    M --> N[Append Observation]
    N --> O{Max Steps Reached?}
    O -- No --> C
    O -- Yes --> P[Log Timeout and Return Limitation]
```

### 3.3 Tool Inventory

| Tool Name | Description | Input Format | Output | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `search_rentals` | Tìm rental theo thành phố, giá tối đa và rating tối thiểu. | `city`, `max_price`, `min_rating` | Danh sách rental phù hợp hoặc thông báo không tìm thấy | Tool chính cho bước search |
| `calculate_stay_cost` | Tính tổng chi phí lưu trú gồm giá theo đêm, số đêm, cleaning fee và tax. | `price_per_night`, `nights`, `cleaning_fee`, `tax_rate` | Chuỗi tổng chi phí | Tool chính cho bài toán nhiều bước |

### 3.4 LLM Providers & Prompt Versions

- **Primary Provider**: Gemini `gemini-2.5-flash`.
- **Provider Interface**: `LLMProvider` giúp thay provider mà không đổi logic agent.
- **Prompt Versions**:
  - `v1`: Prompt ReAct cơ bản, có thể thiếu ràng buộc khiến model trả lời tự do hoặc tự viết observation.
  - `v2`: Prompt chặt hơn, yêu cầu chỉ dùng tool được liệt kê, action dùng named arguments, và final answer phải grounded vào observation.

---

## 4. Telemetry & Performance Metrics

Nhóm dùng structured logs để đo hiệu năng và phục vụ phân tích lỗi. Các event được ghi theo JSON nên có thể parse tự động để tính reliability.

- **Provider**: Gemini
- **Model**: `gemini-2.5-flash`
- **Successful Agent Query**: `Find rentals in Ha Noi under 150 with rating 4.5`
- **Step 1 Latency**: `1837 ms`
- **Step 2 Latency**: `2844 ms`
- **Total Agent Latency**: `4684 ms`
- **Loop Count**: `2`
- **Matched Rentals**: `12`
- **Baseline Chatbot Latency Example**: `13545 ms`
- **Token Usage**: Provider trả về `None` trong example trace, nên cost estimate hiện tại bằng `0.0`.
- **Telemetry Events Captured**: `AGENT_START`, `LLM_METRIC`, `AGENT_STEP`, `TOOL_CALL`, `TOOL_RESULT`, `AGENT_END`.

### 4.1 Evaluation.md Metric Coverage

| Evaluation Metric | Evidence Collected | Interpretation |
| :--- | :--- | :--- |
| Token Efficiency | `LLM_METRIC` ghi `prompt_tokens`, `completion_tokens`, `total_tokens`; Gemini trace hiện trả về `None` nên hệ thống normalize thành `0` cho cost estimate | Cần provider/token adapter tốt hơn để tính chính xác chi phí, nhưng logging field đã sẵn sàng |
| Prompt vs Completion | Chatbot baseline tạo câu trả lời dài, nhiều đoạn tư vấn ngoài yêu cầu; agent step 1 chỉ sinh một action ngắn | ReAct prompt giảm chatter trước tool call trong trace đại diện |
| Cost Analysis | `cost_estimate` được log trong `LLM_METRIC` | Hiện cost bằng `0.0` do token usage không được provider trả về trong trace |
| Latency | Chatbot baseline `13545 ms`; agent total `4684 ms`; step latency `1837 ms` và `2844 ms` | Agent nhanh hơn trong case đại diện, dù production target 200ms-2s vẫn chưa đạt |
| Loop Count | `AGENT_END` ghi `steps=2` | Agent cần 1 bước tool call và 1 bước final answer |
| Termination Quality | `AGENT_END` ghi `status='final_answer'` | Agent dừng đúng, không rơi vào endless loop |
| Failure Codes | Thiết kế log hỗ trợ `PARSER_ERROR`, `HALLUCINATION_ERROR`, `TIMEOUT`, `TOOL_ARGUMENT_ERROR` | Đủ cơ sở để phân tích lỗi theo yêu cầu Evaluation.md |

### 4.2 Aggregate Reliability Plan

Theo `EVALUATION.md`, nhóm có thể parse các file trong thư mục `logs/` để tính reliability của Agent v1 và Agent v2. Công thức đề xuất:

```text
success_rate = successful_final_answers / total_requests
parser_error_rate = parser_errors / total_requests
hallucination_rate = hallucination_errors / total_requests
timeout_rate = timeouts / total_requests
avg_loop_count = total_steps / total_requests
avg_latency_ms = total_latency_ms / total_requests
```

Với trace đại diện hiện tại:

```text
total_requests = 1
successful_final_answers = 1
parser_errors = 0
hallucination_errors = 0
timeouts = 0
success_rate = 100%
avg_loop_count = 2
avg_latency_ms = 4684
```

### 4.3 Monitoring Enhancements

- **Extra Monitoring**: Log latency mỗi lần gọi LLM, usage/cost estimate, tổng thời gian agent và số bước.
- **Tool Observability**: Log tên tool, arguments và output tool để biết model đã gọi đúng công cụ chưa.
- **Failure Categories**: Hệ thống có thể phân biệt parser error, hallucination error và timeout.

---

## 5. Root Cause Analysis & Failure Traces

### 5.1 Failure Case Study: Baseline Chatbot Không Dùng Được Tool

- **Input**:

```text
Find rentals in Berlin under 150 with rating 4.5
```

- **Observed Behavior**: Chatbot không trả về rental từ mock database. Nó hỏi lại short-term hay long-term rental, sau đó gợi ý Booking.com, Airbnb, Google Hotels, Expedia, Kayak và Trivago.
- **Log Evidence**:

```text
Usage:
{'prompt_tokens': None, 'completion_tokens': None, 'total_tokens': None}
Latency: 13545 ms
```

- **Root Cause**: Baseline chatbot không có `Action`, không có tool call, không có `Observation`. Model trả lời bằng kiến thức chung thay vì dữ liệu của lab.
- **Fix Applied**: Chuyển sang ReAct Agent, bắt model gọi `search_rentals`, đưa tool result vào prompt, rồi mới tạo final answer.

### 5.2 Successful Trace: Agent Tìm Rental ở Ha Noi

- **Input**:

```text
Find rentals in Ha Noi under 150 with rating 4.5
```

- **Agent Action Sequence**:

```text
AGENT_START
AGENT_STEP 1: Action: search_rentals(city='Ha Noi', max_price=150, min_rating=4.5)
TOOL_CALL: search_rentals
TOOL_RESULT: 12 rentals matched
AGENT_STEP 2: Final Answer
AGENT_END: steps=2, status='final_answer', total_latency_ms=4684
```

- **Outcome**: Agent trả về danh sách rental phù hợp, gồm các option như `French Quarter Heritage Hotel`, `West Lake Panorama Suites`, `Ba Dinh Executive Rooms`, `Hanoi Opera House Loft`, và `West Lake Quiet Villa`.
- **Why This Worked**: Agent không tự đoán dữ liệu. Nó dùng tool để lấy danh sách thật, sau đó tổng hợp kết quả từ observation.

---

## 6. Evaluation: Chatbot vs Agent

| Scenario | Chatbot Result | Agent Result | Winner | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Tìm rental theo điều kiện | Trả lời chung chung, gợi ý website ngoài | Gọi `search_rentals` và trả về rental thật | Agent | Agent grounded vào dataset |
| Multi-step reasoning | Dễ tự suy luận hoặc bỏ qua dữ liệu | Có thể search trước, rồi dùng `calculate_stay_cost` | Agent | ReAct phù hợp tác vụ nhiều bước |
| Latency example | `13545 ms` | `4684 ms` | Agent | Agent ngắn hơn trong trace đại diện |
| Observability | Chỉ có output cuối và latency | Có log từng step, tool call, tool result | Agent | Dễ debug và tính reliability |
| Câu hỏi mở không cần tool | Trả lời nhanh và tự nhiên | Có overhead prompt/tool loop | Chatbot | Chatbot đơn giản hơn khi không cần dữ liệu |
| Failure recovery | Khó biết lỗi ở đâu | Có parser/hallucination/timeout logs | Agent | Agent phù hợp production prototype hơn |

### 6.1 Group Insights

- Chatbot mạnh ở hội thoại mở, nhưng yếu khi cần dữ liệu có cấu trúc.
- ReAct Agent tốt hơn khi bài toán có state, tool, dữ liệu thật và nhiều bước.
- Tool description càng rõ thì action càng ổn định.
- Telemetry là phần bắt buộc nếu muốn cải thiện agent theo hướng kỹ thuật, vì nhóm có thể nhìn thấy lỗi cụ thể thay vì chỉ đọc final answer.

---

## 7. Bonus & Advanced Work

- **Extra Monitoring** (+3): Ghi `LLM_METRIC`, latency, usage, cost estimate, total latency và loop count.
- **Failure Handling** (+3): Có phân loại parser error, hallucination error và timeout.
- **Ablation Experiments** (+2, đề xuất): So sánh prompt v1 và v2 để đo tỷ lệ lỗi action format.
- **Live Demo** (+5, nếu thực hiện): Chạy `run_agent.py` trước lớp với Gemini provider và câu hỏi rental.
- **Extra Tools** (+2, đề xuất): Có thể thêm tool `compare_rentals` hoặc `rank_by_value` để xếp hạng rental theo giá/rating.

---

## 8. Production Readiness & Future Improvements

- **Security**: Validate input trước khi gọi tool, giới hạn tool được phép gọi, kiểm soát dữ liệu nhạy cảm trong logs.
- **Reliability**: Thêm retry policy cho lỗi provider, circuit breaker cho tool chậm, và max step threshold theo từng loại task.
- **Scalability**: Chuyển mock database thành database/API thật, thêm RAG layer, và hỗ trợ async tool execution.
- **Observability**: Tạo dashboard từ JSON logs để theo dõi success rate, latency, token usage, cost, parser error rate và timeout rate.
- **Evaluation**: Xây bộ test cố định gồm case thành công, case không tìm thấy kết quả, case sai city, case tính tổng chi phí, và case model gọi sai format.
- **Agent v3 Direction**: Thêm supervisor hoặc validator để kiểm tra final answer có thật sự dựa trên observation hay không.

---

## 9. Conclusion

Lab này cho thấy điểm khác biệt cốt lõi giữa chatbot và agent: chatbot sinh câu trả lời, còn ReAct Agent điều phối quá trình giải quyết vấn đề. Khi có tool, observation và telemetry, hệ thống không chỉ trả lời tốt hơn mà còn có thể được debug, đo lường và cải tiến theo hướng production.

---

> [!NOTE]
> Trước khi nộp, đổi tên file này thành `GROUP_REPORT_[TEAM_NAME].md` và điền đầy đủ tên nhóm, thành viên nhóm.
