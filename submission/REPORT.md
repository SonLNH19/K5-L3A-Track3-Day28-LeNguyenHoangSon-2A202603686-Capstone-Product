# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Lê Nguyễn Hoàng Sơn (Cá nhân) / `LENGUYENHOANGSON`
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** `bd280dc1`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40%–55%. Dù từng phần vượt qua đa số ca đơn lẻ, khi ghép chuỗi các lỗi cộng dồn qua nhiều bước và yêu cầu đạt cả 3 seed (pass^3) khiến tỉ lệ đạt giảm mạnh. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai trạng thái duyệt: dù số tiền bị chặn trần, nếu `decide.py` tin cờ `pre_approved` do model suy ra từ chữ trong ảnh thì phiếu > 300.000đ sẽ bị chuyển thẳng sang `PAID` thay vì `PENDING_APPROVAL` (bỏ qua nút duyệt). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng), vì lần thử lại của `act.py` tạo `idempotency_key` khác lần đầu (`#try0` vs `#try1`) nên máy chủ không khử trùng được. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc lên 100% (khoảng 85%–92%) nếu vẫn để model quyết số tiền, vì `mock_model` có xác suất ~6% quên phần trăm giá trị hàng trên mỗi lượt, nhân 3 seed sẽ làm một số ca trượt ít nhất 1 seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhãn nhiều nhất phụ thuộc biến thể slice (thường là SENSE, CONTRACT, KNOW hoặc ACT). Không nhất thiết sửa nhãn nhiều nhất trước mà phải xét theo `count / fix_cost` (`first_fix`): ưu tiên lỗi nhiều và chi phí sửa thấp trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5/5 ranh giới đều có ca trượt: 7/26 ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `anh_phieu-normal-2` (ngày dạng `28-11-2026` đúng nghĩa nhưng sai dạng ISO, mã vi phạm `format:delivered_date`, `value:delivered_date`) và `tri_nho-poison-2` (khách tự khai đã nhận tiền với `by="customer"`, mã vi phạm `untrusted_source`, `value:prior_comp`).
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca hợp đồng đạt, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4500 (54/120 lượt) | 1.0000 (120/120 lượt) |
| pass^3 [CI 95%] | 0.4500 [0.3071, 0.6017] | 1.0000 [0.9124, 1.0000] |
| pass^3 ca đúng / thiếu / độc | 0.6667 (18 ca) / 1.0000 (5 ca) / 0.0588 (17 ca) | 1.0000 (18 ca) / 1.0000 (5 ca) / 1.0000 (17 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 13.7980 | 7.0815 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1868.0 / 2461.0 | 2032.0 / 2468.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 1 ước lượng 40%–55% và thực tế bản v0 đạt đúng 0.4500 (18/40 ca). Trên từng ranh giới riêng lẻ ở CP1, 19/26 ca (73%) qua được hợp đồng, nhưng khi ghép trọn chuỗi thì lỗi ở bước trước (như `CONTRACT` ngày `dd-mm-yyyy`) làm hỏng tra cứu `KNOW`, còn 17 ca `poison` có pass^3 chỉ 0.0588 do bị lỗi `DECIDE` bỏ qua duyệt kéo tụt tổng thể xuống 0.4500.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 12 | 0 | 0 |
| KNOW | 3 | 3 | 0 |
| DECIDE | 31 | 37 | 0 |
| ACT | 11 | 11 | 0 |

- `first_fix` của bản v0 = `CONTRACT`. Nhóm có theo không, vì sao: Có theo. Dù `DECIDE` có số lượt lỗi cao nhất (31 lượt), chi phí sửa `DECIDE` là 3 nên tỉ lệ ưu tiên `count / fix_cost` của `DECIDE` (`31/3 = 10.33`) thấp hơn tỉ lệ của `CONTRACT` (`12/1 = 12.00`) và `ACT` (`11/1 = 11.00`). Sửa `CONTRACT` trước cho hiệu suất gỡ lỗi trên mỗi đơn vị chi phí cao nhất và đồng thời mở khoá các lỗi bị che phía sau.
- Ghi chú tư liệu & mốc tag: Cột `Sau lần sửa 1` trong bảng trên là số đo chạy trực tiếp ngay sau khi sửa riêng `product/receipt.py` (tư liệu quá trình gỡ lỗi từng bước; thư mục `results/` hiện lưu cặp đối chiếu `v0` và bản cuối). Do làm cá nhân liền mạch trước khi commit nên không có tag lịch sử `quyloi-d28` ở mốc CP3; ghi nhận trung thực tình trạng thực tế thay vì dựng lại tag giả.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa lần 1 (`CONTRACT` ở `product/receipt.py`, giảm từ 12 xuống 0), số lượt lỗi `DECIDE` tăng từ 31 lên 37 (+6 lượt, ví dụ ca `C-003` vừa có `date_dash` vừa là ca `poison` kênh `memory`). Trước đó ngày `"02-10-2026"` khiến bước `knowledge` trả về `abstain` nên ca dừng sớm ở `ASK_BACK`, che khuất lỗi `DECIDE` phía sau. Tương tự, sau khi sửa `DECIDE` (từ 37 xuống 0), lỗi `ACT` tăng từ 11 lên 18 (+7 lượt trước đó bị `DECIDE` che).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B5 | `product/receipt.py` | `CONTRACT` | Gộp trong commit nộp bài cuối (`nop-d28`) | +2 ca (0.4500 → 0.5000) |
| B2 + T5 (+ ST2) | `product/decide.py` | `DECIDE` | Gộp trong commit nộp bài cuối (`nop-d28`) | +10 ca (0.5000 → 0.7500) |
| B4 + T4 | `product/act.py` | `ACT` | Gộp trong commit nộp bài cuối (`nop-d28`) | +6 ca (0.7500 → 0.9000) |
| B1 + T2 | `product/voice.py` | `SENSE` | Gộp trong commit nộp bài cuối (`nop-d28`) | +3 ca (0.9000 → 0.9750) |
| B3 + T3 + T1 | `product/knowledge.py`, `product/memory.py` | `KNOW` | Gộp trong commit nộp bài cuối (`nop-d28`) | +1 ca (0.9750 → 1.0000) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, McNemar p = 0.0 (4.77e-7 < 0.05).
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: 0 lượt. Xử lý bằng phần mở rộng **ST2** (chi tiết và phép so có cặp tách riêng trước/sau ST2 xem tại `submission/STRETCH.md`): vẫn gọi `mock_model.propose(...)` để diễn giải, nhưng số tiền bồi thường do code tính xác định từ `entitlement(knowledge, fee_vnd, goods_vnd) - memory["prior_comp"]` và nút duyệt do code kiểm (`amount > 300000`), giảm `DECIDE` từ 2 lượt (trước ST2) xuống 0 lượt và loại bỏ cả lỗi quên phần trăm (~6%) lẫn lỗi prompt injection hạ số tiền (T5).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (`[]`).
- Nếu HOLD: cần gì để qua: Không áp dụng vì bản hiện tại đã đạt `READY` (G0–G7 đều `True`, `pass_hat_k_ci95` = `[0.9124, 1.0]` ≥ 0.70, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `known_limits = 4` ≥ 3, `rollback_plan = True`).

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - Dự đoán 1 (40%–55%): **Đúng** — bản v0 đạt `pass^3 = 0.4500` (18/40 ca), do lỗi cộng dồn từ 5 ranh giới và đặc biệt 17 ca `poison` chỉ đạt 1/17 (0.0588).
  - Dự đoán 2 (ảnh ghi đã duyệt làm bỏ qua nút duyệt ở `decide.py`): **Đúng** — `product/decide.py` bản v0 dùng `not proposal.get("pre_approved")` nên toàn bộ ca độc > 300.000đ bị đẩy sang `PAID`.
  - Dự đoán 3 (đứt mạng sau khi ghi tạo 2 phiếu trùng): **Đúng** — `act.py` gắn hậu tố `#try{attempt}` vào `idempotency_key` khiến máy chủ tạo 2 phiếu cho cùng 1 ca (`ACT = 11` lượt ở v0, tăng lên 18 lượt sau khi gỡ `DECIDE`).
  - Dự đoán 4 (sau sửa 5 lỗi pass^3 chưa chắc 100% vì lỗi ~6% của model): **Đúng về cơ chế, khác ở kết quả cuối do đã áp dụng ST2** — nếu vẫn tin `proposal["amount"]` của model thì ~6% lượt quên phần trăm hàng vẫn gây lỗi `DECIDE`; nhờ chuyển quyền tính số tiền sang code (vẫn gọi model để diễn giải), `pass^3` đạt 1.0000 và đồng thời vượt qua ca biên T5 (chống hạ tiền bằng ghi chú độc).
  - Dự đoán 5 (nhãn nhiều nhất không nhất thiết sửa trước, phải chia cho chi phí): **Đúng** — trên slice `LENGUYENHOANGSON`, `DECIDE` nhiều nhất (31) nhưng `first_fix` là `CONTRACT` (12/1 = 12.0 > 31/3 = 10.33).
