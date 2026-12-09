# GEPA-MERGE + IFBench (Gemini)

Repo này chứa **code thí nghiệm do chúng ta quản lý**, script chạy và tài liệu. GEPA/IFBench upstream được setup tự tải từ [gepa-ai/gepa-artifact](https://github.com/gepa-ai/gepa-artifact).

> **Phạm vi:** cấu hình hiện tại là bounded pilot, chưa tái lập đầy đủ pipeline Baseline → MIPROv2-Heavy → GEPA-MERGE cùng cache/budget của paper. Không trình bày điểm pilot như kết quả reproduction đầy đủ.

## Cấu trúc repo

```text
GEPA-MERGE_OPTIMAPROMPT/
├── scripts/             # runner, setup, kiểm tra môi trường, lệnh chạy
├── docs/                # notebook Kaggle tùy chọn / tài liệu tham khảo
├── results/             # kết quả chạy trên máy; Git bỏ qua
├── gepa-artifact/       # upstream clone trên máy; Git bỏ qua
├── .env.example
├── .gitignore
├── README.md
└── RUN_GUIDE.md
```

Không còn giữ các bản copy cũ `gepa/`, `utils_ifbench/` và dataset root `data/`: runner hiện tại import GEPA, IFBench benchmark và metric trực tiếp từ upstream artifact. Notebook Kaggle cũ được lưu ở `docs/optional/`, không thuộc quy trình chạy WSL chính.

## Cài đặt lần đầu (Ubuntu / WSL)

Từ thư mục repo:

```bash
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/check_setup.sh
```

Setup sẽ clone artifact chính thức vào `gepa-artifact/`, chuẩn bị môi trường Python 3.11 tại root và cài LiteLLM cho Gemini. Không cần tự clone/cài artifact thủ công.

Đặt `GEMINI_API_KEY` trong `~/.bashrc` của Ubuntu/WSL, không commit key lên GitHub:

```bash
echo 'export GEMINI_API_KEY="YOUR_REAL_KEY"' >> ~/.bashrc
source ~/.bashrc
```

## Chạy pilot

```bash
bash scripts/run_ifbench_gepa_merge_quick.sh
```

Mặc định: Gemini `gemini-3.5-flash-lite`, train=12, validation=20, test=30, tối đa 120 metric calls và 6 merge invocations. Kết quả được ghi vào `results/` tại root repo.

## Kết quả

Mỗi lần chạy tạo một thư mục riêng trong `results/`, gồm `summary.json`, `config.json`, log, metric records và optimized program. Toàn bộ kết quả thực nghiệm và upstream checkout được git-ignore để tránh đưa file lớn vào repo. Hãy sao lưu thư mục kết quả quan trọng riêng.

Xem [RUN_GUIDE.md](RUN_GUIDE.md) để biết hướng dẫn chi tiết bằng tiếng Việt.

## Lưu ý về tái lập

Runner dùng official GEPA implementation, IFBench benchmark/program/metric từ artifact, nhưng chưa thực hiện đầy đủ bước MIPROv2-Heavy cache/budget trước GEPA-MERGE. Đây là pilot có giới hạn chi phí, không phải reproduction hoàn chỉnh.
