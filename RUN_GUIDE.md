# Hướng dẫn chạy GEPA-MERGE + IFBench bằng Gemini API

## 1. Môi trường

Từ thư mục gốc repo trong WSL Ubuntu:

```bash
source .venv/bin/activate
python --version
```

Yêu cầu Python 3.11 và artifact chính thức tại `gepa-artifact/`. Nếu chưa có:
```bash
bash scripts/setup.sh
python -m pip install litellm
```

## 2. Lưu Gemini API key an toàn

Khuyến nghị lưu biến môi trường trong file `~/.bashrc` của user Ubuntu/WSL, KHÔNG lưu trong repo, file Python, `.env` chưa được ignore, hoặc GitHub.

Mở file:
```bash
nano ~/.bashrc
```

Thêm dòng sau ở cuối file, thay phần placeholder bằng key thật:
```bash
export GEMINI_API_KEY="YOUR_REAL_GEMINI_API_KEY"
```

Lưu nano: Ctrl+O, Enter, Ctrl+X. Nạp lại:
```bash
source ~/.bashrc
```

Kiểm tra chỉ xem key đã được nạp hay chưa (không in key ra màn hình):
```bash
if [ -n "$GEMINI_API_KEY" ]; then echo "GEMINI_API_KEY is set"; else echo "GEMINI_API_KEY is missing"; fi
```

Nếu key từng bị commit hoặc gửi công khai, hãy thu hồi key đó trên Google AI Studio và tạo key mới. Không gửi key cho ChatGPT.

## 3. Cập nhật code và chạy pilot

```bash
git fetch origin
git checkout gemini-gepa-merge-runner
git pull origin gemini-gepa-merge-runner
source .venv/bin/activate
python scripts/run_ifbench_gepa_merge_gemini.py
```

Runner mặc định dùng:
- IFBench, chương trình hai giai đoạn `IFBenchCoT2StageProgram`;
- model `gemini/gemini-3.5-flash-lite`;
- 12 train, 12 validation, 12 test;
- GEPA-MERGE bật, tối đa 5 lần thử merge;
- hard cap 300 metric calls để tránh vòng lặp kéo dài khi prediction lỗi;
- JSONAdapter để tránh lỗi parse delimiter đã gặp với ChatAdapter;
- 1 thread, W&B tắt.

Có thể giảm ngân sách khi kiểm tra:
```bash
python scripts/run_ifbench_gepa_merge_gemini.py --max-metric-calls 60
```

## 4. Kết quả

Mỗi lần chạy tạo thư mục riêng dưới `results/`, gồm `config.json`, `run_log.log`, `run_log_stderr.log`, `metric_logs/`, `optimized_program/` và `summary.json` nếu chạy đến bước đánh giá test.

## 5. Phạm vi

Đây là pilot nhỏ dùng trực tiếp GEPA, IFBench program, feedback map và metric từ `gepa-ai/gepa-artifact`; không phải tái lập đầy đủ thí nghiệm trong paper. Không chạy Baseline/MIPROv2-Heavy, không dùng cache MIPROv2 và không dùng cấu hình metric-call budget gốc. Không so sánh trực tiếp điểm pilot với kết quả paper.
