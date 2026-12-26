import logging
from pathlib import Path

import pandas as pd
import pytest

from olist_doanh_thu.cau_hinh import CauHinh
from olist_doanh_thu.lop_co_so import DuLieuRongError, ThieuCotError
from olist_doanh_thu.phan_tich import PhanTichDoanhThu, tong_hop, tra_loi_cau_hoi

TEP_MAU = Path(__file__).parent / "du_lieu_mau" / "mau_phan_tich.csv"
TEP_XEP_HANG = Path(__file__).parent / "du_lieu_mau" / "mau_xep_hang.csv"
COT_NHOM = "product_category_name_english"
COT_BANG = "customer_state"
COT_NGAY = "order_purchase_timestamp"


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    return pd.read_csv(TEP_MAU, parse_dates=["order_purchase_timestamp"])


def test_tinh_phan_tram_tang_binh_thuong():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(150, 300)
    assert ket_qua == pytest.approx(100.0)


def test_tinh_phan_tram_tang_so_le():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(3, 4)
    assert ket_qua == pytest.approx(33.3333, abs=0.001)


def test_tinh_phan_tram_tang_khi_giam():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(200, 100)
    assert ket_qua == pytest.approx(-50.0)


def test_tinh_phan_tram_tang_khong_doi():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(100, 100)
    assert ket_qua == pytest.approx(0.0)


def test_tinh_phan_tram_tang_gia_tri_cu_bang_khong():
    assert PhanTichDoanhThu.tinh_phan_tram_tang(0, 50) is None


def test_tinh_phan_tram_tang_ca_hai_bang_khong():
    assert PhanTichDoanhThu.tinh_phan_tram_tang(0, 0) is None


def test_loc_don_hop_le_bo_don_huy(bang_mau):
    ket_qua = PhanTichDoanhThu.loc_don_hop_le(
        bang_mau, "order_status", ["canceled", "unavailable"]
    )
    assert len(ket_qua) == 5
    assert "canceled" not in ket_qua["order_status"].values


def test_loc_don_hop_le_khong_sua_bang_dau_vao(bang_mau):
    ban_dau = bang_mau.copy()
    PhanTichDoanhThu.loc_don_hop_le(
        bang_mau, "order_status", ["canceled", "unavailable"]
    )
    pd.testing.assert_frame_equal(bang_mau, ban_dau)


def test_loc_don_hop_le_danh_sach_loai_rong(bang_mau):
    ket_qua = PhanTichDoanhThu.loc_don_hop_le(bang_mau, "order_status", [])
    assert len(ket_qua) == 6


def test_loc_theo_ky_bo_thang_ngoai_ky(bang_mau):
    ket_qua = PhanTichDoanhThu.loc_theo_ky(
        bang_mau, "order_purchase_timestamp", [2017, 2018], 1, 8
    )
    assert len(ket_qua) == 5
    assert 11 not in ket_qua["order_purchase_timestamp"].dt.month.values


def test_loc_theo_ky_chi_mot_nam(bang_mau):
    ket_qua = PhanTichDoanhThu.loc_theo_ky(
        bang_mau, "order_purchase_timestamp", [2017], 1, 8
    )
    assert len(ket_qua) == 2
    assert ket_qua["price"].sum() == 150


def test_loc_theo_ky_sau_khi_loc_don_hop_le(bang_mau):
    bang_hop_le = PhanTichDoanhThu.loc_don_hop_le(
        bang_mau, "order_status", ["canceled", "unavailable"]
    )
    ket_qua = PhanTichDoanhThu.loc_theo_ky(
        bang_hop_le, "order_purchase_timestamp", [2017, 2018], 1, 8
    )
    assert len(ket_qua) == 4
    assert ket_qua["price"].sum() == 450


def test_loc_theo_ky_khong_sua_bang_dau_vao(bang_mau):
    ban_dau = bang_mau.copy()
    PhanTichDoanhThu.loc_theo_ky(bang_mau, "order_purchase_timestamp", [2017], 1, 8)
    pd.testing.assert_frame_equal(bang_mau, ban_dau)


def test_loc_don_hop_le_thieu_cot(bang_mau):
    with pytest.raises(ThieuCotError):
        PhanTichDoanhThu.loc_don_hop_le(bang_mau, "cot_khong_co", ["canceled"])


def test_loc_theo_ky_thieu_cot(bang_mau):
    with pytest.raises(ThieuCotError):
        PhanTichDoanhThu.loc_theo_ky(bang_mau, "cot_khong_co", [2017], 1, 8)


@pytest.fixture
def cau_hinh() -> CauHinh:
    return CauHinh.tu_tep()


@pytest.fixture
def phan_tich(cau_hinh) -> PhanTichDoanhThu:
    return PhanTichDoanhThu(cau_hinh)


