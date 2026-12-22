# Phân tích và thiết kế — Điều phối đơn Lazada

## 1. Input/Output

`priority_rank(label)` nhận chuỗi nhãn, bỏ khoảng trắng đầu/cuối và không phân biệt hoa thường. Hàm trả `0` cho Hỏa tốc, `1` cho Nhanh, `2` cho Tiêu chuẩn; nhãn khác hoặc không phải chuỗi trả `-1`.

`time_to_minutes(text)` nhận chuỗi đúng dạng `HH:MM`, trả số phút từ 00:00. Chỉ chấp nhận đúng hai chữ số, giờ 00–23 và phút 00–59; `8:05`, `24:00`, `07:60`, `ab:cd` trả `-1`.

`dispatch_order(orders)` nhận list tuple `(mã, mức ưu tiên, giờ)`, trả các dòng đơn hợp lệ đã xếp rồi các dòng bỏ qua theo thứ tự nhận. Mức ưu tiên hợp lệ được in chính tả chuẩn. Hàm không sửa list nguồn. Nếu rỗng, kết quả là `['Không có đơn']`.

Kiểm tra ưu tiên được thực hiện trước giờ. Đơn sai ưu tiên được báo `Bỏ qua <mã>: mức ưu tiên '<giá trị>' không hợp lệ`; đơn có ưu tiên đúng nhưng giờ sai được báo `Bỏ qua <mã>: giờ '<giá trị>' không hợp lệ`.

## 2. Khóa so sánh và mã giả

Mỗi đơn hợp lệ được đổi thành khóa `(hạng_ưu_tiên, số_phút, mã_đơn)`. So sánh tuple từ trái sang phải thực hiện đủ ba quy tắc: hạng nhỏ hơn, giờ sớm hơn, rồi mã chuỗi nhỏ hơn.

```text
valid = []; skipped = []
for order in orders:
    rank = priority_rank(order.priority)
    nếu rank == -1: ghi lỗi ưu tiên; tiếp tục
    minutes = time_to_minutes(order.time)
    nếu minutes == -1: ghi lỗi giờ; tiếp tục
    thêm (rank, minutes, order.code, ...) vào valid
insertion_sort(valid, theo khóa)
trả dòng valid nối với skipped
```

## 3. Chọn thuật toán

Bẫy 5 có `n = 5.003`, gồm 5.000 đơn Tiêu chuẩn đã đúng thứ tự và 3 đơn Hỏa tốc nhỏ hơn ở cuối.

| Thuật toán | Ước lượng phép so sánh | Nhận xét |
|---|---:|---|
| Selection sort | `n(n-1)/2 = 12.512.503` | Luôn quét phần còn lại, không tận dụng dữ liệu đã gần đúng |
| Bubble sort có cờ dừng | Khoảng 15.000 cho ba phần tử mới, nhưng cần các lượt quét toàn dãy | Có thể dùng nhưng không trực tiếp bằng Insertion |
| Insertion sort | Khoảng `5.000 + 5.001 + 5.002`, xấp xỉ 15.000 | Chỉ dịch vùng bị ảnh hưởng, phù hợp nhất |

Chọn **Insertion sort**. Mỗi đơn mới ở cuối được chèn về vị trí đúng, còn phần lớn list đã xếp không bị làm lại. Bubble sort có cờ dừng sớm vẫn phải quét gần toàn bộ dãy cho từng phần tử nhỏ ở cuối, nên không có lợi thế bằng Insertion trong dữ liệu này.

## 4. Các bước và lưu đồ

- **B1:** Nếu rỗng, trả `['Không có đơn']`.
- **B2:** Tạo `valid_orders` và `skipped_orders` cục bộ.
- **B3:** Duyệt đơn theo thứ tự nhận.
- **B4:** Kiểm tra ưu tiên; sai thì ghi lỗi và sang đơn tiếp.
- **B5:** Kiểm tra giờ; sai thì ghi lỗi và sang đơn tiếp.
- **B6:** Tạo khóa `(rank, minutes, code)` và thêm đơn hợp lệ.
- **B7:** Insertion sort các đơn hợp lệ theo khóa.
- **B8:** Định dạng đơn hợp lệ, nối thông báo bỏ qua và trả kết quả.

```text
Bắt đầu → rỗng? --có--> ["Không có đơn"]
             --không--> duyệt đơn
                 ↓
       ưu tiên sai? --có--> ghi lỗi → đơn tiếp
                 --không--> giờ sai? --có--> ghi lỗi → đơn tiếp
                                --không--> thêm khóa
                                              ↓
                                   còn đơn? → quay lại
                                              ↓ hết
                           Insertion sort → định dạng → kết thúc
```

## 5. Chạy tay kịch bản mẫu

List hợp lệ sau từng lượt nhận lần lượt là:

1. `LZ1001`
2. `LZ1002, LZ1001`
3. `LZ1003, LZ1002, LZ1001`
4. `LZ1003, LZ1004, LZ1002, LZ1001`
5. `LZ1003, LZ1004, LZ1002, LZ1001` — LZ1005 bị bỏ qua.
6. `LZ1003, LZ1006, LZ1004, LZ1002, LZ1001`
7. Không đổi — LZ1007 bị bỏ qua.
8. `LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001`.

Kết quả chạy `python dieu_phoi.py` đúng phần mẫu trong đề, gồm 6 dòng hợp lệ, 2 dòng bỏ qua và `['Không có đơn']`.

## 6. Bộ dữ liệu thử

| Dữ liệu | Mong đợi | Chạy thật |
|---|---|---|
| `[]` | `['Không có đơn']` | Đúng |
| `[('A', ' hỏa tốc ', '08:40')]` | `A | Hỏa tốc | 08:40` | Đúng |
| `[('A', 'Siêu tốc', '08:00')]` | Bỏ qua lỗi mức ưu tiên | Đúng |
| Giờ `8:05`, `24:00`, `07:60` | Bỏ qua lỗi giờ | Đúng |
| Ba Hỏa tốc cùng `08:40`, mã lộn xộn | Mã tăng dần | Đúng |
| 5.000 đơn đúng + 3 Hỏa tốc cuối | Ba Hỏa tốc lên đầu, dưới 1 giây | Đúng với Insertion sort |

## 7. Độ phức tạp

Gọi `m` là số đơn nhận vào và `n` là số đơn hợp lệ. Lọc dữ liệu là O(m). Insertion sort tốt nhất O(n) khi đã đúng thứ tự, xấu nhất O(n²) khi ngược thứ tự. Vì vậy tổng thời gian là O(m + n) tốt nhất và O(m + n²) xấu nhất. Hai list kết quả cục bộ cùng các khóa dùng O(m) bộ nhớ phụ. List nguồn không bị sửa.
