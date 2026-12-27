# Phân tích doanh thu theo nhóm hàng và bang, và tăng trưởng giữa 2017 và 2018 trên sàn Olist

Đồ án cuối kỳ MTH10605 — Python cho Khoa học Dữ liệu, nhóm 20.

## Câu hỏi phân tích

Trong năm nhóm hàng có doanh thu cao nhất, ba bang nào đóng góp nhiều nhất cho mỗi nhóm và chiếm bao nhiêu phần trăm doanh thu của nhóm đó, và doanh thu của từng nhóm tăng bao nhiêu phần trăm giữa cùng kỳ năm 2017 và 2018?

Các định nghĩa dùng trong toàn bộ chương trình:

- Doanh thu là tổng cột `price` của bảng chi tiết đơn, không gồm phí vận chuyển.
- Bang là bang của khách hàng (`customer_state`).
- Đơn bị loại là đơn có trạng thái `canceled` hoặc `unavailable`. Thời điểm của đơn tính theo `order_purchase_timestamp`.
- Cùng kỳ là tháng 1 đến tháng 8 của hai năm 2017 và 2018, vì dữ liệu năm 2018 dừng ở khoảng tháng 8.
- Xếp hạng lấy 5 nhóm hàng và 3 bang đầu theo doanh thu của kỳ tháng 1 đến 8 gộp hai năm. Tỷ trọng của một bang bằng doanh thu của bang đó chia doanh thu của nhóm hàng trong cùng kỳ. Phần trăm tăng bằng doanh thu 2018 trừ doanh thu 2017, chia doanh thu 2017, nhân 100.
- Sản phẩm thiếu nhóm hàng mang nhãn `unknown`, được giữ trong dữ liệu nhưng không tham gia xếp hạng nhóm hàng.

## Nguồn dữ liệu

Bộ dữ liệu: Brazilian E-Commerce Public Dataset by Olist, đăng trên Kaggle tại https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Giấy phép: CC BY-NC-SA 4.0, ghi theo trang Kaggle của bộ dữ liệu. Mục đích sử dụng: học tập.

Đồ án dùng 5 trong 9 tệp CSV của bộ dữ liệu, chia thành hai nguồn có cột khác nhau và ghép với nhau theo khoá.

| Nguồn | Tệp | Số dòng | Số cột | Vai trò |
|---|---|---|---|---|
| Nguồn 1: giao dịch | `olist_orders_dataset.csv` | 99.441 | 8 | Trạng thái đơn và ngày mua |
| Nguồn 1: giao dịch | `olist_order_items_dataset.csv` | 112.650 | 7 | Từng món hàng và giá, nguồn của doanh thu |
| Nguồn 1: giao dịch | `olist_customers_dataset.csv` | 99.441 | 5 | Bang của khách hàng |
| Nguồn 2: mô tả sản phẩm | `olist_products_dataset.csv` | 32.951 | 9 | Nhóm hàng của sản phẩm |
| Nguồn 2: mô tả sản phẩm | `product_category_name_translation.csv` | 71 | 2 | Tên nhóm hàng tiếng Anh |

Các bảng được ghép bằng left merge, bắt đầu từ bảng chi tiết đơn: `order_id` nối với bảng đơn hàng, `customer_id` nối với bảng khách hàng, `product_id` nối với bảng sản phẩm, `product_category_name` nối với bảng dịch. Bỏ một trong hai nguồn thì không trả lời được câu hỏi: thiếu nguồn 2 thì không biết hàng thuộc nhóm nào. Số dòng sau khi ghép kỳ vọng bằng số dòng của bảng chi tiết đơn (112.650) và được kiểm tra bằng mã.

5 tệp dữ liệu thô CSV nêu trên đã nằm sẵn trong thư mục `data/raw/` của kho GitHub (không mở bằng Excel rồi lưu lại để tránh làm thay đổi định dạng).

## Cách chạy

Yêu cầu Python từ 3.11 trở lên. Lệnh dưới đây dành cho PowerShell trên Windows.

```
git clone https://github.com/Anhkiet127/Do-an-python.git
cd Do-an-python
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

5 tệp dữ liệu thô đã nằm sẵn trong `data/raw/`, nên sau khi cài thư viện có thể chạy thẳng toàn bộ chương trình bằng một lệnh, không cần kết nối mạng:

```
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy từng giai đoạn bằng `--giai-doan` với một trong các giá trị `nap`, `lam-sach`, `phan-tich`, `bieu-do`. Chạy kiểm thử:

```
pytest -q
```

## Cấu trúc thư mục

```
Do-an-python/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/
|   |-- external/
|   |-- interim/
|   `-- processed/
|-- src/
|   `-- olist_doanh_thu/
|       |-- __init__.py
|       |-- cau_hinh.py
|       |-- lop_co_so.py
|       |-- nap.py
|       |-- lam_sach.py
|       |-- phan_tich.py
|       `-- bieu_do.py
|-- tests/
|   |-- du_lieu_mau/
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/
|   |-- bang/
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

5 tệp dữ liệu thô đã nằm sẵn trong `data/raw/` trên GitHub; các thư mục dữ liệu trung gian/đầu ra (`data/interim/`, `data/processed/`) và `ket_qua/` được sinh ra khi chạy chương trình.

## Danh sách lớp