def test_khoi_tao_doc_muc_phan_tich(phan_tich, cau_hinh):
    assert phan_tich.cai_dat == cau_hinh.muc("phan_tich")


def test_tong_hop_theo_bang(phan_tich, bang_mau):
    bang_hop_le = PhanTichDoanhThu.loc_don_hop_le(
        bang_mau, "order_status", ["canceled", "unavailable"]
    )
    bang_ky = PhanTichDoanhThu.loc_theo_ky(
        bang_hop_le, "order_purchase_timestamp", [2017, 2018], 1, 8
    )
    ket_qua = phan_tich.tong_hop(bang_ky, ["customer_state"])
    assert list(ket_qua["customer_state"]) == ["SP", "RJ"]
    assert list(ket_qua["tong_doanh_thu"]) == [250, 200]
    assert list(ket_qua["so_dong"]) == [2, 2]


def test_tong_hop_thieu_cot_nhom(phan_tich, bang_mau):
    with pytest.raises(ThieuCotError):
        phan_tich.tong_hop(bang_mau, ["cot_khong_co"])


def test_tong_hop_bang_rong(phan_tich, bang_mau):
    with pytest.raises(DuLieuRongError):
        phan_tich.tong_hop(bang_mau.iloc[0:0], ["customer_state"])


@pytest.fixture
def bang_ky_xep_hang() -> pd.DataFrame:
    bang = pd.read_csv(TEP_XEP_HANG, parse_dates=["order_purchase_timestamp"])
    bang = PhanTichDoanhThu.loc_don_hop_le(
        bang, "order_status", ["canceled", "unavailable"]
    )
    return PhanTichDoanhThu.loc_theo_ky(
        bang, "order_purchase_timestamp", [2017, 2018], 1, 8
    )


def test_xep_hang_nhom_hang_top_ba(phan_tich, bang_ky_xep_hang):
    ket_qua = phan_tich.xep_hang_nhom_hang(bang_ky_xep_hang, 3)
    assert list(ket_qua[COT_NHOM]) == ["books", "toys", "sports"]
    assert list(ket_qua["tong_doanh_thu"]) == [750, 450, 300]


def test_xep_hang_nhom_hang_loai_unknown_va_bang_diem(phan_tich, bang_ky_xep_hang):
    ket_qua = phan_tich.xep_hang_nhom_hang(bang_ky_xep_hang, 5)
    assert list(ket_qua[COT_NHOM]) == ["books", "toys", "sports", "garden", "pets"]


def test_xep_hang_nhom_hang_thieu_cot(phan_tich, bang_ky_xep_hang):
    bang_thieu = bang_ky_xep_hang.drop(columns=[COT_NHOM])
    with pytest.raises(ThieuCotError):
        phan_tich.xep_hang_nhom_hang(bang_thieu, 3)


def test_top_bang_theo_nhom_ty_trong(phan_tich, bang_ky_xep_hang):
    ket_qua = phan_tich.top_bang_theo_nhom(bang_ky_xep_hang, ["toys", "books"], 2)
    toys = ket_qua[ket_qua[COT_NHOM] == "toys"]
    assert list(toys[COT_BANG]) == ["SP", "RJ"]
    assert list(toys["ty_trong_phan_tram"]) == pytest.approx(
        [55.5556, 44.4444], abs=0.001
    )


def test_top_bang_theo_nhom_mau_so_la_ca_nhom(phan_tich, bang_ky_xep_hang):
    ket_qua = phan_tich.top_bang_theo_nhom(bang_ky_xep_hang, ["books"], 1)
    assert list(ket_qua[COT_BANG]) == ["MG"]
    assert ket_qua["ty_trong_phan_tram"].iloc[0] == pytest.approx(73.3333, abs=0.001)


def test_top_bang_theo_nhom_thieu_cot(phan_tich, bang_ky_xep_hang):
    bang_thieu = bang_ky_xep_hang.drop(columns=[COT_BANG])
    with pytest.raises(ThieuCotError):
        phan_tich.top_bang_theo_nhom(bang_thieu, ["toys"], 2)


def test_top_bang_theo_nhom_giu_thu_tu_nhom(phan_tich, bang_ky_xep_hang):
    ket_qua = phan_tich.top_bang_theo_nhom(bang_ky_xep_hang, ["books", "toys"], 2)
    assert list(ket_qua[COT_NHOM]) == ["books", "books", "toys", "toys"]


def test_doi_sang_so_thuc_vo_cung():
    assert PhanTichDoanhThu.doi_sang_so_thuc(float("inf")) == "khong_xac_dinh"
    assert PhanTichDoanhThu.doi_sang_so_thuc(float("-inf")) == "khong_xac_dinh"


