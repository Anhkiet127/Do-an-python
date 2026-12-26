# Từ điển dữ liệu — bảng hợp nhất Olist

Nhóm 20. Môn học: MTH10605 — Python cho Khoa học Dữ liệu

## 1. Tổng quan

| Mục | Giá trị |
|---|---|
| Nguồn | Brazilian E-Commerce Public Dataset by Olist (Kaggle), 5 trong 9 tệp |
| Cách ghép | Left merge bắt đầu từ `order_items`, lần lượt với `orders`, `customers`, `products`, `product_category_name_translation` |
| Kích thước | 112650 dòng × 27 cột |
| Mỗi dòng là | Một **món hàng trong một đơn** (không phải một đơn) |
| Khoá dòng | (`order_id`, `order_item_id`) — 112650 giá trị khác nhau, không trùng |
| Số đơn khác nhau | 98666 |
| Trạng thái dữ liệu | Chưa làm sạch: cột ngày còn là chuỗi, ô thiếu còn nguyên, tên danh mục chưa sửa |

Cột "Kiểu" ghi **kiểu lúc nạp → kiểu sau `lam_sach`**; một kiểu duy nhất nghĩa là cột không đổi kiểu. Chuỗi hiển thị `str` (pandas 3) hoặc `object` (pandas 2). Cột "Thiếu" là số ô thiếu trên bảng hợp nhất.

## 2. Mô tả từng cột

### 2.1 Từ `order_items` (7 cột)

