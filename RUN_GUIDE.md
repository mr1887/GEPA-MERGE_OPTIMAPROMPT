# Hướng dẫn chạy GEPA-MERGE + IFBench bằng Gemini API

## 1. Lần đầu sau khi clone repo

Mở Ubuntu/WSL, vào thư mục repo rồi chạy:

```bash
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/check_setup.sh
```

Setup sẽ tự clone mã nguồn chính thức `gepa-ai/gepa-artifact` vào `gepa-artifact/`, tạo môi trường Python 3.11 ở thư mục gốc và cài dependencies cần thiết, bao gồm LiteLLM. Không cần tự clone artifact hoặc cài LiteLLM riêng.

## 2. Gemini API key

Lưu key trong `~/.bashrc` của Ubuntu/WSL, không lưu trong repo:

```bash
nano ~/.bashrc
```

Thêm dòng (thay placeholder bằng key thật):

```bash
export GEMINI_API_KEY="YOUR_REAL_GEMINI_API_KEY"
```

Sau đó:

```bash
source ~/.bashrc
if [ -n "$GEMINI_API_KEY" ]; then echo "GEMINI_API_KEY is set"; else echo "GEMINI_API_KEY is missing"; fi
```

Không in hoặc gửi key lên chat/GitHub. Nếu key từng bị lộ, thu hồi và tạo key mới.

## 3. Chạy pilot

Chỉ cần chạy:

```bash
bash scripts/run_ifbench_gepa_merge_quick.sh
```

Cấu hình mặc định:
- IFBench với chương trình `IFBenchCoT2StageProgram` từ artifact chính thức;
- Gemini `gemini-3.5-flash-lite`;
- 3 train, 5 validation, 10 test;
- tối đa 20 metric calls và 2 merge invocations;
- 1 thread, JSONAdapter, giới hạn tốc độ request và retry lỗi tạm thời.

## 4. Kết quả ở đâu?

Mỗi lần chạy tạo thư mục riêng tại:

```text
results/
└── ifbench_gepa_merge_quick_YYYYMMDD_HHMMSS/
    ├── config.json
    ├── summary.json
    ├── run_log.log
    ├── run_log_stderr.log
    ├── metric_logs/
    └── optimized_program/
```

File console được lưu cạnh thư mục kết quả với hậu tố `.console.log`. Kết quả được lưu ở thư mục gốc repo, không nằm trong `gepa-artifact/`. Các kết quả và artifact upstream đều được git-ignore để tránh đẩy file lớn lên GitHub.

## 5. Phạm vi nghiên cứu

Đây là bounded pilot dùng trực tiếp GEPA, IFBench program, feedback map và metric từ artifact chính thức. Nó **chưa** tái lập đầy đủ pipeline Baseline → MIPROv2-Heavy → GEPA-MERGE, chưa dùng cache MIPROv2 và không nên so sánh trực tiếp điểm pilot với kết quả paper.
