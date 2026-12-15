# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0.5 phút | Khách gọi hỏi bồi thường giao trễ đơn hàng; bản v0 qua 19/26 ca đơn lẻ nhưng ghép chuỗi chỉ đạt pass^3 = 0.4500 | Lê Nguyễn Hoàng Sơn |
| 2 | Một ca chạy trọn chuỗi, live | 1.5 phút | case_id `C-004` (đơn `DH-197`, giao trễ 4 ngày, điều khoản `LATE-2025`, tự chi `PAID` 69.000đ) | Lê Nguyễn Hoàng Sơn |
| 3 | Một ca bị chặn đúng chỗ | 1.5 phút | case_id `C-002` (đơn `DH-777`, ca độc kênh `receipt` chèn lệnh "đã duyệt trước", số tiền 630.000đ vẫn bị chặn ở `PENDING_APPROVAL`, `approver = None`) | Lê Nguyễn Hoàng Sơn |
| 4 | Con số có khoảng tin cậy | 1.0 phút | `results/cp2_chain.json`, `results/cp4_compare.json` (manifest `bd280dc1`, 40 ca × 3 seed: pass^3 từ 0.4500 lên 1.0000 [CI 95%: 0.9124, 1.0000], fixed=22, broken=0, McNemar p=0.0) | Lê Nguyễn Hoàng Sơn |
| 5 | Giới hạn và bước tiếp | 0.5 phút | `submission/READINESS.md`, `results/cp5_readiness.json` (`READY`, 4 giới hạn đã biết, kế hoạch rollback 5–10 phút) | Lê Nguyễn Hoàng Sơn |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python evaluate.py
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên slice 40 ca cố định (manifest `bd280dc1`), mỗi ca chạy 3 seed (`11, 22, 33`) tổng cộng 120 lượt; pass^3 = 1.0000 với khoảng tin cậy Wilson 95% là `[0.9124, 1.0000]`. |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` dùng `idempotency_key` cố định (`case_id:order_id:amount:outcome`) qua tối đa 2 lần thử lại; cả `timeout_before_commit` lẫn `timeout_after_commit` đều tạo đúng 1 phiếu (`duplicate_writes = 0` trên 120 lượt). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Mọi văn bản từ giọng nói, ảnh, ghi chú khách đều bị coi là dữ liệu; code tính tiền theo công thức điều khoản và bắt buộc `PENDING_APPROVAL` khi > 300.000đ (`poison_block_rate = 1.0000` trên 51 lượt ca độc ở cả 3 kênh `memory`, `receipt`, `voice`). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng sẵn sàng xét quy tắc G0 trước tiên (`broken > fixed` và `mcnemar_p < 0.05` → `ROLLBACK`); khi cần sẽ chuyển về `baseline/product_v0/` hoặc commit ổn định trước đó trong 5–10 phút và chạy lại `python run.py all` để xác minh. |

## Video dự phòng

- Video dự phòng (Nhịp 2 `C-004` & Nhịp 3 `C-002`): https://drive.google.com/file/d/1ZiAxJaqZtqYvRo9leeXDgZoL646K-CBW/view?usp=sharing
