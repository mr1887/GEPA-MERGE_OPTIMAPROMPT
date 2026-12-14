# Chạy thí nghiệm IFBench GEPA-MERGE theo nhiều ngày

## Cấu hình cố định
- Train: 8 mẫu; validation: 5 mẫu; test: 5 mẫu.
- Model: `gemini/gemini-3.5-flash-lite`.
- Seed: 0; GEPA-MERGE; tối đa 120 metric evaluations.
- Kết quả của cùng một thí nghiệm nằm trong `results/ifbench_gepa_merge_8_5_5/`.

## Ngày đầu tiên
```bash
source .venv/bin/activate
source ~/.bashrc
bash scripts/run_ifbench_gepa_merge_daily.sh
```

## Ngày tiếp theo sau khi dừng vì quota
```bash
source .venv/bin/activate
source ~/.bashrc
bash scripts/run_ifbench_gepa_merge_daily.sh --resume
```

Không bỏ `--resume` ở lần chạy tiếp theo. Không đổi model, seed, kích thước split, hoặc code upstream giữa một run. Nếu không có checkpoint, lệnh resume sẽ báo lỗi.

## Cách dừng và resume
Runner lưu GEPA state tại các ranh giới iteration. Khi quota 429 hết sau số lần retry cấu hình, runner phát tín hiệu dừng khẩn cấp (không để vòng lặp GEPA nuốt lỗi) và lần chạy tiếp theo nạp `gepa_state.bin` cùng các candidate đã lưu. Nếu quota xảy ra trước khi GEPA hoàn tất đánh giá candidate gốc và tạo checkpoint đầu tiên, lần chạy đó chưa thể resume; cần chạy lại từ đầu sau khi quota hồi phục.

Checkpoint phản ánh trạng thái đã lưu gần nhất, vì vậy một iteration đang chạy dở có thể được thực hiện lại sau resume. Đây là giới hạn của checkpoint theo iteration, không phải checkpoint từng request.

## Khi hoàn tất
Khi GEPA đạt 120 metric evaluations, runner chọn candidate tốt nhất theo full validation score và đánh giá test set 5 mẫu. Không dùng test score để lựa chọn candidate.

## Lưu ý nghiên cứu
- `max_metric_calls` trong artifact thực tế đếm số metric evaluations/examples, không phải số HTTP requests Gemini.
- Quota Gemini được quản lý theo project và có thể có giới hạn RPM/TPM/RPD riêng. Một API key khác trong cùng project không tự tạo thêm quota.
- Nếu thay đổi split/config, hãy tạo run directory mới, không resume run cũ.
- Đây là bounded pilot/research experiment quy mô nhỏ; 5 mẫu validation/test tạo độ bất định lớn. Báo cáo rõ sample size, seed, model, số metric evaluations thực tế, API requests và lỗi quota.
