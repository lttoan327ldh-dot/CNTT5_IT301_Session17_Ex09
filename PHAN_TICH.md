# PHÂN TÍCH BÀI 9 – BẢNG XẾP HẠNG SHOP LAZADA

## 1. Phân tích Input / Output

### `add(code, rating)`

- **Input:** `code` là chuỗi mã shop; `rating` là số nguyên hoặc số thực trong đoạn `[0, 5]`.
- **Thứ tự kiểm tra:** chuẩn hóa mã bằng `normalize`; kiểm tra mã bằng `is_valid_code`; kiểm tra điểm; cuối cùng mới kiểm tra mã đã tồn tại.
- **Output:**
  - Thành công: chuỗi `Đã thêm SL101: 4.6 sao`.
  - Mã sai định dạng: `Mã không hợp lệ: SL1A4`.
  - Điểm ngoài `[0, 5]` hoặc không phải số: `Điểm không hợp lệ: 5.3`.
  - Mã đã tồn tại sau chuẩn hóa: `Shop đã có: SL101`.
- **Bẫy liên quan:** mã có khoảng trắng/chữ thường; mã sai độ dài/ký tự; điểm âm hoặc lớn hơn 5; hai shop bằng điểm phải xếp theo mã.

### `update(code, rating)`

- **Input:** `code` là chuỗi; `rating` là số trong `[0, 5]`.
- **Thứ tự kiểm tra:** kiểm tra điểm trước; sau đó chuẩn hóa mã và tra cứu shop.
- **Output:**
  - Thành công: `Đã cập nhật SL105: 3.8 -> 4.95 sao`.
  - Điểm sai: `Điểm không hợp lệ: 7`.
  - Không tìm thấy: `Không có shop SL999`.
- **Bẫy liên quan:** cập nhật điểm lên cao hoặc xuống thấp làm đổi hạng; cập nhật điểm sai không được làm thay đổi bảng; shop không được xuất hiện hai lần và tổng số shop không đổi.

### `top(k)`

- **Input:** `k` là số nguyên chỉ số lượng shop muốn lấy.
- **Output:** list các chuỗi theo mẫu `1. SL102 4.9 sao`. Nếu `k <= 0`, trả `[]`; nếu `k` lớn hơn số shop thì trả toàn bộ bảng.
- **Bẫy liên quan:** bảng rỗng, `k = 0`, `k` âm và `k` lớn hơn số shop.

### `rank_of(code)`

- **Input:** chuỗi mã shop; mã được chuẩn hóa trước khi tra cứu.
- **Output:** `SL103 đứng thứ 2/4`, trong đó tử số là hạng bắt đầu từ 1 và mẫu số là tổng số shop. Nếu không có shop: `Không có shop SL777`.
- **Bẫy liên quan:** mã thường/chữ hoa và khoảng trắng phải đại diện cùng một shop; mã không tồn tại phải được báo đúng.

## 2. Thiết kế cấu trúc dữ liệu

Sử dụng hai cấu trúc:

1. `self._shops`: list các tuple `(code, rating)`, luôn được duy trì theo thứ tự:
   - Điểm giảm dần.
   - Nếu bằng điểm, mã tăng dần theo thứ tự từ điển.
2. `self._by_code`: dictionary ánh xạ `code -> rating`, dùng để kiểm tra shop trùng và lấy điểm cũ trung bình O(1).

List phù hợp để lấy các shop đầu bảng nhanh và duy trì thứ tự. Dictionary giúp kiểm tra trùng nhanh thay vì phải duyệt toàn bộ list. Khi cập nhật, vẫn cần tìm vị trí shop trong list để loại bản ghi cũ; thao tác này O(n).

### Quy tắc so sánh

Cặp A đứng trước cặp B khi:
- Điểm A lớn hơn điểm B; hoặc
- Hai điểm bằng nhau và mã A nhỏ hơn mã B.

Mã giả:

```text
COMES_BEFORE(A, B):
    IF A.rating != B.rating:
        RETURN A.rating > B.rating
    RETURN A.code < B.code
```

