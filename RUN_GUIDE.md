# Hướng dẫn chạy GEPA-Merge trên Ubuntu/WSL2

## 1. Cài đặt
Từ thư mục repo launcher:
```bash
sudo apt update
sudo apt install -y git curl build-essential
bash scripts/setup.sh
```
Script clone repo thuật toán gốc vào `upstream-gepa-merge/` và chạy `experiments/setup.sh` của upstream. Cần internet, dung lượng và thời gian tải dependencies.

## 2. Cấu hình API
```bash
cp env.example .env
nano .env
```
Điền một API key và model ID được nhà cung cấp hỗ trợ. Ví dụ định dạng:
```bash
GEMINI_API_KEY=your_key_here
MODEL=gemini/<model-id-supported-by-your-account>
```
Đây chỉ là ví dụ định dạng, không cam kết model ID còn hiệu lực hoặc tài khoản có free tier. Kiểm tra pricing/quota hiện tại. Nếu yêu cầu 0 USD tuyệt đối, chỉ chạy khi trang quản lý tài khoản xác nhận còn quota miễn phí. Không commit .env.

Nạp biến:
```bash
set -a
source .env
set +a
```

## 3. Smoke test
```bash
bash scripts/run_ifbench_smoke.sh
```
Mặc định IFBench, train/validation 10/10, budget 40 metric calls, merge algorithm `original`, start `immediate`, tối đa 2 merge invocations. Đây chỉ là kiểm tra pipeline, không phải kết quả nghiên cứu có ý nghĩa thống kê. Số lần gọi LLM có thể lớn hơn metric-call budget do reflection/merge.

## 4. Chạy thử lớn hơn
```bash
MAX_METRIC_CALLS=400 TRAIN_SIZE=30 VAL_SIZE=20 bash scripts/run_ifbench.sh
```
Thử biến thể:
```bash
MERGE_ALGORITHM=combine_all MERGE_START=score_plateau bash scripts/run_ifbench.sh
MERGE_ALGORITHM=summarize_before MERGE_START=budget_proportional bash scripts/run_ifbench.sh
```
Các merge algorithm hợp lệ: `original`, `combine_all`, `summarize_before`.

## 5. Kết quả và giới hạn
Artifacts: `upstream-gepa-merge/runs/<RUN_NAME>/`; log: `upstream-gepa-merge/runs/<RUN_NAME>.log`.

Repo này chỉ là launcher; thuật toán nằm trong `ChongZZZZ/GEPA_MERGE`. Setup chưa chứng minh run thành công trên máy của bạn. Không dùng smoke test để kết luận khoa học; cần baseline, protocol, nhiều seed và budget phù hợp. Khi gửi lỗi, che API key khỏi log/ảnh.
