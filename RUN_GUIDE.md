# Hướng dẫn chạy GEPA-MERGE + IFBench bằng Gemini API

## 1. Chuẩn bị môi trường WSL Ubuntu

Đứng tại thư mục gốc repo `GEPA-MERGE_OPTIMAPROMPT`:

```bash
source .venv/bin/activate
python --version
```

Yêu cầu Python 3.11 và artifact chính thức đã được clone tại `gepa-artifact/`. Nếu chưa có, chạy:

```bash
bash scripts/setup.sh
```

Cài LiteLLM trong đúng virtual environment:

```bash
python -m pip install litellm
```

## 2. Cấu hình Gemini API

Trong terminal, đặt key dưới dạng biến môi trường (không đưa key vào file code, GitHub hoặc tin nhắn):

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Bạn đã kiểm tra thành công Gemini qua DSPy với model `gemini/gemini-3.5-flash-lite`. Runner dùng model đó mặc định. Không cần `OPENAI_API_KEY` hoặc `WANDB_API_KEY` vì runner tắt W&B.

## 3. Chạy pilot GEPA-MERGE

Từ thư mục gốc repo:

```bash
python scripts/run_ifbench_gepa_merge_gemini.py
```

Mặc định:
- IFBench, chương trình hai giai đoạn `IFBenchCoT2StageProgram`;
- model `gemini/gemini-3.5-flash-lite`;
- train 12 mẫu, validation 12 mẫu, test 12 mẫu;
- `num_iters=10`;
- `use_merge=True`, tối đa 5 lần thử merge;
- 1 thread để hạn chế gọi API đồng thời.

Có thể thay đổi quy mô:

```bash
python scripts/run_ifbench_gepa_merge_gemini.py --train-size 12 --val-size 12 --test-size 12 --iters 10
```

Validation cần tối thiểu 5 mẫu vì code GEPA-MERGE chọn tối đa 5 mẫu để đánh giá chương trình đã merge. Train cần ít nhất 3 mẫu vì mỗi bước GEPA lấy 3 ví dụ.

## 4. Kết quả nằm ở đâu?

Mỗi lần chạy tạo thư mục riêng dưới `results/`, gồm:
- `config.json`: cấu hình thực nghiệm;
- `run_log.log`: log thuật toán;
- `run_log_stderr.log`: lỗi;
- `metric_logs/`: metric log;
- `optimized_program/`: chương trình tốt nhất được lưu;
- `summary.json`: điểm test và usage nếu API trả về.

## 5. Phạm vi và giới hạn phải ghi rõ

Đây là **pilot nhỏ để kiểm tra thuật toán GEPA-MERGE chính thức hoạt động trên IFBench với Gemini**, không phải tái lập đầy đủ thí nghiệm trong bài báo. Runner import trực tiếp `GEPA`, IFBench program, feedback map và metric từ `gepa-ai/gepa-artifact`; không sửa thuật toán gốc.

Khác biệt có chủ đích so với experiment orchestration gốc:
- Không chạy Baseline và MIPROv2-Heavy trước.
- Không dùng cache do MIPROv2-Heavy tạo ra.
- Không dùng ngân sách metric-call 3593 của cấu hình gốc.
- Dùng giới hạn `num_iters` và các tập con nhỏ để giảm thời gian/chi phí.
- W&B bị tắt.

Do đó, không trình bày kết quả pilot này như kết quả benchmark đầy đủ hoặc so sánh trực tiếp với số liệu trong paper. Ngoài ra, bật merge không đảm bảo trong 10 vòng chắc chắn sẽ có một phép merge thành công; cần kiểm tra `run_log.log` để xác nhận merge có thực sự được gọi hay không.

## 6. Nếu gặp lỗi

Gửi lại toàn bộ traceback (che API key). Không gửi giá trị `GEMINI_API_KEY`. Nếu lỗi liên quan model, thử kiểm tra lại model ID và quota trong Google AI Studio trước khi đổi code.
