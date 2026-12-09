# Hướng dẫn chạy GEPA-MERGE + IFBench bằng Gemini API

## 1. Sau khi clone repo

Trong Ubuntu/WSL, vào thư mục repo:

```bash
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/check_setup.sh
```

Script setup tự clone artifact chính thức vào `gepa-artifact/`, tạo môi trường Python 3.11 ở root và cài các dependencies cần thiết, gồm LiteLLM. Bạn không cần tự tải GEPA hoặc IFBench.

## 2. Cấu hình Gemini API key

Key được lưu trong môi trường Ubuntu/WSL, không lưu trong repo:

```bash
nano ~/.bashrc
```

Thêm:

```bash
export GEMINI_API_KEY="YOUR_REAL_GEMINI_API_KEY"
```

Sau đó chạy:

```bash
source ~/.bashrc
if [ -n "$GEMINI_API_KEY" ]; then echo "API key đã được nạp"; else echo "Chưa có API key"; fi
```

Không gửi key lên GitHub hoặc chat.

## 3. Chạy thí nghiệm

```bash
bash scripts/run_ifbench_gepa_merge_quick.sh
```

Cấu hình mặc định:
- Benchmark/program/metric: IFBench từ artifact chính thức.
- Model: Gemini `gemini-3.5-flash-lite`.
- Dữ liệu: 3 train, 5 validation, 10 test.
- Ngân sách: tối đa 20 metric calls, 2 merge invocations.
- 1 thread, có giới hạn tốc độ request và retry lỗi tạm thời.

## 4. Vị trí kết quả

Kết quả nằm tại thư mục `results/` ở root repo, mỗi lần chạy có tên riêng:

```text
results/
└── ifbench_gepa_merge_quick_YYYYMMDD_HHMMSS/
    ├── config.json
    ├── summary.json
    ├── run_log.log
    ├── metric_logs/
    └── optimized_program/
```

Console log được lưu cạnh thư mục kết quả với hậu tố `.console.log`. Kết quả không nằm trong `gepa-artifact/results/`.

## 5. Cấu trúc thư mục cần nhớ

- `scripts/`: code chạy do repo này quản lý.
- `gepa-artifact/`: bản clone upstream, không sửa trực tiếp.
- `results/`: kết quả chạy trên máy, không commit.
- `docs/optional/`: notebook Kaggle cũ để tham khảo, không cần cho quy trình WSL.

## 6. Phạm vi nghiên cứu

Đây là bounded pilot dùng official GEPA, IFBench benchmark/program/feedback map/metric. Nó chưa tái lập đầy đủ pipeline Baseline → MIPROv2-Heavy → GEPA-MERGE, chưa dùng cache MIPROv2 và không nên so sánh trực tiếp điểm pilot với kết quả paper.
