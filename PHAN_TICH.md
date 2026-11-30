# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Chọn `1` (`str`) | `Hệ thống: <n> giao dịch, tổng <tổng>đ`<br>`Ngân hàng: <m> giao dịch, tổng <tổng>đ` | Sổ rỗng: vẫn in `0 giao dịch, tổng 0đ`, ko lỗi. |
| 2. Thêm giao dịch | Chọn `2` (`str`), chọn sổ `1`/`2` (`str`), mã gd (`str`), số tiền (`str`) | `Đã thêm <MÃ> <tiền>. Sổ có <k> giao dịch.` | - Chọn sổ sai: `Lựa chọn không hợp lệ.`<br>- Mã sai dạng: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`<br>- Trùng mã: `Lỗi: Mã <MÃ> đã có trong sổ`<br>- Tiền ko phải nguyên dương: `Lỗi: Số tiền phải là số nguyên dương`<br>*(Các lỗi trên đều giữ nguyên sổ, ko thêm vào)* |
| 3. Đối soát | Chọn `3` (`str`), chọn giải pháp `1`/`2` (`str`) | 3 dòng (mã xếp tăng dần):<br>`Chỉ có ở hệ thống: ...`<br>`Chỉ có ở ngân hàng: ...`<br>`Lệch số tiền: <MÃ> hệ thống <t1>, ngân hàng <t2>` | - Chọn giải pháp sai: `Lựa chọn không hợp lệ.`<br>- Nhóm rỗng (do sổ rỗng hoặc khớp hết): in `(không có)`<br>- Hai sổ khác thứ tự: vẫn ra đúng kết quả và giữ nguyên thứ tự 2 sổ gốc. |
| 4. Đo so sánh hai giải pháp | Chọn `4` (`str`) | Bảng gồm `n` (1000, 2000, 4000), thời gian `giải pháp 1 (ms)` và `giải pháp 2 (ms)` kèm tỉ lệ `(x...)` so với n trước | Ko có input phụ, ko crash. |
| 5. Thoát | Chọn `5` (`str`) | `Đã lưu biên bản đối soát. Tạm biệt!` và thoát vòng lặp | - |
| Menu chính nhập sai | Chuỗi bất kỳ khác `1`..`5` (`str`) | - | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hỏi lại. |

## 2. Luồng chương trình

```text
Bắt đầu:
1. Khởi tạo system, bank = make_books()
2. Lặp vô hạn:
   - In menu chính (1..5)
   - Đọc lựa chọn choice (strip)
   - Nếu choice == "1": gọi summary(system), summary(bank) và in ra
   - Nếu choice == "2":
       + Hỏi chọn sổ (1: hệ thống, 2: ngân hàng). Nếu sai -> in "Lựa chọn không hợp lệ."
       + Nếu đúng -> nhập mã, số tiền; gọi add_tx(...). Nếu ValueError -> in "Lỗi: <msg>", ngược lại in thông báo đã thêm.
   - Nếu choice == "3":
       + Hỏi chọn giải pháp (1 hoặc 2). Nếu sai -> in "Lựa chọn không hợp lệ."
       + Nếu đúng -> gọi reconcile_v1 hoặc reconcile_v2, in 3 nhóm (rỗng thì "(không có)").
   - Nếu choice == "4": gọi benchmark((1000, 2000, 4000)) và in bảng + tỉ lệ tăng so với dòng trước.
   - Nếu choice == "5": in "Đã lưu biên bản đối soát. Tạm biệt!" và thoát vòng lặp.
   - Ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Hai giải pháp đối soát

### Giải pháp 1: So khớp tuần tự (hai vòng lặp lồng nhau)

- **Ý tưởng**: Duyệt từng giao dịch `[code, amt]` trong `system`, quét tuần tự toàn bộ `bank` để tìm mã trùng.
  - Nếu tìm thấy trong `bank`: so sánh số tiền, nếu khác thì đưa `(code, amt, bank_amt)` vào nhóm lệch tiền.
  - Nếu quét hết `bank` vẫn ko thấy: đưa `code` vào nhóm chỉ có ở hệ thống.
  - Làm tương tự ngược lại: duyệt từng giao dịch trong `bank`, quét `system`, nếu ko thấy thì đưa vào nhóm chỉ có ở ngân hàng.
  - Cuối cùng `sort()` cả 3 danh sách kết quả tăng dần theo mã. Ko sửa đổi `system`, `bank`.

- **Minh họa trên dữ liệu mẫu**:
  - `system`: `[VP1001, 150k], [VP1002, 2.3M], [VP1003, 89k], [VP1005, 560k], [VP1006, 1.2M]`
  - `bank`: `[VP1006, 1.2M], [VP1001, 150k], [VP1003, 98k], [VP1004, 45k], [VP1002, 2.3M]`
  - Lấy `VP1001` ở `system` -> quét `bank` từ đầu đến vị trí 2 thấy `VP1001` (150k == 150k -> khớp).
  - Lấy `VP1003` -> quét `bank` thấy ở vị trí 3 (89k != 98k -> lệch).
  - Lấy `VP1005` -> quét hết `bank` ko thấy -> chỉ có ở `system`.
  - Quét ngược từ `bank` sang `system`: thấy `VP1004` ko có trong `system` -> chỉ có ở `bank`.

