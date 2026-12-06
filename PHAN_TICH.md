# Phân tích và thiết kế: Shopee Shake Players CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / dữ liệu sai |
|---|---|---|---|
| 1. Ghi lượt tham gia | `turns`: list số nguyên; `text`: chuỗi người dùng nhập | Thêm mã vào cuối `turns`, trả về mã dạng `int`; CLI in `Đã ghi lượt của XXXXXX. Tổng N lượt.` | Chấp nhận `0`, `999999`, `000003` (lưu thành số `3`) và khoảng trắng đầu/cuối. Chuỗi rỗng, chữ, số âm, lớn hơn `999999` đều báo `ValueError("Mã người dùng phải là số từ 0 đến 999999")`; CLI in thêm tiền tố `Lỗi: `. |
| 2. Danh sách người chơi | `turns`: list mã theo thời gian; lựa chọn giải pháp `1` hoặc `2` | Trả về list mỗi mã một lần, theo lần xuất hiện đầu tiên. CLI in `<k> người chơi: ` và tối đa 10 mã đầu, mỗi mã định dạng đủ 6 chữ số. | List rỗng cho kết quả `[]` và CLI in `0 người chơi: `. Mã `0` hiển thị `000000`; mã `3` hiển thị `000003`. Lựa chọn menu phụ khác `1`, `2` in `Lựa chọn không hợp lệ.` |
| 3. Số lượt của một người | `turns`: list mã; mã người dùng nhập | Trả về số lần mã xuất hiện; CLI in `XXXXXX đã lắc N lượt.` | Mã hợp lệ nhưng không xuất hiện trả về `0`. Mã nhập sai dùng cùng thông báo `Mã người dùng phải là số từ 0 đến 999999` và CLI thêm `Lỗi: `. Chức năng này không thêm lượt mới vào danh sách. |
| 4. Đo hai giải pháp | Danh sách kích thước `sizes`, số lần đo `number` | Trả về list bộ `(n, ms_v1, ms_v2)`; CLI in tiêu đề và thời gian mili giây, làm tròn 1 chữ số thập phân. | Dùng dữ liệu lớn giả lập; việc đo không thay đổi danh sách lượt đầu vào. |
| 5. Thoát | Lựa chọn `5` | In `Đã khóa minigame. Tạm biệt!` và kết thúc vòng lặp. | Lựa chọn menu chính không phải `1`–`5` (kể cả chữ, rỗng) in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu. |

### Các bẫy dữ liệu cần xử lý

- **Giữ thứ tự lượt đầu:** với 8 lượt mẫu, `100245` xuất hiện ở các vị trí 1, 3, 6 nhưng chỉ được đưa vào kết quả ở lần đầu tiên.
- **Mã biên và số 0 ở đầu:** miền hợp lệ là từ `0` đến `999999`. Chuỗi `000003` được chuyển thành số nguyên `3`, khi in thì định dạng `:06d` để thành `000003`.
- **Danh sách rỗng:** cả `unique_v1([])` và `unique_v2([])` trả về list rỗng.
- **Dữ liệu lớn:** `unique_v2` duyệt lượt đầu vào một lần và dùng mảng đánh dấu kích thước cố định theo miền mã.
- **Nhập sai:** kiểm tra chuỗi rỗng, chữ, số âm, vượt giới hạn; không để lỗi làm dừng chương trình.

## 2. Luồng chương trình

1. Khởi tạo `turns = make_turns()` (dữ liệu mẫu là bản sao, không làm thay đổi `SAMPLE`).
2. In menu chính và nhận lựa chọn.
3. Nếu chọn **1**, đọc mã, kiểm tra bằng `add_turn`; hợp lệ thì thêm vào cuối danh sách và in tổng số lượt.
4. Nếu chọn **2**, in menu phụ. Chọn 1 gọi `unique_v1`, chọn 2 gọi `unique_v2`; lựa chọn khác báo lỗi. In tổng số người chơi và tối đa 10 mã đầu.
5. Nếu chọn **3**, kiểm tra mã trên một list tạm để không thêm lượt; gọi `count_turns` và in số lượt.
6. Nếu chọn **4**, gọi `benchmark((2000, 4000, 8000))` và in bảng.
7. Nếu chọn **5**, in lời chào kết thúc và `break`. Lựa chọn khác báo lỗi rồi quay lại menu.

## 3. Hai giải pháp lọc người chơi

Dữ liệu đầu vào 8 lượt:

```text
Chỉ số lượt:  1       2       3       4       5       6       7       8
Mã:         100245  532001  100245  777777  532001  100245  000003  888120
```

Kết quả của cả hai cách:

```text
100245 -> thêm
532001 -> thêm
100245 -> bỏ qua (đã gặp)
777777 -> thêm
532001 -> bỏ qua (đã gặp)
100245 -> bỏ qua (đã gặp)
000003 -> thêm
888120 -> thêm

Kết quả: [100245, 532001, 777777, 3, 888120]
```

### Giải pháp 1 — Dò list kết quả

**Ý tưởng:** duyệt từng lượt. Dùng phép `user not in players` để dò xem mã đã nằm trong list kết quả chưa. Chỉ thêm nếu chưa có.

**Mã giả:**

```text
players = []
duyệt từng user trong turns:
    nếu user chưa nằm trong players:
        thêm user vào players
trả về players
```

**Độ phức tạp:** nếu có `n` lượt và tất cả đều là người chơi khác nhau, lần kiểm tra thứ nhất dò 0 phần tử, lần thứ hai dò 1, ... lần cuối dò `n-1` phần tử. Tổng số phần tử cần xét trong trường hợp xấu nhất là:

