# Hướng dẫn cài đặt và kiểm tra GEPA trên Ubuntu WSL2

## 1. Cài đặt

Từ thư mục gốc của repository launcher:

```bash
sudo apt update
sudo apt install -y git curl build-essential
bash scripts/setup.sh
```

Script sẽ clone repo chính thức `gepa-ai/gepa-artifact` vào thư mục `gepa-artifact/`, chạy script setup của repo đó và cài dependency bằng `uv sync`. Không sử dụng repo của ChongZZZZ.

## 2. Bật môi trường ảo

```bash
cd gepa-artifact
source .venv/bin/activate
```

Kiểm tra:

```bash
which python
python --version
```

Đường dẫn Python phải trỏ vào `gepa-artifact/.venv/bin/python`.

Thoát môi trường:

```bash
deactivate
```

## 3. Kiểm tra repo và dependency

Quay về thư mục gốc launcher:

```bash
cd ..
bash scripts/check_setup.sh
```

Script kiểm tra:
- Đã clone artifact chính thức;
- Đã tạo môi trường ảo;
- Import được `dspy` và lớp `GEPA` của artifact;
- Có cấu hình optimizer `GEPA-MERGE`;
- Có script sinh lệnh thí nghiệm.

Nếu kiểm tra thành công, script in `Environment check passed`. Đây chỉ là kiểm tra môi trường, chưa chạy benchmark và chưa kiểm tra API key.

## 4. Sinh danh sách lệnh thí nghiệm

Vào thư mục artifact:

```bash
cd gepa-artifact
source .venv/bin/activate
uv run python -m scripts.generate_launch_commands > launch_commands
head -n 5 launch_commands
```

Không chạy toàn bộ danh sách ngay. Cần chọn đúng benchmark, optimizer và model config trước.

## 5. API key và chi phí

README của artifact chính thức nêu `OPENAI_API_KEY` và `WANDB_API_KEY` cho quá trình chạy thí nghiệm. Chi phí inference phụ thuộc model/config được chọn; local Arbor cũng cần tài nguyên phần cứng phù hợp.

Không commit API key lên GitHub. Che key trước khi gửi ảnh hoặc log.

## 6. Lưu ý cấu trúc

Repository launcher có một số thư mục mã cũ ở root như `gepa/` và `utils_ifbench/`. Quy trình tái lập theo artifact chính thức không dùng các thư mục đó; mã và dependency dùng để chạy thí nghiệm nằm trong `gepa-artifact/`.