| Cột | Ý nghĩa | Đơn vị | Kiểu | Miền giá trị | Thiếu | Xử lý trong `lam_sach` |
|---|---|---|---|---|---|---|
| `order_id` | Mã đơn hàng (32 ký tự hex) | — | chuỗi | 98666 giá trị khác nhau | 0 | Cùng `order_item_id` làm khoá khử trùng; giữ nguyên |
| `order_item_id` | Số thứ tự món trong đơn, bắt đầu từ 1 | — | `int64` | 1 đến 21 | 0 | Cùng `order_id` làm khoá khử trùng; giữ nguyên |
| `product_id` | Mã sản phẩm (32 ký tự hex) | — | chuỗi | 32951 giá trị khác nhau | 0 | Giữ nguyên |
| `seller_id` | Mã người bán | — | chuỗi | 3095 giá trị khác nhau | 0 | Giữ nguyên; không dùng trong câu hỏi |
| `shipping_limit_date` | Hạn người bán phải giao hàng cho đơn vị vận chuyển | ngày giờ, dạng `YYYY-MM-DD HH:MM:SS` | chuỗi → `datetime64` | 2016-09-19 00:15:34 đến 2020-04-09 22:35:08 | 0 | Ép sang datetime (tính vào `kieu_sai`). Có 4 dòng sau năm 2019, bất thường nhưng không dùng trong câu hỏi, không sửa |
| `price` | Giá bán của món hàng, **không gồm phí vận chuyển**; cột doanh thu của đề tài | BRL (real Brazil) | `float64` | 0,85 đến 6735,00; trung vị 74,99 | 0 | Ép sang số thực nếu chưa phải (dữ liệu hiện đã là `float64`). Ô thiếu giữ `NaN`, không điền 0 |
| `freight_value` | Phí vận chuyển tính cho món hàng | BRL | `float64` | 0,00 đến 409,68; 383 dòng bằng 0 | 0 | Giữ nguyên. Giá trị 0 không phải lỗi; không tính vào doanh thu (quyết định #1) |

### 2.2 Từ `orders` (7 cột)

| Cột | Ý nghĩa | Đơn vị | Kiểu | Miền giá trị | Thiếu | Xử lý trong `lam_sach` |
|---|---|---|---|---|---|---|
| `customer_id` | Mã khách **theo từng đơn** (mỗi đơn một mã) | — | chuỗi | 98666 giá trị khác nhau | 0 | Khoá nối với `customers`; giữ nguyên |
| `order_status` | Trạng thái đơn hàng | — | chuỗi | 7 giá trị, xem mục 3.1 | 0 | **Không lọc** ở `lam_sach`; `phan_tich` loại `canceled`, `unavailable` |
| `order_purchase_timestamp` | Thời điểm khách đặt hàng; cột ngày dùng để chọn kỳ so sánh | ngày giờ | chuỗi → `datetime64` | 2016-09-04 21:15:19 đến 2018-09-03 09:06:57 | 0 | Ép sang datetime (tính vào `kieu_sai`) |
| `order_approved_at` | Thời điểm thanh toán được duyệt | ngày giờ | chuỗi → `datetime64` | 2016-09-15 12:16:38 đến 2018-09-03 17:40:06 | 15 | Ép sang datetime; ô thiếu thành `NaT`, **không điền** |
| `order_delivered_carrier_date` | Thời điểm đơn được giao cho đơn vị vận chuyển | ngày giờ | chuỗi → `datetime64` | 2016-10-08 10:34:01 đến 2018-09-11 19:48:28 | 1194 | Ép sang datetime; ô thiếu thành `NaT`, không điền |
| `order_delivered_customer_date` | Thời điểm khách nhận hàng | ngày giờ | chuỗi → `datetime64` | 2016-10-11 13:46:32 đến 2018-10-17 13:22:46 | 2454 | Ép sang datetime; ô thiếu thành `NaT`, không điền. Có 8 đơn `delivered` vẫn thiếu ngày này |
| `order_estimated_delivery_date` | Ngày giao hàng ước tính đã báo cho khách (giờ luôn là 00:00:00) | ngày | chuỗi → `datetime64` | 2016-10-04 00:00:00 đến 2018-10-25 00:00:00 | 0 | Ép sang datetime (tính vào `kieu_sai`) |

### 2.3 Từ `customers` (4 cột)

| Cột | Ý nghĩa | Đơn vị | Kiểu | Miền giá trị | Thiếu | Xử lý trong `lam_sach` |
|---|---|---|---|---|---|---|
| `customer_unique_id` | Mã định danh khách hàng thật; một khách có thể có nhiều `customer_id` | — | chuỗi | 95420 giá trị khác nhau | 0 | Giữ nguyên. Lặp lại là bình thường, **không** dùng để khử trùng |
| `customer_zip_code_prefix` | 5 chữ số đầu của mã bưu chính | — | `int64` | 1003 đến 99990; lưu dạng số nên mất số 0 đầu (27276 dòng nhỏ hơn 10000) | 0 | Giữ nguyên; không dùng trong câu hỏi |
| `customer_city` | Tên thành phố của khách, chữ thường, không dấu | — | chuỗi | 4110 giá trị khác nhau | 0 | Giữ nguyên |
| `customer_state` | Bang của khách (mã 2 chữ cái in hoa); là "bang" trong câu hỏi (quyết định #2) | — | chuỗi | 27 giá trị, xem mục 3.2 | 0 | Giữ nguyên |

### 2.4 Từ `products` (9 cột, trong đó `product_id` đã có ở 2.1)

| Cột | Ý nghĩa | Đơn vị | Kiểu | Miền giá trị | Thiếu | Xử lý trong `lam_sach` |
|---|---|---|---|---|---|---|
| `product_category_name` | Tên nhóm hàng bằng tiếng Bồ Đào Nha | — | chuỗi | 73 giá trị khác nhau | 1603 | Giữ nguyên, **kể cả ô thiếu**; nhãn `unknown` chỉ điền ở cột tiếng Anh |
| `product_name_lenght` | Số ký tự trong tên sản phẩm (tên cột sai chính tả, giữ nguyên) | ký tự | `float64` | 5 đến 76 | 1603 | Giữ nguyên (không dùng trong câu hỏi) |
| `product_description_lenght` | Số ký tự trong mô tả sản phẩm (tên cột sai chính tả, giữ nguyên) | ký tự | `float64` | 4 đến 3992 | 1603 | Giữ nguyên |
| `product_photos_qty` | Số ảnh của sản phẩm | ảnh | `float64` | 1 đến 20 | 1603 | Giữ nguyên |
| `product_weight_g` | Cân nặng sản phẩm | gam (g) | `float64` | 0 đến 40425; 8 dòng bằng 0 | 18 | Giữ nguyên; điền trung bình sẽ tạo số liệu giả |
| `product_length_cm` | Chiều dài | cm | `float64` | 7 đến 105 | 18 | Giữ nguyên |
| `product_height_cm` | Chiều cao | cm | `float64` | 2 đến 105 | 18 | Giữ nguyên |
| `product_width_cm` | Chiều rộng | cm | `float64` | 6 đến 118 | 18 | Giữ nguyên |

### 2.5 Từ `product_category_name_translation` (1 cột mới; `product_category_name` là khoá nối)

| Cột | Ý nghĩa | Đơn vị | Kiểu | Miền giá trị | Thiếu | Xử lý trong `lam_sach` |
|---|---|---|---|---|---|---|
| `product_category_name_english` | Tên nhóm hàng bằng tiếng Anh; **cột nhóm hàng mà `phan_tich` đọc** | — | chuỗi | 71 giá trị khác nhau, trong đó 4 tên sai chính tả (mục 3.3) | 1627 (1603 thiếu nhóm hàng + 24 thiếu bản dịch) | Sửa 4 tên sai (tính vào `danh_muc_chuan_hoa`); điền `unknown` khi thiếu nhóm hàng và điền tên gốc khi thiếu bản dịch (cả hai tính vào `gia_tri_thieu`). Sau làm sạch: **0 ô thiếu** |

## 3. Giá trị của các cột phân loại

### 3.1 `order_status` (trên bảng hợp nhất)

| Giá trị | Số dòng | `phan_tich` |
|---|---|---|
| `delivered` | 110197 | giữ |
| `shipped` | 1185 | giữ |
| `canceled` | 542 | loại |
| `invoiced` | 359 | giữ |
| `processing` | 357 | giữ |
| `unavailable` | 7 | loại |
| `approved` | 3 | giữ |

Bảng `orders` gốc còn có trạng thái `created`, nhưng các đơn đó không có món hàng nào nên không xuất hiện ở bảng hợp nhất.

### 3.2 `customer_state` (27 mã)

AC, AL, AM, AP, BA, CE, DF, ES, GO, MA, MG, MS, MT, PA, PB, PE, PI, PR, RJ, RN, RO, RR, RS, SC, SE, SP, TO

### 3.3 Tên danh mục cần sửa và nhóm thiếu bản dịch

| Loại | Giá trị trong dữ liệu | `lam_sach` đổi thành | Số dòng |
|---|---|---|---|
| Sai chính tả | `home_confort` | `home_comfort` | 434 |
| Sai chính tả | `costruction_tools_tools` | `construction_tools_tools` | 103 |
| Sai chính tả | `costruction_tools_garden` | `construction_tools_garden` | 238 |
| Sai chính tả | `fashio_female_clothing` | `fashion_female_clothing` | 48 |
| Thiếu bản dịch | `portateis_cozinha_e_preparadores_de_alimentos` | `portateis_cozinha_e_preparadores_de_alimentos` (dùng tên gốc) | 15 |
| Thiếu bản dịch | `pc_gamer` | `pc_gamer` (dùng tên gốc) | 9 |
| Thiếu nhóm hàng | (ô trống) | `unknown` | 1603 |

Bốn tên sai nằm ở cột tiếng Anh của bảng dịch, và bốn tên đúng chưa tồn tại sẵn ở cột đó, nên việc sửa chỉ là sửa chính tả.

## 4. Lưu ý về chất lượng dữ liệu

1. **Bảng hợp nhất chỉ gồm các đơn có ít nhất một món hàng.** Bảng `orders` có 775 đơn không có món nào (603 `unavailable`, 164 `canceled`, còn lại ít), nên bị loại khi ghép từ `order_items`. Vì vậy ngày mua muộn nhất của bảng hợp nhất là `2018-09-03 09:06:57`, sớm hơn ngày muộn nhất của bảng `orders` (2018-10-17). Trên bảng hợp nhất chỉ có 1 dòng sau tháng 8 năm 2018.
2. **Ô thiếu ở cột ngày là có lý do**: đơn huỷ hoặc chưa giao thì không có ngày giao. Chỉ 8 đơn `delivered` thiếu ngày giao cho khách. Các ô này được giữ nguyên.
3. **Khuyết tật chưa xử lý, ghi nhận để tham khảo**: 4 dòng có `shipping_limit_date` sau năm 2019; mã bưu chính mất số 0 đầu; cân nặng bằng 0 ở 8 dòng. Không cột nào trong số này dùng để trả lời câu hỏi phân tích.
4. **Số liệu khuyết tật trong tài liệu này khớp với `README.md` (mục *Quyet dinh lam sach du lieu*) và `ket_qua/tom_tat.json`.** Khi một trong ba nơi đổi, phải sửa cả ba.