`0 + 1 + ... + (n-1) = n(n-1)/2`

Vì vậy thời gian xấu nhất là **O(n²)**; bộ nhớ phụ cho list kết quả tối đa **O(n)**. Cách này dễ đọc nhưng chậm khi số người chơi khác nhau tăng.

### Giải pháp 2 — List đánh dấu theo mã người dùng

**Ý tưởng:** đề bài giới hạn mã người dùng là số nguyên từ `0` đến `999999`. Ta tạo `seen` có đúng `1.000.000` phần tử, ban đầu đều là `False`. Mã người dùng chính là chỉ số trong list này:
- `seen[user] == False`: đây là lần đầu gặp mã; đổi thành `True` và thêm mã vào `players`.
- `seen[user] == True`: mã đã xuất hiện; bỏ qua.

Ví dụ: khi gặp `100245`, kiểm tra `seen[100245]`; nếu chưa đánh dấu thì đánh dấu và thêm `100245`. Lần gặp tiếp theo, `seen[100245]` đã là `True` nên không thêm nữa.

**Mã giả:**

```text
seen = list gồm 1.000.000 giá trị False
players = []
duyệt từng user trong turns:
    nếu seen[user] là False:
        seen[user] = True
        thêm user vào players
trả về players
```

**Độ phức tạp:** tạo mảng đánh dấu tốn O(1.000.000); duyệt `n` lượt tốn O(n), mỗi lần truy cập theo index là O(1). Tổng thời gian **O(n + 1.000.000)**, với miền mã cố định có thể xem là tuyến tính theo số lượt. Bộ nhớ phụ của mảng đánh dấu là O(1.000.000), ngoài list kết quả O(k), trong đó `k` là số người chơi khác nhau.

Giải pháp 2 dựa vào **miền giá trị mã người dùng đã biết và liên tục** (0–999999), không cần `dict` hoặc `set`. Vì duyệt `turns` theo thứ tự ban đầu và chỉ thêm ở lần đầu, thứ tự người chơi được giữ nguyên. Không sắp xếp hoặc sửa `turns`.

## 4. So sánh

| Tiêu chí | Giải pháp 1: dò list | Giải pháp 2: list đánh dấu |
|---|---|---|
| Tốc độ | O(n²) trong trường hợp xấu nhất; số phép dò tăng nhanh khi nhiều người chơi khác nhau. | O(n + M), với M = 1.000.000; mỗi lượt kiểm tra index O(1). |
| Bộ nhớ phụ | O(k), chỉ cần list kết quả. | O(M) cho `seen` và O(k) cho kết quả; đổi lại nhanh hơn. |
| Độ dễ đọc | Rất dễ hiểu, gần với cách kiểm tra thủ công. | Cần hiểu quan hệ giữa mã người dùng và index, nhưng thao tác vẫn đơn giản. |
| Dễ bảo trì | Dễ thay đổi, không phụ thuộc miền mã cố định. | Nếu miền mã thay đổi phải đổi kích thước mảng hoặc cách đánh dấu. |
| Phù hợp bối cảnh | Phù hợp dữ liệu nhỏ, không phù hợp hàng trăm nghìn lượt khi có nhiều người chơi khác nhau. | Phù hợp yêu cầu hiện tại vì mã có miền cố định 0–999999 và cần xử lý 300.000 lượt nhanh. |

### Số đo benchmark trên máy chạy bài

- Python: **3.13.5**
- Môi trường đo: Linux x86_64.
- Mỗi giải pháp chạy một lần trên cùng dữ liệu được tạo bởi `make_big_turns(n)`. Số đo có thể khác theo máy và tải hệ thống.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 2.000 | 6.4 | 3.1 |
| 4.000 | 25.3 | 2.7 |
| 8.000 | 100.7 | 2.8 |

Kết quả cho thấy khi tăng gấp đôi số lượt, thời gian giải pháp 1 tăng mạnh; giải pháp 2 gần như ổn định ở các kích thước này vì chi phí tạo mảng `seen` một triệu phần tử chiếm phần lớn thời gian.

### Ước lượng bộ nhớ bằng `sys.getsizeof`

Với `seen = [False] * 1_000_000`, kết quả đo:

```python
sys.getsizeof(seen) == 8000056
```

Tương đương khoảng **8.000.056 byte (xấp xỉ 7,63 MiB)** cho list chứa các tham chiếu. Các phần tử `False` là tham chiếu tới đối tượng bool dùng chung, không phải một triệu đối tượng bool riêng biệt. Con số trên chưa tính list `players` và các đối tượng số nguyên trong kết quả.

### Kiểm tra dữ liệu lớn

Trên cùng môi trường, `unique_v2(make_big_turns(300000))` chạy khoảng **0,123 giây** trong một lần đo, nhỏ hơn yêu cầu 1 giây. Thời gian thực tế phụ thuộc máy chạy.

### Lựa chọn

Chọn **giải pháp 2** cho chức năng lọc chính khi vận hành minigame. Dù tốn khoảng 7,63 MiB cho mảng đánh dấu, bộ nhớ này có giới hạn và dự đoán được vì miền mã chỉ có một triệu giá trị. Đổi lại, giải pháp đạt yêu cầu 300.000 lượt trong 1 giây và không dùng `dict`, `set`. Giải pháp 1 vẫn được giữ lại trong chương trình để minh họa, đối chiếu và đo hiệu năng.
