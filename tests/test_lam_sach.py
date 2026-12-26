from pathlib import Path

import pandas as pd
import pytest

from olist_doanh_thu.lam_sach import lam_sach, thong_ke_lam_sach
from olist_doanh_thu.lop_co_so import DuLieuRongError, ThieuCotError

DUONG_DAN_MAU = (Path(__file__).parent/"du_lieu_mau"/"mau_bang_hop_nhat.csv")

COT_NGAY = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "shipping_limit_date",
]

@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Doc bang hop nhat mau."""
    return pd.read_csv(DUONG_DAN_MAU, encoding="utf-8")

def test_lam_sach_bo_dung_hai_ban_ghi_trung(bang_mau: pd.DataFrame) -> None:
    """Bo dong trung theo order_id va order_item_id, giu chi so goc."""
    ket_qua = lam_sach(bang_mau)
    assert len(bang_mau) == 26
    assert len(ket_qua) == 24
    assert ket_qua.index.tolist() == list(range(24))
    assert not ket_qua.duplicated(subset=["order_id", "order_item_id"]).any()

def test_lam_sach_ep_kieu_ngay_va_so(bang_mau: pd.DataFrame) -> None:
    """Ep kieu ngay va so, khong hop le tro thanh gia tri thieu."""
    bang_mau["price"] = bang_mau["price"].astype("object")
    bang_mau.loc[0, "order_approved_at"] = "khong-phai-ngay"
    bang_mau.loc[0, "price"] = "khong-phai-so"
    ket_qua = lam_sach(bang_mau)
    for cot in COT_NGAY:
        assert pd.api.types.is_datetime64_any_dtype(ket_qua[cot])
    assert pd.api.types.is_float_dtype(ket_qua["price"])
    assert pd.isna(ket_qua.loc[0, "order_approved_at"])
    assert pd.isna(ket_qua.loc[0, "price"])

def test_lam_sach_giu_cac_ngay_thieu(bang_mau: pd.DataFrame) -> None:
    """Ngay thieu trong du lieu mau van la NaT sau ep kieu."""
    ket_qua = lam_sach(bang_mau)
    assert pd.isna(ket_qua.loc[8, "order_approved_at"])
    assert pd.isna(ket_qua.loc[12, "order_delivered_carrier_date"])
    assert pd.isna(ket_qua.loc[12, "order_delivered_customer_date"])
    assert pd.isna(ket_qua.loc[13, "order_delivered_customer_date"])

def test_lam_sach_dien_nhom_hang_va_chuan_hoa(bang_mau: pd.DataFrame) -> None:
    """Dien nhom hang thieu va sua ten theo cau hinh."""
    ket_qua = lam_sach(bang_mau)
    nhom_theo_ma_don = ket_qua.set_index("order_id")["product_category_name_english"]
    nhom_mong_doi = {
        "58ac1947c1a9067b9f416cba6d844a3f": "unknown",
        "74a9f427a3c1a76a0af9ddf92aced07c": "unknown",
        "98b64215b7d4b779e003927cd0b7e225": "unknown",
        "4a8493d781a65dfb623103a5dedf44fa": "pc_gamer",
        "a653bb2e2418fd13d746e3639879aa83": (
            "portateis_cozinha_e_preparadores_de_alimentos"
        ),
        "d12ab5d1454294ce820fd1ccc56d760e": "home_comfort",
        "9349a2d01c73ceff09422b184cf0ec61": "home_comfort",
        "934998379448f54149af3041f9c8efc5": (
            "construction_tools_tools"
        ),
        "bc01a8209b5f19c81653540c57ca921e": (
            "construction_tools_garden"
        ),
        "884690bd130f0d8ab50eacc125dac762": (
            "fashion_female_clothing"
        ),
    }
    for ma_don, nhom in nhom_mong_doi.items():
        assert nhom_theo_ma_don.loc[ma_don] == nhom

def test_lam_sach_thong_ke_lam_sach(bang_mau: pd.DataFrame) -> None:
    """Thong ke dung bon muc thay doi co trong du lieu mau."""
    ket_qua = lam_sach(bang_mau)
    assert thong_ke_lam_sach(bang_mau, ket_qua) == {
        "gia_tri_thieu": 5,
        "ban_ghi_trung": 2,
        "kieu_sai": 140,
        "danh_muc_chuan_hoa": 5,
    }

def test_lam_sach_thong_ke_lam_sach_bang_da_sach(bang_mau: pd.DataFrame) -> None:
    """Bang da sach khi lam sach lai thi ca bon so deu bang 0."""
    da_sach = lam_sach(bang_mau)
    ket_qua = thong_ke_lam_sach(da_sach, lam_sach(da_sach))
    assert ket_qua == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }

def test_lam_sach_khong_thay_doi_bang_dau_vao(bang_mau: pd.DataFrame) -> None:
    """Ham lam sach tra ve bang moi, khong sua bang dau vao."""
    ban_sao = bang_mau.copy(deep=True)
    lam_sach(bang_mau)
    pd.testing.assert_frame_equal(bang_mau, ban_sao)

def test_lam_sach_bao_loi_khi_bang_rong(bang_mau: pd.DataFrame) -> None:
    """Bang khong co dong nao phat sinh DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        lam_sach(bang_mau.iloc[0:0])

def test_lam_sach_bao_loi_thieu_cot_bat_buoc(bang_mau: pd.DataFrame) -> None:
    """Bang thieu cot order_id phat sinh ThieuCotError."""
    bang_thieu_cot = bang_mau.drop(columns=["order_id"])
    with pytest.raises(ThieuCotError, match="order_id"):
        lam_sach(bang_thieu_cot)

def test_lam_sach_bao_loi_khi_cot_bat_buoc_toan_gia_tri_thieu(bang_mau: pd.DataFrame) -> None:
    """Cot price toan gia tri thieu phai phat sinh DuLieuRongError."""
    bang_mau["price"] = float("nan")
    with pytest.raises(DuLieuRongError, match="price"):
        lam_sach(bang_mau)