| Lớp | Tệp | Trách nhiệm |
|---|---|---|
| `LoiDuAn`, `ThieuCotError`, `DuLieuRongError`, `CauHinhError` | `lop_co_so.py` | Các ngoại lệ riêng của chương trình, cùng kế thừa `Exception`. |
| `NguonDuLieu` | `lop_co_so.py` | Lớp trừu tượng: doc() kiểm tra bảng rỗng và cột bắt buộc, lớp con cài doc_tep() để đọc dữ liệu. |
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra `cau_hinh.yaml`, cung cấp giá trị cho các lớp khác. |
| `NguonGiaoDich` | `nap.py` | Đọc bảng giao dịch, nơi một khoá có thể xuất hiện ở nhiều dòng. |
| `NguonTraCuu` | `nap.py` | Đọc bảng tra cứu và báo lỗi khi cột khoá bị lặp. |
| `HopNhatDonHang` | `nap.py` | Ghép các nguồn thành một bảng rộng bằng left merge, kiểm tra số dòng sau khi ghép và lưu bảng trung gian. |
| `LamSachDonHang` | `lam_sach.py` | Xử lý giá trị thiếu, dòng trùng, kiểu sai và danh mục chưa chuẩn. |
| `PhanTichDoanhThu` | `phan_tich.py` | Tính doanh thu theo nhóm hàng và bang, tỷ trọng và tăng trưởng. |
| `VeBieuDo` | `bieu_do.py` | Dựng và lưu các biểu đồ kết quả. |

## Quyết định làm sạch dữ liệu

Thống kê làm sạch trên bảng hợp nhất 112.650 dòng (khớp khoá `thong_ke_lam_sach` trong `ket_qua/tom_tat.json`):

- `gia_tri_thieu`: **1.627** dòng thiếu nhóm hàng được gán nhãn `unknown` (tương ứng 610 sản phẩm thiếu nhóm hàng ở bảng sản phẩm; các cột ngày trống ở bảng đơn hàng được giữ nguyên).
- `ban_ghi_trung`: **0** dòng trùng bị loại bỏ.
- `kieu_sai`: **672.237** ô được ép sang đúng kiểu dữ liệu (chuyển các cột ngày từ chuỗi sang `datetime` và ép kiểu cột số).
- `danh_muc_chuan_hoa`: **823** dòng được chuẩn hoá tên danh mục.

| Khuyết tật | Cách xử lý | Lý do |
|---|---|---|
| Giá trị thiếu ở các cột ngày của bảng đơn hàng (160 ngày duyệt, 1.783 ngày giao cho đơn vị vận chuyển, 2.965 ngày giao cho khách) | Giữ nguyên ô trống | Đơn huỷ hoặc chưa giao thì không có ngày giao, điền giá trị giả sẽ làm sai thời gian |
| Sản phẩm thiếu nhóm hàng (610 sản phẩm, 1,9%; tương ứng 1.627 dòng khi ghép) | Gán nhãn `unknown`, loại khỏi xếp hạng nhóm hàng | Doanh thu vẫn nằm trong tổng, nhưng `unknown` không phải một nhóm hàng thật |
| Cột ngày đọc vào dạng chuỗi và cột số (672.237 ô được ép kiểu) | Ép sang kiểu thời gian theo `cot_ngay` và kiểu số theo `cot_so` trong `cau_hinh.yaml` | Cần so sánh theo tháng, năm và tính tổng doanh thu chính xác |
| Tên danh mục sai chính tả hoặc thiếu bản dịch (823 dòng được chuẩn hoá) | Sửa theo `chuan_hoa_danh_muc` trong `cau_hinh.yaml`, dùng tên gốc khi thiếu bản dịch | Tránh làm mất doanh thu của nhóm hàng chỉ vì thiếu bản dịch |
| Bản ghi trùng (0 dòng trùng) | Bỏ dòng trùng theo khoá `order_id` và `order_item_id` | Khảo sát chưa thấy dòng trùng hoàn toàn trong 5 bảng, vẫn xử lý để chạy đúng trên dữ liệu khác |

## Kết quả chính

Kết quả từ `ket_qua/tom_tat.json` (khoá `ket_qua`) cho kỳ tháng 1–8 của hai năm 2017 và 2018:

| Hạng | Nhóm hàng | Doanh thu (BRL) | Tăng trưởng 2017→2018 | Bang #1 | Bang #2 | Bang #3 |
|---:|---|---:|---:|---|---|---|
| 1 | `health_beauty` | 1.017.460,76 | +211,17% | SP (36,94%) | MG (12,77%) | RJ (11,32%) |
| 2 | `watches_gifts` | 914.590,39 | +243,36% | SP (35,82%) | RJ (15,19%) | MG (9,84%) |
| 3 | `bed_bath_table` | 797.135,37 | +107,04% | SP (47,55%) | RJ (12,88%) | MG (12,46%) |
| 4 | `sports_leisure` | 754.778,93 | +136,06% | SP (39,41%) | RJ (12,15%) | MG (11,66%) |
| 5 | `computers_accessories` | 722.070,77 | +128,75% | SP (39,65%) | RJ (12,76%) | MG (11,64%) |

Ở cả 5 nhóm hàng dẫn đầu, **SP** là bang đóng góp doanh thu lớn nhất (chiếm 35,82%–47,55%), theo sau là **RJ** và **MG**; doanh thu cả 5 nhóm đều tăng mạnh trong cùng kỳ 2018 so với 2017 (từ +107,04% đến +243,36%). Chi tiết số liệu thô lưu tại `ket_qua/tom_tat.json`, các bảng `ket_qua/bang/` và biểu đồ `ket_qua/hinh/`.

## Môi trường

Python 3.12.10 trên Windows. Yêu cầu tối thiểu Python 3.11. Phiên bản thư viện được ghim trong `requirements.txt`.