- **Mã giả**:
```text
hàm reconcile_v1(system, bank):
    only_sys = []
    only_bank = []
    diff = []

    với mỗi [code, s_amt] trong system:
        found = False
        với mỗi [b_code, b_amt] trong bank:
            nếu b_code == code:
                found = True
                nếu s_amt != b_amt:
                    thêm (code, s_amt, b_amt) vào diff
                thoát vòng lặp trong
        nếu not found:
            thêm code vào only_sys

    với mỗi [b_code, _] trong bank:
        found = False
        với mỗi [s_code, _] trong system:
            nếu s_code == b_code:
                found = True
                thoát vòng lặp trong
        nếu not found:
            thêm b_code vào only_bank

    sắp xếp tăng dần only_sys, only_bank, diff (theo mã)
    trả về (only_sys, only_bank, diff)
```

### Giải pháp 2: Dùng bảng băm (`dict`) để tra cứu $O(1)$

- **Ý tưởng**: Tạo `dict` `bank_map` ánh xạ `mã -> số tiền` từ sổ `bank` (mất $O(m)$). Sau đó chỉ cần duyệt `system` đúng 1 lượt ($O(n)$):
  - Nếu mã có trong `bank_map`: so sánh tiền (khác thì thêm vào `diff`), đồng thời đánh dấu/xóa mã đó khỏi `bank_map` (xóa trên `bank_map` là dict mới tạo nên ko ảnh hưởng list `bank` gốc).
  - Nếu ko có trong `bank_map`: thêm vào `only_sys`.
  - Sau khi duyệt xong `system`, những mã còn sót lại trong `bank_map` chính là `only_bank`.
  - Cuối cùng `sort()` 3 danh sách kết quả tăng dần theo mã.

- **Minh họa trên dữ liệu mẫu**:
  - Tạo `bank_map = {"VP1006": 1200000, "VP1001": 150000, "VP1003": 98000, "VP1004": 45000, "VP1002": 2300000}`.
  - Duyệt `system`:
    - `VP1001` có trong `bank_map`, tiền khớp -> xóa `VP1001` khỏi `bank_map`.
    - `VP1002` có trong `bank_map`, tiền khớp -> xóa `VP1002`.
    - `VP1003` có trong `bank_map`, 89k != 98k -> thêm `("VP1003", 89000, 98000)` vào `diff`, xóa `VP1003`.
    - `VP1005` ko có trong `bank_map` -> thêm `"VP1005"` vào `only_sys`.
    - `VP1006` có trong `bank_map`, tiền khớp -> xóa `VP1006`.
  - Còn lại trong `bank_map`: `{"VP1004": 45000}` -> `only_bank = ["VP1004"]`.

- **Mã giả**:
```text
hàm reconcile_v2(system, bank):
    bank_map = {code: amt với [code, amt] trong bank}
    only_sys = []
    diff = []

    với mỗi [code, s_amt] trong system:
        nếu code trong bank_map:
            b_amt = bank_map.pop(code)
            nếu s_amt != b_amt:
                thêm (code, s_amt, b_amt) vào diff
        ngược lại:
            thêm code vào only_sys

    only_bank = danh sách khóa còn lại trong bank_map
    sắp xếp tăng dần only_sys, only_bank, diff (theo mã)
    trả về (only_sys, only_bank, diff)
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | $O(n^2)$ (gấp đôi $n$ thì thời gian tăng ~4 lần) | $O(n \log n)$ do sort kết quả (phần đối soát chỉ $O(n)$, gấp đôi $n$ tăng ~2 lần) |
| Bộ nhớ phụ | $O(k)$ cho 3 list kết quả, gần như ko tốn thêm bộ nhớ | $O(n)$ để lưu `bank_map` (dict) |
| Độ dễ đọc | Dễ hiểu trực giác (giống cách dò bằng tay), nhưng 2 vòng lồng nhau hơi dài | Rất gọn, rõ ý nghĩa từng bước |
| Dễ bảo trì | Trung bình (logic lặp lại 2 lần cho 2 chiều) | Cao, dễ mở rộng thêm điều kiện kiểm tra |
| Phù hợp ngày sale | Ko phù hợp: 100.000 gd có thể mất hàng chục giây đến vài phút, trễ giờ chốt sổ | Rất phù hợp: xử lý 100.000 gd dưới 2 giây (thực tế thường vài chục ms) |

Phiên bản Python, máy đo: Python 3.11.9 (Windows)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 69.2 | 0.2 |
| 2.000 | 334.4 (x4.8) | 0.8 (x3.3) |
| 4.000 | 1165.8 (x3.5) | 1.7 (x2.3) |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho ngày sale. Dù tốn thêm một ít bộ nhớ $O(n)$ cho `dict` (với 100.000 giao dịch chỉ tốn vài MB RAM, hoàn toàn chấp nhận đc), nhưng tốc độ cải thiện từ $O(n^2)$ xuống $O(n \log n)$ giúp hệ thống đối soát xong trong tích tắc (< 2 giây), đảm bảo ko bị quá giờ chốt sổ cuối ngày.
