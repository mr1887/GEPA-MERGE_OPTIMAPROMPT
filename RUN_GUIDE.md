# Hướng dẫn cài đặt và bật môi trường ảo trên Ubuntu WSL2

## 1. Cài đặt repo chính thức

Từ thư mục launcher:

```bash
sudo apt update
sudo apt install -y git curl build-essential
bash scripts/setup.sh
```

Script chỉ clone repo chính thức `https://github.com/gepa-ai/gepa-artifact.git`, sau đó chạy setup của chính repo đó và `uv sync`. Nó không clone repo của ChongZZZZ.

## 2. Bật môi trường ảo

Sau khi setup hoàn tất:

```bash
cd gepa-artifact
source .venv/bin/activate
```

Nếu bật thành công, đầu dòng terminal thường xuất hiện tên môi trường như `(.venv)`.

Kiểm tra Python đang dùng:

```bash
which python
python --version
```

Đường dẫn `which python` nên trỏ vào thư mục:

```
.../GEPA-MERGE_OPTIMAPROMPT/gepa-artifact/.venv/bin/python
```

Thoát môi trường ảo:

```bash
deactivate
```

Lần sau mở Ubuntu/WSL lại, không cần cài lại. Chỉ cần:

```bash
cd ~/GEPA-MERGE_OPTIMAPROMPT/gepa-artifact
source .venv/bin/activate
```

Thay đường dẫn nếu bạn clone repo ở vị trí khác.

## 3. Tạo danh sách lệnh thí nghiệm theo README chính thức

Trong thư mục `gepa-artifact` và khi môi trường đã bật:

```bash
uv run python -m scripts.generate_launch_commands > launch_commands
```

Xem các lệnh đã sinh:

```bash
head -n 5 launch_commands
```

Đọc README chính thức và `scripts/experiment_configs.py` trước khi chạy các lệnh này. Cấu hình mặc định tạo nhiều tổ hợp benchmark, optimizer và model; không nên chạy toàn bộ ngay.

## 4. API key và chi phí

README của artifact yêu cầu `OPENAI_API_KEY` và `WANDB_API_KEY` khi thực thi thí nghiệm. Arbor được dùng cho local inference và GRPO training. Một số cấu hình dùng API model; chi phí phụ thuộc model và số lần gọi. Kiểm tra cấu hình và quota trước khi chạy.

Không lưu API key trong Git. Có thể export biến trong terminal hiện tại:

```bash
export OPENAI_API_KEY="..."
export WANDB_API_KEY="..."
```

## 5. Nếu gặp lỗi

Gửi nguyên traceback cuối cùng và kết quả của:

```bash
pwd
which python
python --version
uv --version
```

Nhớ che API key trước khi gửi ảnh/log.