@pytest.fixture
def bang_hop_le_xep_hang() -> pd.DataFrame:
    """Bang mau xep hang, da bo cac don huy va khong ban duoc."""
    bang = pd.read_csv(TEP_XEP_HANG, parse_dates=[COT_NGAY])
    return PhanTichDoanhThu.loc_don_hop_le(
        bang, "order_status", ["canceled", "unavailable"]
    )


def test_tang_truong_theo_nhom_so_tinh_tay(
    phan_tich: PhanTichDoanhThu, bang_hop_le_xep_hang: pd.DataFrame
) -> None:
    """Tang truong khop so tinh tay tren tep mau."""
    cac_nhom = ["toys", "books", "sports", "garden"]
    ket_qua = phan_tich.tang_truong_theo_nhom(bang_hop_le_xep_hang, cac_nhom)
    theo_nhom = ket_qua.set_index(COT_NHOM)
    assert theo_nhom.loc["toys", "doanh_thu_nam_co_so"] == 150
    assert theo_nhom.loc["toys", "doanh_thu_nam_so_sanh"] == 300
    assert theo_nhom.loc["toys", "tang_truong_phan_tram"] == pytest.approx(100.0)
    assert theo_nhom.loc["books", "tang_truong_phan_tram"] == pytest.approx(175.0)
    assert theo_nhom.loc["sports", "tang_truong_phan_tram"] == pytest.approx(50.0)
    assert theo_nhom.loc["garden", "tang_truong_phan_tram"] == pytest.approx(0.0)


def test_tang_truong_theo_nhom_nam_co_so_bang_khong(
    phan_tich: PhanTichDoanhThu, bang_hop_le_xep_hang: pd.DataFrame
) -> None:
    """Nhom khong co doanh thu nam co so thi tang truong la gia tri thieu."""
    ket_qua = phan_tich.tang_truong_theo_nhom(bang_hop_le_xep_hang, ["pets"])
    dong_pets = ket_qua.iloc[0]
    assert dong_pets["doanh_thu_nam_co_so"] == 0
    assert dong_pets["doanh_thu_nam_so_sanh"] == 200
    assert pd.isna(dong_pets["tang_truong_phan_tram"])


def test_tang_truong_theo_nhom_giu_thu_tu_nhom_truyen_vao(
    phan_tich: PhanTichDoanhThu, bang_hop_le_xep_hang: pd.DataFrame
) -> None:
    """Thu tu dong ket qua giong thu tu danh sach nhom truyen vao."""
    cac_nhom = ["sports", "toys", "books"]
    ket_qua = phan_tich.tang_truong_theo_nhom(bang_hop_le_xep_hang, cac_nhom)
    assert list(ket_qua[COT_NHOM]) == cac_nhom


def test_tang_truong_theo_nhom_bang_rong(
    phan_tich: PhanTichDoanhThu, bang_hop_le_xep_hang: pd.DataFrame
) -> None:
    """Bang rong thi bao DuLieuRongError."""
    bang_rong = bang_hop_le_xep_hang.iloc[0:0]
    with pytest.raises(DuLieuRongError):
        phan_tich.tang_truong_theo_nhom(bang_rong, ["toys"])


def test_tang_truong_theo_nhom_thieu_cot_ngay(
    phan_tich: PhanTichDoanhThu, bang_hop_le_xep_hang: pd.DataFrame
) -> None:
    """Thieu cot ngay dat thi bao ThieuCotError."""
    bang_thieu_cot = bang_hop_le_xep_hang.drop(columns=[COT_NGAY])
    with pytest.raises(ThieuCotError):
        phan_tich.tang_truong_theo_nhom(bang_thieu_cot, ["toys"])


@pytest.fixture
def bang_tho_xep_hang() -> pd.DataFrame:
    return pd.read_csv(TEP_XEP_HANG, parse_dates=[COT_NGAY])


def test_tra_loi_cau_hoi_thu_hang_va_tang_truong(phan_tich, bang_tho_xep_hang):
    ket_qua = phan_tich.tra_loi_cau_hoi(bang_tho_xep_hang)
    cac_ten = [ket_qua[f"nhom_{thu_hang}_ten"] for thu_hang in range(1, 6)]
    assert cac_ten == ["books", "toys", "sports", "garden", "pets"]
    assert ket_qua["nhom_1_doanh_thu"] == pytest.approx(750)
    assert ket_qua["nhom_1_tang_truong_phan_tram"] == pytest.approx(175.0)
    assert ket_qua["nhom_4_tang_truong_phan_tram"] == pytest.approx(0.0)
    assert ket_qua["nhom_5_tang_truong_phan_tram"] == "khong_xac_dinh"