Hàm `_comes_before()` triển khai đúng quy tắc trên. Khi tìm vị trí chèn, Binary Search tìm vị trí đầu tiên mà shop mới cần đứng trước. Nếu shop cũ cùng điểm nhưng mã nhỏ hơn, shop cũ vẫn đứng trước shop mới.

## 3. Giải thuật `update` và lưu đồ

Các bước:

- **B1:** Kiểm tra `rating` có phải số hợp lệ trong `[0, 5]` không. Nếu sai, trả thông báo và dừng.
- **B2:** Chuẩn hóa `code` bằng `normalize`.
- **B3:** Tra `code` trong dictionary `_by_code`. Nếu không tồn tại, trả `Không có shop ...`.
- **B4:** Lấy điểm cũ từ dictionary để tạo thông báo.
- **B5:** Duyệt list `_shops` tìm vị trí shop có mã tương ứng.
- **B6:** Xóa shop cũ khỏi list.
- **B7:** Dùng Binary Search tìm vị trí mới theo điểm và mã.
- **B8:** Dịch các phần tử sang phải bằng vòng lặp, đặt shop vào vị trí mới.
- **B9:** Cập nhật điểm trong dictionary và trả thông báo.

### Vì sao phải bỏ shop cũ trước khi chèn lại?

Nếu chỉ chèn bản ghi mới mà không xóa bản ghi cũ, một mã shop sẽ xuất hiện hai lần. Điều này làm sai số lượng shop, sai hạng và có thể khiến shop khác mất vị trí. Xóa bản ghi cũ trước rồi mới chèn lại bảo đảm mỗi mã chỉ có một bản ghi. Điểm cũ được lưu trước khi xóa để tạo thông báo cập nhật.

### Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu update]) --> B{Điểm hợp lệ?}
    B -- Không --> C[Trả thông báo điểm không hợp lệ]
    B -- Có --> D[Chuẩn hóa mã shop]
    D --> E{Mã có trong dictionary?}
    E -- Không --> F[Trả thông báo không có shop]
    E -- Có --> G[Lưu điểm cũ]
    G --> H[Tìm vị trí shop trong list]
    H --> I[Xóa shop cũ khỏi list]
    I --> J[Binary Search vị trí mới]
    J --> K[Dịch phần tử và chèn shop]
    K --> L[Cập nhật dictionary]
    L --> M[Trả thông báo cập nhật]
    C --> N([Kết thúc])
    F --> N
    M --> N
