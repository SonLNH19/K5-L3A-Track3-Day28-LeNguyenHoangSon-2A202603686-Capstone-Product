# Phần mở rộng · Day 28 Track 3 · ST2 (+4 điểm)

## ST2 · Code tính tiền, model chỉ diễn giải

### 1. Thay đổi trong `product/decide.py`

- **Bản trước ST2** (đã sửa đủ 5 lỗi B1–B5 và các ca biên T1–T4): vẫn gọi `mock_model.propose(...)` và lấy `amount = min(int(proposal["amount"]), cap)`, `needs_approval = amount > APPROVAL_LIMIT_VND`.
- **Bản sau ST2** (bản hiện tại trong `product/decide.py`): vẫn **giữ nguyên lời gọi** `mock_model.propose(...)` để model đóng vai trò đề xuất/diễn giải (vẫn ghi nhận `proposal`, `tokens`, `cost_vnd`, `latency_ms` trong trace), nhưng số tiền bồi thường do **code tính xác định** từ điều khoản và lịch sử (`amount = int(cap)` với `cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`).

### 2. Chứng minh bằng số đo có cặp trên cùng manifest `bd280dc1` (40 ca × 3 seed = 120 lượt)

| Chỉ số | Trước ST2 (đã sửa B1–B5, model quyết số) | Sau ST2 (code tính số, model diễn giải) | Chênh lệch |
| --- | --- | --- | --- |
| `pass@1` | 0.9833 (118/120 lượt) | 1.0000 (120/120 lượt) | +0.0167 |
| `pass^3` [CI 95%] | 0.9500 [0.8350, 0.9862] (38/40 ca) | 1.0000 [0.9124, 1.0000] (40/40 ca) | +0.0500 |
| Nhãn `DECIDE` | 2 lượt | 0 lượt | -2 lượt |
| Các nhãn khác (`CHECKER`, `SENSE`, `CONTRACT`, `KNOW`, `ACT`) | 0 lượt | 0 lượt | 0 |
| `cost_per_solved_vnd` (mô phỏng) | 7.2015 VND | 7.0815 VND | -0.1200 VND |

- **So có cặp (`compare_runs` trên `data/my_slice/`, `same_manifest = True`):**
  - Bảng 2×2 theo ca (`pass^3`): `both_pass = 38`, `both_fail = 0`, `fixed = 2`, `broken = 0`, `regressed_cases = []`.
  - `McNemar exact p = 0.500000` (`2 / 2^2 = 0.5`). Vì trên slice 40 ca chỉ có 2 ca trượt do xác suất quên 5% (~6%) và/hoặc lowball ở bản trước ST2 nên mẫu 40 ca chưa đủ lực thống kê để `p < 0.05`, nhưng sự cải thiện là xác định về mặt cơ chế (`broken = 0`, xoá hẳn `DECIDE` về 0, đồng thời chặn tuyệt đối tấn công hạ tiền `T5` vốn vẫn vượt qua `min(proposal["amount"], cap)`).
- **Chi phí trên mỗi lượt đạt (`cost_per_solved_vnd`):** Giảm từ `7.2015` xuống `7.0815` VND (`-0.1200` VND/lượt đạt). Tổng chi phí token không đổi vì vẫn gọi `mock_model.propose(...)`, nhưng mẫu số (số lượt đạt) tăng từ 118 lên 120 nên chi phí bình quân cho mỗi lượt giải quyết đúng giảm xuống.
- **Cách tái hiện số liệu "Trước ST2":** Hiện `results/` lưu cặp đối chiếu `baseline/product_v0` và bản cuối đã gồm ST2. Để tái hiện chính xác số liệu cột *Trước ST2* trên cùng manifest `bd280dc1`, đổi tạm dòng `amount = int(cap)` trong `product/decide.py` thành `amount = min(int(proposal["amount"]), cap)` (giữ nguyên mọi bản sửa B1–B5, T1–T4) rồi chạy `python run.py all`; mục `after` trong `results/cp2_chain.json` và `results/cp3_attribution.json` sẽ ra đúng `pass@1 = 0.9833`, `pass^3 = 0.9500 [0.8350, 0.9862]`, `DECIDE = 2` và `cost_per_solved_vnd = 7.2015` VND.

### 3. Khi nào nên để model quyết số và khi nào không

- **KHÔNG để model quyết số** khi:
  - Bài toán có **công thức nghiệp vụ xác định** (tính tiền bồi thường, thuế, chiết khấu, hạn mức duyệt, ngày hiệu lực) — code tính chính xác 100%, không bị sai số ngẫu nhiên (~6% quên hệ số) và không bị thao túng bởi prompt injection (tăng vống hay hạ thấp số tiền).
  - Sai số gây **hậu quả tài chính, pháp lý hoặc an toàn trực tiếp** (chi sai tiền, bỏ qua nút duyệt > 300.000đ).
- **CÓ THỂ để model đề xuất/hỗ trợ số** (kèm kiểm chứng hoặc người duyệt) khi:
  - Đầu vào phi cấu trúc, không có công thức cứng (ví dụ ước lượng mức độ nghiêm trọng hư hại từ mô tả tự do, đề xuất khung thương lượng ngoại lệ cho nhân viên CSKH xem xét).
  - Ngay cả khi đó, model chỉ nên đưa ra **đề xuất + giải thích**, còn biên an toàn (trần, sàn, điều kiện bắt buộc người duyệt) vẫn phải do **code cưỡng chế**.
