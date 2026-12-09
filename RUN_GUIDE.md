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
- Dữ liệu: 12 train, 20 validation, 30 test.
- Ngân sách: tối đa 120 metric calls, 6 merge invocations.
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

## 7. Theo dõi từng candidate và chọn candidate tốt nhất

Trong mỗi lần chạy, GEPA lưu checkpoint trạng thái và các candidate được chấp nhận. Runner bổ sung bản xuất dễ đọc, được cập nhật sau mỗi checkpoint:

```text
results/<run-id>/
├── prog_candidates/             # DSPy program checkpoint của GEPA
├── candidates/
│   ├── candidate_0000.json       # Candidate gốc (seed)
│   ├── candidate_0001.json       # Candidate được chấp nhận tiếp theo
│   ├── candidate_history.json    # Bảng tổng hợp candidate
│   └── candidate_scores.csv      # Điểm validation từng candidate
├── iteration_trace.json          # Candidate cha, minibatch, điểm trước/sau, merge
├── instruction_proposer_inpouts.jsonl # Raw output của LLM đề xuất instruction
├── best_candidate/
├── best_candidate.json
├── summary.json
└── metric_logs/
```

**Cách đọc điểm:** `validation_score` là điểm trung bình trên toàn bộ validation set. `new_subsample_score` trong iteration trace chỉ là điểm minibatch dùng để sàng lọc đề xuất, không được coi là điểm cuối của candidate. Chỉ candidate vượt qua bước minibatch và được thêm vào pool mới có full validation score. Đề xuất bị loại vẫn xuất hiện trong trace/log nhưng không phải candidate đã được chấp nhận.

Khi kết thúc, runner chọn candidate có **full validation score cao nhất** trong pool, lưu chương trình DSPy hoàn chỉnh ở `best_candidate/`, ghi ID và điểm vào `best_candidate.json`, rồi mới đánh giá candidate đó trên held-out test set. Test set không được dùng để chọn candidate.

## 8. Sơ đồ luồng tối ưu

```text
Candidate pool / Pareto front
          |
          v
Select parent candidate
          |
          v
Select predictor + training minibatch
          |
          v
Run program and collect traces / IFBench feedback
          |
          v
Gemini reflection proposes new instruction
          |
          v
Build proposed candidate
          |
          v
Evaluate on same minibatch
       /       \
   worse       better
    |             |
 Reject       Full validation evaluation
                  |
                  v
          Add candidate to pool
          Update per-example Pareto front
                  |
                  v
          Schedule system-aware merge
          between complementary candidates
                  |
                  v
          Continue until metric-call budget
                  |
                  v
 Select highest full-validation-score candidate
                  |
                  v
       Final held-out test evaluation
```

Đây là luồng của implementation GEPA-MERGE đang được gọi trong artifact, không phải một pipeline MIPROv2 → GEPA-MERGE. Các proposal bị loại ở minibatch không có full-validation score.
