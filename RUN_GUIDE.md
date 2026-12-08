# Hướng dẫn chạy GEPA-MERGE + IFBench trên Kaggle bằng Gemini API

## Mục tiêu và nguyên tắc

- Môi trường chạy: Kaggle Notebook.
- Mô hình inference: Gemini API qua DSPy.
- Nguồn thuật toán và benchmark: duy nhất artifact chính thức `gepa-ai/gepa-artifact`.
- Không sửa thuật toán GEPA/GEPA-MERGE, không dùng repo triển khai bên thứ ba.

## 1. Chuẩn bị Kaggle

Mở file `kaggle/GEPA_MERGE_IFBench_Gemini.ipynb` trong Kaggle Notebook. Bật Internet.

Trong **Add-ons → Secrets**, tạo hai secrets:
- `GEMINI_API_KEY`: API key lấy từ Google AI Studio.
- `WANDB_API_KEY`: API key của Weights & Biases.

Không dán API key trực tiếp vào notebook và không commit key lên GitHub.

## 2. Chạy notebook theo thứ tự

Chạy từng cell từ trên xuống. Notebook sẽ:
1. Đọc secrets từ Kaggle.
2. Clone artifact chính thức.
3. Chạy `setup_gepa_repo.sh` của tác giả.
4. Cài dependencies theo `pyproject.toml` của artifact và LiteLLM để DSPy gọi Gemini.
5. Tạo bản tương thích riêng `scripts/run_experiments_gemini.py`. Bản này chỉ bỏ kiểm tra biến môi trường OpenAI cũ; file nguồn `scripts/run_experiments.py` của tác giả không bị sửa.
6. Kiểm tra import và in index benchmark/optimizer từ chính phiên bản artifact đã clone.
7. Gửi một yêu cầu nhỏ để kiểm tra Gemini API. Cell này có gọi API nhưng không chạy benchmark.

Nếu notebook dừng ở bước setup/import, xử lý lỗi trước khi tiếp tục. Không chạy toàn bộ experiment grid.

## 3. Cảnh báo quan trọng về thứ tự optimizer

Trong cấu hình chính thức, GEPA-MERGE có:
- `use_cache_from_opt="MIPROv2-Heavy"`;
- `max_metric_calls_source_opt_name="MIPROv2-Heavy"`.

Vì vậy không thể mặc định chạy riêng GEPA-MERGE ngay từ đầu. Cần kiểm tra cơ chế cache và thực hiện theo chuỗi Baseline → MIPROv2-Heavy → GEPA-MERGE, cùng IFBench program, model và seed. Chưa chạy chuỗi này cho đến khi đã xác định giới hạn số lần gọi và chi phí.

## 4. Gemini model và chi phí

Notebook mặc định minh họa `gemini/gemini-2.5-flash`. Kiểm tra model còn khả dụng và bảng giá/quota hiện tại trong Google AI Studio trước khi dùng; thay model trong cell kiểm tra nếu cần. Dùng tên model cụ thể và ghi lại chính xác tên đó trong báo cáo.

Kaggle GPU không cần thiết cho inference qua Gemini API. API có thể tính phí sau khi hết quota miễn phí. W&B key cũng được artifact yêu cầu khi chạy experiment.

## 5. Dry-run không đồng nghĩa miễn phí

Trong artifact, `--dry_run` chỉ cắt train/validation/dev/test xuống tối đa hai ví dụ mỗi split. Pipeline vẫn gọi model và có thể phát sinh phí. Không xem đây là kiểm tra cú pháp miễn phí.

## 6. Ghi chép để tái lập

Lưu lại:
- commit/version artifact;
- model ID và ngày chạy;
- benchmark, program, optimizer, seed;
- số mẫu mỗi split;
- số lần gọi, token/chi phí nếu provider trả usage;
- log, cache và kết quả từng optimizer.

Notebook hiện chỉ cài đặt, xác minh và kiểm tra kết nối Gemini; nó chưa tự khởi chạy thực nghiệm.