def test_tra_loi_cau_hoi_top_bang_va_ty_trong(phan_tich, bang_tho_xep_hang):
    ket_qua = phan_tich.tra_loi_cau_hoi(bang_tho_xep_hang)
    assert ket_qua["nhom_1_bang_1_ten"] == "MG"
    assert ket_qua["nhom_1_bang_1_ty_trong_phan_tram"] == pytest.approx(
        73.3333, abs=0.001
    )
    assert ket_qua["nhom_1_bang_2_ten"] == "SP"
    assert "nhom_3_bang_2_ten" not in ket_qua
    assert ket_qua["nhom_4_bang_1_ten"] == "MG"


def test_tra_loi_cau_hoi_kieu_gia_tri_thuan(phan_tich, bang_tho_xep_hang):
    ket_qua = phan_tich.tra_loi_cau_hoi(bang_tho_xep_hang)
    assert all(type(gia_tri) in (str, float) for gia_tri in ket_qua.values())


def test_tra_loi_cau_hoi_bang_rong(phan_tich, bang_tho_xep_hang):
    with pytest.raises(DuLieuRongError):
        phan_tich.tra_loi_cau_hoi(bang_tho_xep_hang.iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot_doanh_thu(phan_tich, bang_tho_xep_hang):
    bang_thieu = bang_tho_xep_hang.drop(columns=["price"])
    with pytest.raises(ThieuCotError):
        phan_tich.tra_loi_cau_hoi(bang_thieu)


def test_tra_loi_cau_hoi_cot_doanh_thu_toan_thieu(phan_tich, bang_tho_xep_hang):
    bang_tho_xep_hang["price"] = float("nan")
    ket_qua = phan_tich.tra_loi_cau_hoi(bang_tho_xep_hang)
    assert ket_qua["nhom_1_doanh_thu"] == 0.0
    assert ket_qua["nhom_1_tang_truong_phan_tram"] == "khong_xac_dinh"
    assert ket_qua["nhom_1_bang_1_ty_trong_phan_tram"] == "khong_xac_dinh"


def test_tong_hop_ham_cong_khai_thuong(bang_ky_xep_hang):
    ket_qua = tong_hop(bang_ky_xep_hang, [COT_BANG])
    assert list(ket_qua[COT_BANG]) == ["SP", "MG", "RJ"]
    assert list(ket_qua["tong_doanh_thu"]) == [1650, 650, 500]


def test_tong_hop_ham_cong_khai_thieu_cot(bang_ky_xep_hang):
    with pytest.raises(ThieuCotError):
        tong_hop(bang_ky_xep_hang, ["cot_khong_co"])


def test_tra_loi_cau_hoi_ham_cong_khai_thuong(bang_tho_xep_hang):
    ket_qua = tra_loi_cau_hoi(bang_tho_xep_hang)
    assert ket_qua["nhom_1_ten"] == "books"


def test_tra_loi_cau_hoi_ham_cong_khai_bang_rong(bang_tho_xep_hang):
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_tho_xep_hang.iloc[0:0])


def test_luu_cac_bang_ghi_ba_tep(phan_tich, bang_tho_xep_hang, tmp_path):
    cac_tep = phan_tich.luu_cac_bang(bang_tho_xep_hang, tmp_path)
    ten_cac_tep = sorted(tep.name for tep in cac_tep)
    assert ten_cac_tep == [
        "b1_top_nhom_hang.csv",
        "b2_top_bang_theo_nhom.csv",
        "b3_tang_truong.csv",
    ]
    assert all(tep.exists() for tep in cac_tep)


def test_luu_cac_bang_noi_dung_dung(phan_tich, bang_tho_xep_hang, tmp_path):
    cac_tep = phan_tich.luu_cac_bang(bang_tho_xep_hang, tmp_path)
    bang_nhom = pd.read_csv(cac_tep[0])
    assert list(bang_nhom[COT_NHOM]) == ["books", "toys", "sports", "garden", "pets"]
    assert list(bang_nhom["tong_doanh_thu"]) == [750, 450, 300, 200, 200]


def test_luu_cac_bang_tao_thu_muc_chua_co(phan_tich, bang_tho_xep_hang, tmp_path):
    thu_muc = tmp_path / "chua_co"
    phan_tich.luu_cac_bang(bang_tho_xep_hang, thu_muc)
    assert thu_muc.is_dir()


def test_luu_cac_bang_bang_rong_khong_tao_tep(phan_tich, bang_tho_xep_hang, tmp_path):
    thu_muc = tmp_path / "khong_duoc_tao"
    with pytest.raises(DuLieuRongError):
        phan_tich.luu_cac_bang(bang_tho_xep_hang.iloc[0:0], thu_muc)
    assert not thu_muc.exists()


def test_tinh_ba_bang_ket_qua_ghi_nhat_ky_so_dong(phan_tich, bang_tho_xep_hang, caplog):
    with caplog.at_level(logging.INFO):
        phan_tich.tinh_ba_bang_ket_qua(bang_tho_xep_hang)
    assert "vao 17 dong" in caplog.text
    assert "con 13 dong" in caplog.text