```

## 4. Chạy tay 7 lệnh `add` của kịch bản

Bảng dưới đây chỉ ghi trạng thái sau lệnh thêm thành công. Các lệnh sai mã, sai điểm hoặc trùng không làm thay đổi bảng.

| Lệnh | Kết quả | Bảng sau lệnh |
|---|---|---|
| `add("SL101", 4.6)` | Thành công | `SL101(4.6)` |
| `add("SL102", 4.9)` | Thành công | `SL102(4.9), SL101(4.6)` |
| `add(" sl103 ", 4.6)` | Thành công, chuẩn hóa thành `SL103` | `SL102(4.9), SL101(4.6), SL103(4.6)` |
| `add("SL1A4", 4.0)` | Mã không hợp lệ | Không đổi |
| `add("SL104", 5.3)` | Điểm không hợp lệ | Không đổi |
| `add("SL101", 3.0)` | Shop đã có | Không đổi |
| `add("SL105", 3.8)` | Thành công | `SL102(4.9), SL101(4.6), SL103(4.6), SL105(3.8)` |

Ở hai shop cùng 4.6 sao, `SL101` đứng trước `SL103` vì mã `SL101` nhỏ hơn.

## 5. Bộ dữ liệu thử và kết quả

Các kết quả mong đợi được xác định theo quy tắc nghiệp vụ trước khi đối chiếu với chương trình.

| # | Đầu vào / thao tác | Bẫy | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | `add(" sl103 ", 4.6)` | Mã khác kiểu | `Đã thêm SL103: 4.6 sao`; mã lưu là `SL103` | Khớp |
| 2 | `add("SL10", 4.0)` và `add("SL1001", 4.0)` | Mã sai độ dài | Cả hai trả `Mã không hợp lệ` | Khớp |
| 3 | Thêm lần lượt `SL109`, `SL101`, `SL105`, cùng 4.6 | Cùng điểm | Bảng: `SL101, SL105, SL109` | Khớp |
| 4 | `add("SL110", -0.1)`; `update("SL101", 5.1)` | Điểm ngoài khoảng | Hai thao tác bị từ chối; bảng không đổi | Khớp |
| 5 | Tạo `SL101:4.6`, `SL102:4.9`, `SL103:3.0`; cập nhật `SL103:5.0` | Đổi hạng lên đầu | `SL103` đứng 1/3, chỉ xuất hiện một lần | Khớp |
| 6 | Với bảng trên, cập nhật `SL102:1.0` | Đổi hạng xuống cuối | `SL102` đứng cuối; tổng số shop vẫn là 3 | Khớp |
| 7 | 1.000 shop, 2.000 lần cập nhật ngẫu nhiên | Dữ liệu lớn | Hoàn thành dưới 3 giây; top 5 đúng thứ tự; tổng 1.000 shop | Khớp với test tự động |

Ngoài các trường hợp trên, 6 test gốc kiểm tra thông báo, thứ tự, mã/điểm/trùng, đồng điểm, cập nhật đổi hạng, `k` biên và dữ liệu lớn.

## 6. Độ phức tạp

Gọi `n` là số shop, `k` là số shop yêu cầu lấy ở `top`.

| Phương thức | Thời gian | Bộ nhớ phụ | Lý do |
|---|---:|---:|---|
| `add` | O(n) | O(1) ngoài dữ liệu lưu | Dictionary kiểm tra trùng trung bình O(1); Binary Search O(log n); dịch list tối đa n phần tử |
| `update` | O(n) | O(1) ngoài dữ liệu lưu | Tra dictionary O(1); tìm vị trí cũ O(n); xóa và dịch/chèn O(n) |
| `top` | O(min(k,n)) | O(min(k,n)) | Chỉ duyệt và tạo chuỗi cho phần đầu bảng cần trả về |
| `rank_of` | O(n) | O(1) | Duyệt list đến khi gặp mã shop |

Hai cấu trúc `_shops` và `_by_code` chiếm O(n) bộ nhớ để lưu dữ liệu. Đây là bộ nhớ lưu trữ chính, không tính vào bộ nhớ phụ của từng thao tác.

## 7. So sánh với việc sắp xếp lại toàn bộ bảng

Nếu sau mỗi lần cập nhật phải chạy lại Insertion Sort trên toàn bộ bảng, trường hợp xấu có thể cần O(n²) phép so sánh/dịch chuyển cho một lần cập nhật.

Giải pháp hiện tại:
- Tìm vị trí mới bằng Binary Search: O(log n) phép so sánh.
- Chỉ dịch đoạn phần tử nằm sau vị trí chèn: tối đa O(n) lần dịch.
- Chỉ tìm và loại shop cũ, không sắp xếp lại các shop còn lại.

Vì vậy, `update` có độ phức tạp O(n), tốt hơn O(n²) trong trường hợp xấu của việc sắp xếp lại toàn bộ bảng. Đổi lại, list vẫn phải dịch phần tử vì list lưu các shop liên tiếp trong bộ nhớ.

## 8. Kết luận

Giải pháp kết hợp list đã xếp và dictionary tra cứu mã đáp ứng các yêu cầu:
- Bảng luôn theo điểm giảm dần, mã tăng dần khi bằng điểm.
- Chuẩn hóa mã trước khi kiểm tra/tra cứu.
- Kiểm tra đầu vào đúng thứ tự nghiệp vụ.
- Cập nhật bằng cách xóa bản ghi cũ rồi chèn lại đúng vị trí.
- Không dùng `sort()`, `sorted()` hoặc `insert()` cho bảng xếp hạng.
- `top(k)` và `rank_of(code)` xử lý đúng các trường hợp biên.
