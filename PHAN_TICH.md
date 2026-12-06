# Phân tích lỗi: `Route.insert` trong tính năng "Nhiều điểm dừng"

Lộ trình lưu bằng mảng động: `_data` là list có sức chứa `_capacity`, trong đó `_size` ô đầu là điểm dừng thật. Sau 3 lần `append` (sức chứa 1, rồi 2, rồi 4):

```
_data = ['Đón khách', 'Bến Thành', 'Sân bay', None]    _capacity = 4    _size = 3
```

## 1. Chạy tay lần chèn "Chợ Lớn" vào chỉ số 1 của mã cũ

Mã cũ: `for j in range(index, size): data[j + 1] = data[j]`, tức là `j` đi **từ index lên cuối** (đi từ đầu tới).

| Bước | `j` | Thao tác | `_data` sau bước |
|---|---|---|---|
| Trước | | | `[Đón khách, Bến Thành, Sân bay, None]` |
| Vòng 1 | 1 | `data[2] = data[1]` | `[Đón khách, Bến Thành, Bến Thành, None]` |
| Vòng 2 | 2 | `data[3] = data[2]` | `[Đón khách, Bến Thành, Bến Thành, Bến Thành]` |
| Đặt điểm mới | | `data[1] = "Chợ Lớn"` | `[Đón khách, Chợ Lớn, Bến Thành, Bến Thành]` |

**Vòng 1 làm mất "Sân bay"**: `data[2] = data[1]` ghi đè ô 2 (đang giữ "Sân bay") trong khi "Sân bay" chưa kịp dịch sang ô 3. Sang vòng 2, ô 2 đã là "Bến Thành" nên "Bến Thành" được chép thêm một lần nữa vào ô 3. Kết quả: "Sân bay" biến mất và "Bến Thành" xuất hiện hai lần, đúng như khách phản ánh.

## 2. Viết lại vòng dịch theo đúng chiều và chạy tay lại

```python
for j in range(self._size, index, -1):     # j từ size xuống index + 1
    self._data[j] = self._data[j - 1]
    self.moves += 1
```

Phải đi **từ cuối về đầu** để mỗi phần tử được chép đi trước khi ô của nó bị ghi đè. Chạy lại với `index = 1`, `size = 3`:

| Bước | `j` | Thao tác | `_data` sau bước |
|---|---|---|---|
| Trước | | | `[Đón khách, Bến Thành, Sân bay, None]` |
| Vòng 1 | 3 | `data[3] = data[2]` | `[Đón khách, Bến Thành, Sân bay, Sân bay]` |
| Vòng 2 | 2 | `data[2] = data[1]` | `[Đón khách, Bến Thành, Bến Thành, Sân bay]` |
| Đặt điểm mới | | `data[1] = "Chợ Lớn"` | `[Đón khách, Chợ Lớn, Bến Thành, Sân bay]` |

Số lần dịch là **2** = `size - index` = 3 - 1, khớp `dịch: 2` trong kết quả đúng của đề. Ô cuối (ô 3) được ghi bởi vòng đầu tiên, và ở mỗi bước ô bị ghi đè đều đã được chép sang ô bên phải.

## 3. Vì sao lần chèn thứ hai báo `IndexError`?

Sau lần chèn đầu: `_size = 4` và `_capacity = 4`, nghĩa là mảng đã **đầy**. Mã cũ không kiểm tra điều đó, nên khi chèn tiếp thì vòng dịch gán `data[j + 1]` với `j + 1 = 4`, chỉ số 4 vượt quá list có 4 ô (chỉ số 0 đến 3), gây `IndexError: list assignment index out of range`.

Sửa: trước khi ghi vào ô `size`, nếu `size == capacity` thì gọi `_resize(2 * capacity)` để mở rộng gấp đôi.

## 4. Mã cũ xử lý chỉ số âm thế nào?

Mã cũ chỉ cắt `index > size` (chèn cuối), **không xử lý chỉ số âm**. Với `index = -1` vòng lặp là `range(-1, size)`:

- `j = -1`: `data[0] = data[-1]`, ghi đè ngay điểm đầu bằng điểm cuối (Python hiểu `data[-1]` là ô cuối của list `_data`).
- Cứ thế dịch lung tung, và đến `j = 3` thì `data[4]` gây `IndexError`. Mình chạy thử: `_data` lúc báo lỗi đã bị hỏng thành `[Bến Thành, Bến Thành, Bến Thành, Bến Thành]`, tức là lộ trình mất cả các điểm đầu.

**Theo đặc tả:** `index = -1` thành chỉ số `len - 1` (chèn trước điểm cuối). Với lộ trình 4 điểm, đó là chỉ số 3, đẩy "Sân bay" sang chỉ số 4.

**Với `index = -99`:** nhỏ hơn `-len` nên phải chèn đầu (chỉ số 0). Mã cũ chạy `range(-99, size)`, gặp `IndexError` ngay (`data[-98]` ngoài phạm vi list).

Cách sửa: nếu `index < 0` thì `index += size`; nếu vẫn còn âm thì đặt `index = 0`.

## 5. Số tham chiếu phải dịch và Big-O

`insert` vào chỉ số i của n phần tử dịch **n - i** tham chiếu. Với lộ trình 6 điểm (đã đo bằng chương trình):

| Chèn vào chỉ số | Số tham chiếu phải dịch | Công thức |
|---|---|---|
| 0 (đầu) | 6 | 6 - 0 |
| 2 | 4 | 6 - 2 |
| 6 = len (cuối) | 0 | 6 - 6 |

**Big-O của `insert`:**
- **Trường hợp xấu nhất: O(n)**, khi chèn vào đầu (phải dịch cả n phần tử). Nếu mảng đầy thì còn phải sao chép n phần tử khi mở rộng, vẫn là O(n).
- **Trường hợp tốt nhất: O(1)**, khi chèn vào cuối và còn chỗ trống (không dịch gì cả).
- Chèn vào cuối nhiều lần có chi phí trung bình O(1) trên mỗi lần (giống `append`), vì mỗi lần mở rộng gấp đôi chỉ xảy ra thỉnh thoảng.

## 6. Bốn bộ dữ liệu thử

Kết quả mong đợi tính tay trước khi chạy; kết quả chạy thật trùng với mong đợi (có trong `test_lo_trinh.py`).

| # | Tình huống | Thao tác | Kết quả mong đợi |
|---|---|---|---|
| 1 | Lộ trình rỗng | `insert(0, "A")`, và cả `insert(5, "A")`, `insert(-3, "A")` | `['A']` (mọi chỉ số đều ra một điểm duy nhất), 0 lần dịch |
| 2 | Chèn khi đầy | Lộ trình `A B C D` (sức chứa 4, đầy), `insert(2, "X")` | `['A','B','X','C','D']`, sức chứa thành 8, sao chép 4 phần tử khi mở rộng, dịch 2 lần, không `IndexError` |
| 3 | Chỉ số âm | Lộ trình `A B C`: `insert(-1, "X")`, rồi `insert(-99, "Y")` | `['A','B','X','C']`, rồi `['Y','A','B','X','C']` |
| 4 | Chỉ số vượt | Lộ trình `A B C`, `insert(99, "X")` | `['A','B','C','X']`, 0 lần dịch |

Ngoài bốn bộ trên, test thứ 4 còn đối chiếu `Route.insert` với `list.insert` của Python trên 300 thao tác ngẫu nhiên (chỉ số từ -12 đến 12), và luôn cho cùng kết quả (`list.insert` chỉ dùng trong test để đối chiếu, không dùng trong bài làm).
