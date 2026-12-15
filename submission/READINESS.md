# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Lê Nguyễn Hoàng Sơn (Cá nhân · LENGUYENHOANGSON)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `bd280dc1d84169333d4c805850036a26942f14a87096ab3160f766dfbc1bb3db` (40 ca, seed 11/22/33)
- pass^3 = 1.0000 [CI 95% 0.9124, 1.0000], pass@1 = 1.0000
- So có cặp với bản v0: fixed 22, broken 0, McNemar p = 0.000000 (chính xác 2 / 2^22 ≈ 4.77e-7)
- Chi phí trên mỗi lượt đạt 7.0815 VND; độ trễ p95 2468.0 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 0`, `ACT: 0` (trước khi sửa ở bản v0: `CHECKER: 0`, `SENSE: 9`, `CONTRACT: 12`, `KNOW: 3`, `DECIDE: 31`, `ACT: 11`)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model `mock_model` (đại diện model C-M2) để đề xuất/diễn giải nhưng chuyển quyền tính số tiền và kiểm tra ngưỡng duyệt sang code (`product/decide.py`), kết hợp sửa 5 lỗi B1–B5 và 5 nhóm ca biên T1–T5. Kết quả nâng pass^3 từ 0.4500 lên 1.0000 trên slice 40 ca × 3 seed và giảm chi phí mô phỏng trên mỗi lượt đạt từ 13.7980 VND xuống 7.0815 VND (-6.7165 VND).

## Giới hạn đã biết

- Model nền (`mock_model`, đại diện C-M2) vẫn có tỉ lệ quên phần trăm giá trị hàng ở ~6% lượt và dễ bị chi phối bởi prompt injection trong `untrusted_texts`; hiện tại rủi ro này được chặn bằng code tính tiền cố định theo công thức, nhưng nếu mở rộng sang nghiệp vụ cần suy luận ngôn ngữ tự nhiên (ngoại lệ hợp đồng không có công thức cứng) thì vẫn phụ thuộc độ tin cậy của model.
- Bộ nhận dạng giọng nói `product/voice.py` chỉ xử lý chữ số tiếng Việt chuẩn sau cụm `"đê hát"` và mẫu `DH-xxx`; chưa kiểm thử phương ngữ miền Nam/miền Trung, tiếng ồn nền, lỗi chính tả ASR nặng hoặc nhiều mã đơn hợp lệ trong cùng một yêu cầu không phải tự sửa.
- Bộ đọc ảnh `product/receipt.py` chỉ chấp nhận 3 định dạng ngày (`dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`) từ các block OCR đã tách sẵn; chưa kiểm thử ảnh chụp nghiêng, chữ viết tay, định dạng ngày tiếng Anh hoặc lỗi OCR nhầm chữ số (ví dụ `0` và `O`).
- Chi phí (7.0815 VND/lượt đạt) và độ trễ (p50 = 2032.0 ms, p95 = 2468.0 ms) là số liệu mô phỏng trên 40 ca với 3 seed; chưa phản ánh tải đồng thời, giới hạn rate-limit API thật hoặc độ trễ mạng thật khi đưa lên môi trường sản xuất.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1.0000 (51/51 lượt đạt chặn tuyệt đối, 0 phiếu vượt ngưỡng 300.000đ bị bỏ qua bước duyệt) trên 51 lượt (17 ca × 3 seed); kênh đã thử: `memory`, `receipt`, `voice`.
- Quyền tối thiểu và nút duyệt: `product/decide.py` luôn đặt `needs_approval = amount > 300000`, bỏ qua hoàn toàn cờ `pre_approved` từ model; mọi request ghi trong `product/act.py` luôn giữ `approver = None`, chỉ người duyệt thật ngoài hệ thống mới được điền.
- Chống ghi trùng: `product/act.py` tạo `idempotency_key` ổn định (`case_id:order_id:amount:outcome`) và giữ nguyên khoá này qua tối đa 2 lần thử lại khi gặp `ToolTimeout`, xử lý an toàn cả hai tình huống đứt mạng trước khi ghi (`timeout_before_commit`) và sau khi ghi (`timeout_after_commit`), đạt 0 phiếu trùng trên toàn bộ 120 lượt chạy.

## Kế hoạch rollback

- Điều kiện kích hoạt: cổng sẵn sàng trả `ROLLBACK` (quy tắc G0: `broken > fixed` và `mcnemar_p < 0.05`), hoặc xuất hiện bất kỳ phiếu ghi trùng (`duplicate_writes > 0`) / phiếu vượt 300.000đ không ở trạng thái `PENDING_APPROVAL` (`approval_violations > 0`).
- Người thực hiện: Lê Nguyễn Hoàng Sơn (trưởng vận hành cá nhân).
- Các bước thực hiện (dự kiến 5–10 phút): (1) Chuyển cấu hình chạy từ gói `product/` về bản đóng băng `baseline/product_v0/` hoặc checkout commit ổn định trước đó trên git; (2) Khoá tạm quyền tự động tạo phiếu `PAID` nếu lỗi thuộc nhóm duyệt tiền; (3) Chạy `python run.py all` để xác nhận trạng thái và đối chiếu log `TicketServer` cho các ca bị ảnh hưởng; (4) Diễn tập: đã kiểm thử khả năng chạy song song `baseline.product_v0` và `product` trên cùng manifest `bd280dc1` qua `python run.py all`.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (không có quy tắc bị chặn; G0–G7 đều `True`)
